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
| 购物链接 | 当前 122 条源表记录保留 `elv.wang` 代理链接；历史替换记录为 124 条 |
| 已清空链接 | P065、P104、P105、P128 已标记未上架；产品卡与案例保留 |
| 链接映射 | 69 个旧链接中 68 个已替换，1 个因旧商品下架而清空 |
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
│  ├─ 链接替换核对.csv
│  ├─ 链接清空记录.csv
│  └─ 链接迁移核对说明.md
├─ tools/
│  ├─ fetch_elv_shop.py      刷新当前代理小店商品清单
│  └─ build_shop_link_mapping.py
├─ index.html                本地静态壳页，不入库
└─ 黄玊宁小店_商品清单_2026-12-20.md
```

站点壳页 `index.html` 不在 Git 仓库中，只保留在新项目本地并用于新静态网址部署。它已经指向 `elv_peifangpan`，数据更新并产生新提交后需要同步更新 `BUILD_SHA`。

## 数据更新与发布（必做）

新壳页使用固定提交 SHA，不跟随 `main` 自动漂移。只修改源文件、重建数据、提交并推送新仓库还不够；如果不同时更新并上传 `index.html`，线上页面仍会读取 `BUILD_SHA` 指向的旧提交。

每次更新产品、商城、科普、案例或其他数据时，按下面顺序操作：

1. 修改 `sources/` 或对应源文件，运行生成器重建 `data/`。
2. 校验差异，提交并推送 `liuchenyu26131/elv_peifangpan`。
3. 用 `git rev-parse HEAD` 取得新提交的完整 SHA。
4. 将本地 `index.html` 的 `BUILD_SHA` 更新为该完整 SHA。
5. 把更新后的 `index.html` 上传到新静态服务器地址。
6. 检查服务器返回的 `BUILD_SHA` 与 GitHub 最新提交一致，并验证新 SHA 下的 jsDelivr 数据。

当前壳页的产品索引、商城数据、科普和案例数据都以 `BUILD_SHA` 为统一版本入口，不再使用单独的浏览器版本缓存。静态 HTML 本身仍可能被浏览器或 WebView 缓存；上传后若仍看到旧页，应强制刷新或清除该站点的浏览器缓存。

发布时必须记住：

- GitHub 推送成功不等于线上已经更新。
- `index.html` 被 `.gitignore` 排除，不会随仓库推送。
- 数据提交后漏改或漏传 `index.html`，线上就会继续使用旧提交的数据。
- 上传壳页是人工步骤；未上传时，新仓库可以作为回滚或待发布版本，但线上不会自动切换。

## 链接数据

`data/shop.json` 是运行数据，不是长期编辑入口。标准源表 137 行中，当前 122 行保留新代理链接，P065、P104、P105、P128 四行已清空链接并标为未上架，其余 11 行是未上架空值或有赞等非旧商城链接。

购物链接的维护流程应保持为：

```text
sources/商城产品购买链接_标准版.csv
  -> build_shop_data.py
  -> data/shop.json
```

`build_shop_data.py` 已改为只读取项目内 `sources/` 源文件。生成器已测试通过，生成的产品内容和现有 `data/shop.json` 完全一致。

`新商城商品链接映射表.csv` 按旧商城 69 个唯一购物链接生成，68 个历史上有候选映射。牛磺熊去氧胆酸旧链接 `goods/14` 已随旧商品下架而清空，对应 P104、P105 仍保留产品卡和案例；P128 是已被 P129 替代的旧配方；P065 因新商品 99 的镁含量口径低于 P065 自身资料，也已清空购买链接。逐行替换记录在 `链接替换核对.csv`，清空记录在 `链接清空记录.csv`。

生成后的 `data/shop.json` 有 128 个产品，共 348 处新代理链接引用，旧商城引用为 0。P065、P104、P105、P128 的 `url` 为空、`primary` 为 `null`、状态为未上架，页面不会显示购买按钮。运行数据中的规格和价格暂未根据新商城重新抓取。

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
