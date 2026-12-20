from __future__ import annotations

import json
import re
import urllib.request
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path


SHOP_ID = "35IZ"
SHOP_ENTRY = f"https://elv.wang/?shopid={SHOP_ID}"
API_URL = "https://elv.wang/requestapi/api/product/list?page=1&pageSize=100"
ROOT = Path(__file__).resolve().parents[1]


def clean(value: object) -> str:
    return re.sub(r"\s+", " ", str(value or "")).strip()


def markdown_cell(value: object) -> str:
    return clean(value).replace("|", r"\|")


def money(value: object) -> str:
    return f"¥{float(value):.2f}"


def fetch_products() -> dict:
    request = urllib.request.Request(
        API_URL,
        headers={
            "Accept": "application/json",
            "User-Agent": "Mozilla/5.0",
            "source-shop": SHOP_ID,
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = json.load(response)
    if payload.get("code") != 0:
        raise RuntimeError(f"商城接口返回异常：{payload.get('msg')}")
    return payload["data"]


def validate(products: list[dict]) -> list[dict]:
    skus = [sku for product in products for sku in product.get("specValues") or []]
    if len({product["id"] for product in products}) != len(products):
        raise ValueError("商品 ID 不唯一")
    if len(skus) != sum(len(product.get("specValues") or []) for product in products):
        raise ValueError("SKU 统计不一致")
    for product in products:
        product_skus = product.get("specValues") or []
        if not product_skus:
            raise ValueError(f"商品 {product['id']} 没有 SKU")
        prices = [float(sku["price"]) for sku in product_skus]
        if abs(min(prices) - float(product["price"])) > 0.001:
            raise ValueError(f"商品 {product['id']} 最低价与 SKU 不一致")
        if abs(max(prices) - float(product["maxPrice"])) > 0.001:
            raise ValueError(f"商品 {product['id']} 最高价与 SKU 不一致")
    return skus


def sku_text(product: dict, sku: dict) -> str:
    value = clean(sku.get("value"))
    label = value
    if value in {"", "默认"}:
        label = "未标注规格（商城 SKU 原文：默认）"
    subtitle = clean(product.get("subtitle") or product.get("sub"))
    if value in {"", "默认", "标准装"} and subtitle:
        subtitle = subtitle.replace("\n", "；")
        label += f"〔详情：{markdown_cell(subtitle)}〕"
    return f"{markdown_cell(label)} · {money(sku['price'])}"


def build_markdown(data: dict, fetched_at: datetime) -> tuple[str, list[dict], list[dict]]:
    products = data["list"]
    skus = validate(products)
    categories = Counter(clean(product.get("categoryName")) for product in products)
    generic_skus = [
        sku for sku in skus if clean(sku.get("value")) in {"", "默认", "标准装"}
    ]
    min_price = min(float(sku["price"]) for sku in skus)
    max_price = max(float(sku["price"]) for sku in skus)

    lines = [
        f"# 黄玊宁小店｜代理商品清单（{fetched_at:%Y-%m-%d}）",
        "",
        f"> **代理入口**：[{SHOP_ENTRY}]({SHOP_ENTRY})  ",
        "> **店铺名称**：黄玊宁的营养小店  ",
        f"> **抓取时间**：{fetched_at:%Y-%m-%d %H:%M:%S}（UTC+8）  ",
        f"> **商品 / SKU**：{len(products)} 个 / {len(skus)} 条  ",
        "> **价格口径**：抓取时商城接口返回的当前人民币售价；活动价、调价以下单页为准。",
        "",
        "## 清单说明",
        "",
        "- 商品名称、分类、顺序、规格与单价均取自商城公开商品列表接口，保持接口原有顺序，未做人工改名、归并或重排。",
        "- 同一商品有多个规格时，逐条列出「规格 · 单价」；价格区间取该商品全部 SKU 的最低价至最高价。",
        f"- 购买链接均保留代理参数 `shopid={SHOP_ID}`，指向对应商品详情页。",
        f"- {len(generic_skus)} 条 SKU 的后台原文为「默认」或「标准装」。本清单不猜测后台未填写的规格；“默认”标为未标注规格，有明确详情副标题时在括号内原样附上。请以下单页为准。",
        "",
        "## 概览",
        "",
        "| 指标 | 值 |",
        "|---|---|",
        f"| 在售商品 | {len(products)} 个 |",
        f"| SKU | {len(skus)} 条 |",
        f"| 单价范围 | {money(min_price)} ~ {money(max_price)} |",
        "| 分类 | " + "、".join(f"{name} {count} 款" for name, count in categories.items()) + " |",
        "",
        "## 商品明细",
        "",
        "| 序号 | 商品 ID | 分类 | 商品名称 | 规格 / 单价 | 价格区间 | 购买链接 |",
        "| --: | --- | --- | --- | --- | --- | --- |",
    ]

    for index, product in enumerate(products, 1):
        product_skus = product["specValues"]
        prices = [float(sku["price"]) for sku in product_skus]
        price_range = money(min(prices))
        if min(prices) != max(prices):
            price_range += f" ~ {money(max(prices))}"
        spec_cell = "<br>".join(
            sku_text(product, sku) for sku in product_skus
        )
        purchase_url = (
            f"https://elv.wang/pages/product/detail?id={product['id']}&shopid={SHOP_ID}"
        )
        lines.append(
            "| {index} | {id} | {category} | {name} | {specs} | {price_range} | [打开]({url}) |".format(
                index=index,
                id=product["id"],
                category=markdown_cell(product.get("categoryName")),
                name=markdown_cell(product.get("name")),
                specs=spec_cell,
                price_range=price_range,
                url=purchase_url,
            )
        )

    lines.extend(
        [
            "",
            "---",
            "",
            f"*本文件由商城公开接口快照生成；共 {len(products)} 个商品、{len(skus)} 条 SKU。*",
            "",
        ]
    )
    return "\n".join(lines), products, skus


def main() -> None:
    fetched_at = datetime.now(timezone(timedelta(hours=8)))
    data = fetch_products()
    markdown, products, skus = build_markdown(data, fetched_at)
    if data.get("total") != len(products):
        raise ValueError(
            f"接口声明 {data.get('total')} 个商品，实际只返回 {len(products)} 个"
        )
    output = ROOT / f"黄玊宁小店_商品清单_{fetched_at:%Y-%m-%d}.md"
    output.write_text(markdown, encoding="utf-8", newline="\n")
    print(f"已写入：{output}")
    print(f"商品：{len(products)}；SKU：{len(skus)}")


if __name__ == "__main__":
    main()
