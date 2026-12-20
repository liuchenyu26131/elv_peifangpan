# elv_peifangpan 配方盘数据项目

本文件夹是 GitHub 仓库 [`liuchenyu26131/elv_peifangpan`](https://github.com/liuchenyu26131/elv_peifangpan) 的本地项目目录。

新项目用于维护独立的配方盘运行数据、代理小店商品清单，以及后续的站点壳页配置。原仓库 [`liuchenyu26131/buji-chengfen`](https://github.com/liuchenyu26131/buji-chengfen) 继续保留原数据和完整提交历史。

## 当前状态

| 项目 | 状态 |
|---|---|
| 新仓库 | `liuchenyu26131/elv_peifangpan`，公开仓库，默认分支 `main` |
| 数据基线 | 原仓库提交 `3242b2134ee7f544b7caa899149f91dfa463ba68` 的当前文件快照 |
| 新仓库快照提交 | `59f33138d418b40c2793e1dc0e30f0d0a9aa680c` |
| 原提交历史 | 未复制；新仓库从独立根提交开始 |
| 数据快照 | 387 个跟踪文件，Git tree 与原提交一致 |
| 购物链接 | 尚未修改，`data/shop.json` 仍是原商城链接 |
| 链接迁移准备 | 源文件与映射表已迁入 `sources/`；68 个旧链接有候选，1 个待确认 |
| 站点壳页 | 本地 `index.html` 已指向新仓库；不入库，后续在新静态网址单独部署 |

## 目录结构

```text
elv_peifangpan/
├─ data/
│  ├─ cases/                 案例运行数据
│  ├─ p/                     产品卡运行数据
│  ├─ science/               科普分片
│  ├─ shop.json              商城规格、价格和购物链接
│  └─ ...                    站点运行数据及索引
├─ build_cases_data.py
├─ build_science.py
├─ build_shop_data.py
├─ case_product_map.json
├─ sources/
│  ├─ 商城产品购买链接_标准版.csv
│  ├─ 产品主表.csv
│  ├─ 产品使用卡_商城商品对照表.md
│  ├─ 新商城商品链接映射表.csv
│  └─ 链接迁移核对说明.md
├─ tools/
│  ├─ fetch_elv_shop.py      刷新当前代理小店商品清单
│  └─ build_shop_link_mapping.py
├─ index.html                本地静态壳页，不入库
└─ 黄玊宁小店_商品清单_2026-12-20.md
```

站点壳页 `index.html` 不在 Git 仓库中，只保留在新项目本地并用于新静态网址部署。它已经指向 `elv_peifangpan`，数据更新并产生新提交后需要同步更新 `BUILD_SHA`。

## 链接数据

`data/shop.json` 是运行数据，不是长期编辑入口。当前有 360 处旧商城链接引用，对应 69 个旧商品链接。

购物链接的维护流程应保持为：

```text
sources/商城产品购买链接_标准版.csv
  -> build_shop_data.py
  -> data/shop.json
```

`build_shop_data.py` 已改为只读取项目内 `sources/` 源文件。生成器已测试通过，生成的产品内容和现有 `data/shop.json` 完全一致。

`新商城商品链接映射表.csv` 按旧商城 69 个唯一购物链接生成。当前 68 个有候选新商品，其中大部分来自规范化后的商品名精确匹配；候选仍需在正式写入标准 CSV 前按 SKU、规格和价格复核。牛磺熊去氧胆酸旧链接暂无新商城候选，不能自动替换。

需要刷新映射表时运行：

```powershell
python tools\build_shop_link_mapping.py
```

## 商品清单

`黄玊宁小店_商品清单_2026-12-20.md` 记录代理入口 `https://elv.wang/?shopid=35IZ` 的快照，包含 69 个商品、122 条 SKU，以及商品名称、规格、价格和带代理参数的购买链接。

需要刷新时运行：

```powershell
python tools\fetch_elv_shop.py
```

脚本会把结果写回本项目根目录，并按抓取日期命名。

## 维护边界

- 新站和新配方盘数据只修改本项目及 `elv_peifangpan` 仓库。
- 原 `buji-chengfen` 仓库保留为旧站数据和历史备份，不接收新项目的修改。
- 不直接修改生成的科普分片、案例分片和产品卡 JSON。
- 更新购物链接时优先修改标准 CSV，再重建 `data/shop.json`。
- 新静态网址的壳页使用固定提交 SHA，避免 jsDelivr 缓存导致新旧数据混用。
- 案例图片目前仍引用独立仓库 `liuchenyu26131/case-images`，本次数据迁移没有修改这些图片地址。
