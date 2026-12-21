#!/usr/bin/env python3
"""Build an auditable old-shop to ELV-shop link mapping candidate table."""

from __future__ import annotations

import csv
import json
import sys
import unicodedata
import urllib.request
from pathlib import Path


SHOP_ID = "35IZ"
API_URL = "https://elv.wang/requestapi/api/product/list?page=1&pageSize=100"
ROOT = Path(__file__).resolve().parents[1]
SHOP_JSON = ROOT / "data" / "shop.json"
OUTPUT = ROOT / "sources" / "新商城商品链接映射表.csv"

FIELDS = [
    "旧商品ID",
    "旧购买链接",
    "关联产品ID",
    "原商城商品名",
    "候选新商品ID",
    "候选新商品名",
    "新购买链接",
    "匹配方式",
    "迁移状态",
    "核对备注",
]

# 这个旧链接在新商城已发展为同时包含散装粉和条装复合粉的综合商品页。
SPECIAL_CANDIDATES = {
    "9288995": {
        "new_id": 99,
        "match": "规格候选匹配",
        "status": "待确认：旧商品页并入新综合页",
        "note": "旧页为500g无味甘氨酸镁散装原料粉；新商品99同时含500g散装粉与条装复合粉，替换前需确认是否统一指向该页",
    }
}

# 旧链接已从运行数据中清除，但映射表仍需保留这条下架审计记录。
RETIRED_LINKS = {
    "https://huangsuning.yuanchu.cloud/goods/14": {
        "old_id": "14",
        "url": "https://huangsuning.yuanchu.cloud/goods/14",
        "product_ids": ["P104", "P105"],
        "mall_names": ["牛磺熊去氧胆酸"],
        "status": "已下架，链接已清空",
        "note": "旧商城已下架，旧链接已清空；产品卡与案例保留；新商城当前未见对应商品",
    }
}

POST_MIGRATION_AUDIT = {
    "9288995": {
        "迁移状态": "迁移后清空：规格不一致",
        "核对备注": "旧页对应P065甘氨酸镁原料粉；新商品99的规格口径与该资料不一致（镁含量更低），P065购买链接已清空，产品卡与案例保留",
    }
}


def normalize(value: str) -> str:
    value = unicodedata.normalize("NFKC", value or "").lower()
    return "".join(char for char in value if char.isalnum())


def fetch_products() -> list[dict]:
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
    products = payload["data"]["list"]
    if payload["data"]["total"] != len(products):
        raise RuntimeError("商城接口未返回完整商品列表")
    return products


def collect_old_links(old_products: dict) -> dict[str, dict]:
    links: dict[str, dict] = {}
    for product_id, product in old_products.items():
        url = str(product.get("url") or "")
        if "/goods/" not in url:
            continue
        entry = links.setdefault(
            url,
            {
                "old_id": url.rsplit("/", 1)[-1],
                "url": url,
                "product_ids": [],
                "mall_names": [],
            },
        )
        entry["product_ids"].append(product_id)
        mall_name = str(product.get("mallName") or "").strip()
        if mall_name and mall_name not in entry["mall_names"]:
            entry["mall_names"].append(mall_name)
    for url, retired in RETIRED_LINKS.items():
        links.setdefault(url, retired)
    return links


def new_url(product_id: int | str | None) -> str:
    if not product_id:
        return ""
    return (
        f"https://elv.wang/pages/product/detail?id={product_id}"
        f"&shopid={SHOP_ID}"
    )


def main() -> None:
    old_products = json.loads(SHOP_JSON.read_text(encoding="utf-8-sig"))["products"]
    old_links = collect_old_links(old_products)
    new_products = fetch_products()
    new_by_name = {normalize(product["name"]): product for product in new_products}

    rows = []
    used_new_ids: set[int] = set()
    for entry in old_links.values():
        names = entry["mall_names"]
        exact_hits = []
        for name in names:
            new_product = new_by_name.get(normalize(name))
            if new_product and new_product not in exact_hits:
                exact_hits.append(new_product)

        new_product = exact_hits[0] if len(exact_hits) == 1 else None
        special = SPECIAL_CANDIDATES.get(entry["old_id"])
        retired = RETIRED_LINKS.get(entry["url"])
        if retired:
            new_product = None
            match = "旧商品已下架"
            status = retired["status"]
            note = retired["note"]
        elif special:
            new_product = next(
                product
                for product in new_products
                if product["id"] == special["new_id"]
            )
            match = special["match"]
            status = special["status"]
            note = special["note"]
        elif new_product:
            if len(names) > 1:
                match = "名称完全一致（旧页含多个商品名）"
                status = "名称匹配，需按SKU复核"
                note = "旧页名称集合中有一项与新商品名完全一致；新页可能已合并多个旧商品"
            else:
                match = "名称完全一致"
                status = "名称匹配，待SKU复核"
                note = "名称经全半角、大小写和标点规范化后一致"
        else:
            match = "无匹配"
            status = "待人工确认"
            note = "当前新商城列表中未找到对应商品；暂不要替换这条旧链接"

        if new_product:
            used_new_ids.add(int(new_product["id"]))

        rows.append(
            {
                "旧商品ID": entry["old_id"],
                "旧购买链接": entry["url"],
                "关联产品ID": "、".join(entry["product_ids"]),
                "原商城商品名": "；".join(names),
                "候选新商品ID": new_product["id"] if new_product else "",
                "候选新商品名": new_product["name"] if new_product else "",
                "新购买链接": new_url(new_product["id"] if new_product else None),
                "匹配方式": match,
                "迁移状态": status,
                "核对备注": note,
            }
        )

    existing_rows = []
    if OUTPUT.exists():
        with OUTPUT.open(encoding="utf-8-sig", newline="") as handle:
            existing_rows = list(csv.DictReader(handle))
    generated_by_id = {row["旧商品ID"]: row for row in rows}
    existing_ids = {row["旧商品ID"] for row in existing_rows}
    merged_rows = [
        generated_by_id.get(row["旧商品ID"], row) for row in existing_rows
    ]
    merged_rows.extend(
        row for row in rows if row["旧商品ID"] not in existing_ids
    )
    rows = merged_rows
    for row in rows:
        audit = POST_MIGRATION_AUDIT.get(row["旧商品ID"])
        if audit:
            row.update(audit)
    used_new_ids = {
        int(row["候选新商品ID"])
        for row in rows
        if row["候选新商品ID"]
    }

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)

    unmatched_new = [
        product for product in new_products if int(product["id"]) not in used_new_ids
    ]
    print(f"已写入：{OUTPUT}")
    print(f"旧链接：{len(rows)}；已生成候选：{sum(bool(row['候选新商品ID']) for row in rows)}")
    print(f"未匹配旧链接：{sum(not row['候选新商品ID'] for row in rows)}")
    print(
        "未被旧链接引用的新商品："
        + "；".join(
            f"{product['id']} {product['name']}" for product in unmatched_new
        )
    )


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
