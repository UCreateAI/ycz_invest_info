---
title: 全球金融机构 Wiki · 投资 / 量化 / 对冲 / 做市 / AI 金融
part: 21_org_wiki
order: 0
desc: 这不是一份“机构名单”，而是一套看懂金融机构怎么赚钱的操作手册。
origin: financial_org/README.md
source: wiki
---
# 全球金融机构 Wiki · 投资 / 量化 / 对冲 / 做市 / AI 金融

> 这不是一份“机构名单”，而是一套**看懂金融机构怎么赚钱**的操作手册。
> 每个机构都回答同一组问题：**替谁做事 → 卖什么 → 怎么收费 → 成本是什么 → 利润从哪来 → 用什么策略/模型 → AI 改善了哪项经济性 → 风险在哪里。**
>
> 覆盖：资产管理、投资银行、对冲基金、做市商、中国量化私募、AI 原生金融、金融科技、金融数据终端、另类资管、保险资管、保险控股。
> **纯商业银行（工行、农行、建行等）不单独建页**，只在“市值榜/生态图”里作为参照出现。
>
> 目前收录 **95 家机构页**、11 个类别、**8 篇旗舰深度拆解**，另附 15 篇方法论/榜单/案例/趋势文档 + 数据 CSV；机构页约 1.9 万行，全库约 2.92 万行。

静态索引 · 全文搜索 · 数据看板 · [五年趋势](../21_org_wiki/014_13_trends.md) · [机构组合](../21_org_wiki/015_14_asset_allocation.md) · [写作指南](../21_org_wiki/019__writing_guide.md) · [全球版图](../21_org_wiki/001_00_global_landscape.md) · [中国榜单](../21_org_wiki/010_09_china_finance_rankings.md) · [对比矩阵](../21_org_wiki/011_10_global_org_matrix.md) · [数据附录](../21_org_wiki/013_12_data_appendix.md) · [术语速查](../21_org_wiki/008_07_glossary.md)

> **阅读方式**：直接双击 `index.html` 打开排版后的 HTML 版本；页面右侧有本页目录，顶部有阅读进度条与全文搜索入口。
> 新增/修改 Markdown 后依次运行 `python _build_index.py` 和 `python _build_site.py` 重新生成（后者会重建 `search.html` 与 `search-index.js`）。

---

## 0. 先读这一页（5 分钟）

金融机构看起来千差万别，但赚钱方式基本逃不出六种：

| # | 赚钱方式 | 一句话 | 代表 |
|---|---|---|---|
| 1 | **收规模的钱** | 按 AUM 收 bps 管理费，规模越大越赚 | 贝莱德、先锋、富达 |
| 2 | **收交易的钱** | 承销、并购、经纪、做市，按交易/价差收费 | 高盛、摩根士丹利、Jane Street |
| 3 | **收业绩的钱** | 管理费打底，业绩报酬（carry/2-20）放大 | 桥水、Citadel、黑石 |
| 4 | **收风险的钱** | 用资产负债表承担信用/流动性/久期风险，赚利差 | 银行、Apollo、伯克希尔保险 |
| 5 | **收服务的钱** | 数据终端、软件、SaaS、云，按订阅/用量收费 | 彭博、MSCI、恒生电子 |
| 6 | **收流量的钱** | 支付、信贷、财富代销，按 take rate/技术服务费收费 | 蚂蚁、腾讯金融科技、奇富 |

**三个最重要的区分**：

1. **AUM ≠ 收入 ≠ 市值**。1 万亿美元 AUM，按 20bp 收费只有 20 亿美元收入；市值是市场对利润的定价。
2. **beta ≠ alpha**。牛市里人人赚钱，不代表有投资能力；要看扣除市场上涨后的超额收益。
3. **AI ≠ 自动赚钱**。AI 只有落到“降本、增收、控损、提效、卖铲子”中的一项，才会变成利润。

---

## 1. 范围与边界

### 1.1 收录什么

- **资产管理**：公募、ETF、养老、固定收益、多资产、私人市场。
- **投资银行/券商**：并购顾问、股权/债券承销、销售交易、研究、财富管理。
- **对冲基金**：宏观、多策略、事件驱动、量化、信用、CTA。
- **做市商/自营交易**：股票、期权、ETF、外汇、固收、加密。
- **中国量化私募**：指数增强、市场中性、CTA、期权、高频。
- **AI 原生金融**：AI 原生对冲基金、AI 信贷、AI 投研。
- **金融科技**：支付、信贷科技、财富科技、金融 IT。
- **金融数据/终端**：彭博、LSEG、标普全球、MSCI。
- **另类资管**：私募股权、私募信贷、房地产、基础设施。
- **保险控股/综合投资**：伯克希尔·哈撒韦。

### 1.2 不收录什么

- **纯商业银行**：以存贷款、结算、净息差为主营的银行（工行、农行、建行、中行、招行等）。它们出现在市值榜参照中，但不单独建页。
- **纯交易所/清算所**：作为金融基础设施，仅在数据终端/做市章节提及。
- **加密货币交易所/项目**：除非其业务与做市、资管直接相关。

> 说明：高盛、摩根士丹利、摩根大通投行、美银证券、花旗、瑞银等属于“投资银行/券商”或“银行旗下的投行/资管部门”，不是纯商业银行，因此收录；但会在页内注明其与母行的关系。

---

## 2. 全球金融生态图

```text
资金端                         中介/管理                     资产端
┌──────────────┐        ┌────────────────────┐        ┌──────────────┐
│ 养老金/主权基金 │──────▶│ 资产管理公司        │──────▶│ 股票/债券/ETF │
│ 保险公司        │        │ 公募/ETF/养老       │        │ 私募股权/信贷 │
│ 高净值/零售     │        │ 多资产/固收         │        │ 房地产/基建   │
│ 企业/家办       │        └────────────────────┘        └──────────────┘
└──────────────┘                  │
        │                         │ 交易/做市/承销
        │                         ▼
        │        ┌────────────────────────────────────┐
        └───────▶│ 投资银行 / 券商 / 做市商 / 对冲基金 │
                 │ 并购、IPO、债券、销售交易、做市      │
                 └────────────────────────────────────┘
                                  │
                                  ▼
                 ┌────────────────────────────────────┐
                 │ 服务层：数据终端、金融 IT、评级、指数 │
                 │ 彭博、LSEG、标普、MSCI、恒生、顶点    │
                 └────────────────────────────────────┘
```

**谁承担风险，谁收风险的钱**：

- 资管公司：主要收“管理费”，风险由客户承担（但公司怕赎回和声誉风险）。
- 对冲基金：收“管理费 + 业绩报酬”，风险由基金/投资者承担，管理人用杠杆放大。
- 做市商：用自有资本承担库存风险，赚价差；风险在自家资产负债表上。
- 投行：承销/交易中可能短暂持有库存，赚费用和价差。
- 保险：收保费、承担赔付风险，用浮存金投资。
- 金融科技：撮合/技术服务为主，部分用自有资金或担保承担信用风险。

---

## 3. 目录结构

```text
financial_org/
├── README.md                     ← 你在这里
├── _writing_guide.md             ← 写作口径与事实纪律
├── _template.md                  ← 机构页模板
├── _deep_dive_template.md        ← 旗舰深度拆解模板
├── 00_global_landscape.md        ← 全球版图、榜单、机构总表
├── 01_business_models.md         ← 十种盈利模式（公式 + 算例）
├── 02_ai_profit_map.md           ← AI 在金融里怎么赚钱
├── 03_strategy_models_algorithms.md ← 策略/模型/算法总谱
├── 04_risk_management.md         ← 风险管理框架与案例
├── 05_due_diligence_checklist.md ← 机构尽调清单
├── 06_china_finance_map.md       ← 中国投行/公募/量化/金融科技地图
├── 07_glossary.md                ← 金融术语速查
├── 08_ai_finance_cases.md        ← 10 个 AI 金融案例拆解
├── 09_china_finance_rankings.md  ← 中国投行/公募/量化/保险/PE/金融科技榜单
├── 10_global_org_matrix.md       ← 65 家机构横向对比矩阵
├── 11_financial_statement_guide.md ← 金融机构财报阅读指南
├── 12_data_appendix.md           ← 上市机构 2024 营收/利润/AUM 数据附录
├── 13_trends.md                  ← 2020–2024 五年趋势复盘
├── 14_asset_allocation.md        ← 机构组合：按风险桶配置
├── data/
│   ├── README.md                 ← 数据字段与更新方法
│   ├── org_metrics_2024.csv      ← 2024 机构指标表
│   └── org_trends_2020_2024.csv  ← 2020–2024 趋势数据
├── index.html                    ← 可浏览索引（已生成 HTML 渲染版，搜索/分类筛选）
├── search.html                   ← 全文搜索页（覆盖全部页面正文）
├── search-index.js               ← 全文搜索索引（构建产物）
├── dashboard.html                ← 数据看板（从 CSV 自动生成）
├── trends.html                   ← 五年趋势图（从 CSV 自动生成）
├── _build_index.py               ← 重新生成首页索引（扫描机构目录）
├── _build_site.py                ← 重新生成全部 HTML 页面、侧边栏与搜索索引
├── _build_dashboard.py           ← 从 CSV 重新生成 dashboard.html
├── _build_trends.py              ← 从 CSV 重新生成 trends.html
│
├── asset_manager/                ← 资产管理
├── investment_bank/              ← 投资银行/券商
├── hedge_fund/                   ← 对冲基金
├── market_maker/                 ← 做市商/自营交易
├── quant_private_fund/           ← 中国量化私募
├── ai_native/                    ← AI 原生金融
├── ai_fintech/                   ← 金融科技/AI 金融平台
├── fintech_data/                 ← 金融数据/终端
├── alternatives/                 ← 另类资管（PE/信贷/不动产）
├── insurance_asset_manager/      ← 保险资管（国寿/平安/泰康/太保）
└── insurance_holding/            ← 保险控股/综合投资
```

---

## 4. 机构总索引

> 规模数字只作“量级参照”，不同来源口径差异很大；具体见各机构页与 [全球版图](../21_org_wiki/001_00_global_landscape.md)。
> AI 强度是作者的主观评分：★=低，★★=中，★★★=高（用于快速筛选，不是精确排名）。

### 4.1 资产管理 Asset Management

| 机构 | 一句话 | 规模量级 | 核心利润来源 | AI | 页面 |
|---|---|---|---:|---|---|
| 贝莱德 BlackRock | 全球最大被动资管 + Aladdin 平台 | AUM 约 12 万亿欧元（2025 末，IPE 口径） | ETF/指数 bps + 技术服务 | ★★★ | [打开](../21_org_wiki/055_README.md) |
| 先锋领航 Vanguard | 低成本指数与“共同持有”结构 | AUM 约 10.2 万亿欧元 | 低费率 × 巨大规模 | ★★ | [打开](../21_org_wiki/068_README.md) |
| 富达投资 Fidelity | 零售经纪、养老金、主动基金 | AUM 约 6.0 万亿欧元 | 基金管理费 + 经纪/养老 | ★★★ | [打开](../21_org_wiki/061_README.md) |
| 道富 State Street | 托管 + 指数 ETF（SPDR） | AUM 约 4.8 万亿欧元 | 托管服务费 + ETF 管理费 + 净息差 | ★★ | [打开](../21_org_wiki/067_README.md) |
| 摩根大通资管 J.P. Morgan AM | 银行系全球资管平台 | AUM 约 3.6 万亿欧元 | 主动/被动管理费 + 另类 | ★★★ | [打开](../21_org_wiki/064_README.md) |
| 高盛资管 GSAM | 投行系资管 + 另类 | AUM 约 2.9 万亿欧元 | 管理费 + 另类业绩报酬 | ★★★ | [打开](../21_org_wiki/063_README.md) |
| 资本集团 Capital Group | 主动基本面、多基金经理制 | AUM 约 2.8 万亿欧元 | 主动管理费 | ★★ | [打开](../21_org_wiki/058_README.md) |
| 东方汇理 Amundi | 欧洲最大资管之一 | AUM 约 2.4 万亿欧元 | 零售/机构管理费 + ETF | ★★ | [打开](../21_org_wiki/054_README.md) |
| 品浩 PIMCO | 固定收益主动管理龙头 | AUM 约 1.9 万亿欧元 | 固收管理费 + 业绩报酬 | ★★★ | [打开](../21_org_wiki/065_README.md) |
| 纽约梅隆投资 BNY Investments | 托管行系资管 | AUM 约 1.9 万亿欧元 | 指数/主动管理费 + 托管协同 | ★★ | [打开](../21_org_wiki/057_README.md) |

[→ 资产管理类别首页](../21_org_wiki/053_README.md)

### 4.2 投资银行/券商 Investment Banks

| 机构 | 一句话 | 核心利润来源 | AI | 页面 |
|---|---|---|---|---|
| 高盛 Goldman Sachs | 并购顾问 + 销售交易 + 资管 | 顾问费、承销费、交易价差 | ★★★ | [打开](../21_org_wiki/104_README.md) |
| 摩根士丹利 Morgan Stanley | 财富管理 + 投行 + 交易 | 财富管理费、顾问/承销费 | ★★★ | [打开](../21_org_wiki/109_README.md) |
| 摩根大通企业与投资银行 J.P. Morgan CIB | 全能投行，规模领先 | 承销/顾问 + FICC/股票交易 | ★★★ | [打开](../21_org_wiki/108_README.md) |
| 美银证券 BofA Securities | 债承、杠杆融资、销售交易 | 承销费、交易、净息差 | ★★ | [打开](../21_org_wiki/097_README.md) |
| 花旗 Citigroup | 全球网络、跨境交易与托管 | 交易、承销、跨境服务 | ★★ | [打开](../21_org_wiki/101_README.md) |
| 瑞银 UBS | 全球财富管理 + 投行 | 财富管理费、交易、承销 | ★★★ | [打开](../21_org_wiki/111_README.md) |
| 中金公司 CICC | 中国高端投行、跨境交易 | 承销/顾问费、交易 | ★★ | [打开](../21_org_wiki/099_README.md) |
| 中信证券 CITIC Securities | 中国综合券商龙头 | 经纪、承销、资管、自营 | ★★★ | [打开](../21_org_wiki/100_README.md) |

> 巴克莱、法国巴黎银行、德意志银行、汇丰控股的投行/交易业务，见[类别首页](../21_org_wiki/096_README.md)速览。

### 4.3 对冲基金 Hedge Funds

| 机构 | 一句话 | 核心策略 | 规模量级 | AI | 页面 |
|---|---|---|---|---|---|
| 桥水 Bridgewater | 全球宏观 + 风险平价 | 宏观、风险平价 | 约 900–1,200 亿美元 | ★★ | [打开](../21_org_wiki/078_README.md) |
| 千禧 Millennium | 多策略“pod 工厂” | 多策略、相对价值 | 约 700–800 亿美元 | ★★★ | [打开](../21_org_wiki/084_README.md) |
| 城堡 Citadel | 多策略 + 做市（Citadel Securities） | 多策略、股票、固收、商品 | 约 600–700 亿美元 | ★★★ | [打开](../21_org_wiki/079_README.md) |
| 埃利奥特 Elliott | 事件驱动/激进投资 | 维权、困境、信用 | 约 700 亿美元 | ★★ | [打开](../21_org_wiki/082_README.md) |
| 英仕曼 Man Group | 上市对冲基金，量化/多策略 | CTA、量化、信用 | 约 1,700 亿美元 | ★★★ | [打开](../21_org_wiki/083_README.md) |
| 德劭 D.E. Shaw | 量化 + 多策略 | 统计套利、ML | 约 600–700 亿美元 | ★★★ | [打开](../21_org_wiki/081_README.md) |
| AQR | 因子投资/系统化 | 价值、动量、carry、防御 | 约 1,000–1,200 亿美元 | ★★★ | [打开](../21_org_wiki/076_README.md) |
| 双西格玛 Two Sigma | 数据驱动量化 | 统计套利、ML | 约 600 亿美元 | ★★★ | [打开](../21_org_wiki/087_README.md) |
| Point72 | 多策略平台 | 股票多空、宏观、量化 | 约 350 亿美元 | ★★★ | [打开](../21_org_wiki/085_README.md) |
| Balyasny | 多策略平台 | 股票、信用、宏观 | 约 200 亿美元 | ★★★ | [打开](../21_org_wiki/077_README.md) |
| 文艺复兴科技 Renaissance | 量化鼻祖 | 统计套利、短期信号 | 约 500–600 亿美元 | ★★★ | [打开](../21_org_wiki/086_README.md) |

[→ 对冲基金类别首页](../21_org_wiki/075_README.md)

### 4.4 做市商/自营交易 Market Makers

| 机构 | 一句话 | 主要市场 | 核心利润来源 | AI | 页面 |
|---|---|---|---|---|---|
| 城堡证券 Citadel Securities | 全球最大非银做市商之一 | 美股、期权、固收、外汇 | 买卖价差 + 内部化 | ★★★ | [打开](../21_org_wiki/113_README.md) |
| Jane Street | ETF/期权/债券做市 + 量化交易 | ETF、期权、债券、加密 | 价差 + 套利 | ★★★ | [打开](../21_org_wiki/115_README.md) |
| Virtu Financial | 上市高频做市商 | 全球多资产 | 价差 + rebate | ★★ | [打开](../21_org_wiki/120_README.md) |
| Optiver | 期权做市龙头 | 期权、期货、ETF | 期权价差 + 波动率 | ★★★ | [打开](../21_org_wiki/118_README.md) |
| XTX Markets | AI/ML 驱动外汇做市 | 外汇、股票、商品 | 价差 + 预测 | ★★★ | [打开](../21_org_wiki/121_README.md) |
| 海纳国际 SIG | 期权/ETF 做市 + 自营 | 期权、ETF、股票 | 价差 + 统计套利 | ★★★ | [打开](../21_org_wiki/119_README.md) |
| Jump Trading | 高频/算法交易 | 期货、加密、股票 | 速度 + 价差 | ★★★ | [打开](../21_org_wiki/117_README.md) |
| HRT | 算法交易/高频 | 美股、期货 | 价差 + 微观结构 | ★★★ | [打开](../21_org_wiki/114_README.md) |

> Flow Traders、DRW、GTS 见[类别首页](../21_org_wiki/112_README.md)速览。

### 4.5 中国量化私募 Quant Private Funds

| 机构 | 一句话 | 主要策略 | 规模量级（公开报道） | AI | 页面 |
|---|---|---|---|---|---|
| 幻方量化 High-Flyer | 国内头部量化 + DeepSeek | 指数增强、中性、高频 | 数百亿元 | ★★★ | [打开](../21_org_wiki/125_README.md) |
| 灵均投资 Lingjun | 多策略量化，AI/算力投入大 | 指数增强、中性、CTA | 数百亿元 | ★★★ | [打开](../21_org_wiki/127_README.md) |
| 九坤投资 Ubiquant | 量化+AI 研究平台 | 指数增强、中性、CTA | 数百亿元 | ★★★ | [打开](../21_org_wiki/132_README.md) |
| 明汯投资 Minghong | 老牌量化，多策略 | 指数增强、中性、CTA | 数百亿元 | ★★★ | [打开](../21_org_wiki/129_README.md) |
| 宽德投资 Quantstar | 高频/多策略头部 | 指数增强、中性、高频 | 约 600 亿元（2026 Q2 报道） | ★★★ | [打开](../21_org_wiki/131_README.md) |
| 衍复投资 Yanfu | 大容量量化代表 | 指数增强、中性 | 800–900 亿元梯队 | ★★★ | [打开](../21_org_wiki/134_README.md) |
| 鸣石基金 Mingshi | 规模快速提升 | 指数增强、中性 | 700–800 亿元梯队 | ★★ | [打开](../21_org_wiki/130_README.md) |
| 诚奇资产 Chengqi | 头部量化，策略成熟 | 指数增强、中性 | 700–800 亿元梯队 | ★★ | [打开](../21_org_wiki/124_README.md) |

> 世纪前沿、顽岩资产、龙旗科技等 500–800 亿元梯队，见[类别首页](../21_org_wiki/122_README.md)速览。

### 4.6 AI 原生金融 AI-Native

| 机构 | 一句话 | 商业模式 | 规模量级 | AI | 页面 |
|---|---|---|---|---|---|
| 高盈量化 Going Quant | AI 原生高频交易架构 | 量化基金/技术平台 | AUM 约 32–33 亿美元（榜单口径） | ★★★ | [打开](../21_org_wiki/033_README.md) |
| Situational Awareness | 前 OpenAI 研究者创办，重仓 AI 基础设施 | 对冲基金 | 约 15 亿美元 | ★★★ | [打开](../21_org_wiki/034_README.md) |
| Upstart | AI 信贷撮合平台 | 平台费/利息/服务费 | 上市，营收十亿美元量级 | ★★★ | [打开](../21_org_wiki/035_README.md) |
| AlphaSense | AI 投研情报平台 | SaaS 订阅 | 未上市，独角兽 | ★★★ | [打开](../21_org_wiki/032_README.md) |

### 4.7 金融科技/AI 金融平台 AI Fintech

| 机构 | 一句话 | 核心收入 | AI | 页面 |
|---|---|---|---|---|
| 蚂蚁集团 Ant Group | 支付 + 信贷 + 财富 + 保险科技 | 技术服务费、支付费、分销费 | ★★★ | [打开](../21_org_wiki/021_README.md) |
| 腾讯金融科技 Tencent Fintech | 微信支付 + 理财 + 微众银行 | 支付费、分销、技术服务 | ★★★ | [打开](../21_org_wiki/028_README.md) |
| 京东科技 JD Technology | 供应链金融 + 消费金融 + 企业服务 | 技术服务、利息、佣金 | ★★★ | [打开](../21_org_wiki/026_README.md) |
| 度小满 Du Xiaoman | AI 信贷 + 财富 + 云 | 信贷技术服务、分销 | ★★★ | [打开](../21_org_wiki/024_README.md) |
| 奇富科技 Qifu | 信贷科技平台 | 撮合服务费、担保费 | ★★★ | [打开](../21_org_wiki/027_README.md) |
| 易鑫集团 Yixin | 汽车金融平台 | 贷款撮合、SaaS、广告 | ★★★ | [打开](../21_org_wiki/030_README.md) |
| 恒生电子 Hundsun | 金融 IT + 资管系统 | 软件许可、实施、运维、SaaS | ★★★ | [打开](../21_org_wiki/025_README.md) |
| 顶点软件 Apex | 证券/资管 IT | 软件、定制开发、运维 | ★★ | [打开](../21_org_wiki/023_README.md) |

> 商汤科技、百融云创、同花顺、东方财富见[类别首页](../21_org_wiki/020_README.md)速览。

### 4.8 金融数据/终端 Fintech Data

| 机构 | 一句话 | 核心收入 | AI | 页面 |
|---|---|---|---|---|
| 彭博 Bloomberg | 全球金融终端 + 数据 + 新闻 | 终端订阅、企业数据、交易系统 | ★★★ | [打开](../21_org_wiki/071_README.md) |
| 伦交所集团 LSEG | Refinitiv 数据 + 指数 + 交易后 | 订阅、交易、清算 | ★★★ | [打开](../21_org_wiki/072_README.md) |
| 标普全球 S&P Global | 评级 + 市场情报 + 指数 | 评级费、订阅、指数授权 | ★★★ | [打开](../21_org_wiki/074_README.md) |
| MSCI | 指数 + 分析 + ESG | 指数授权、订阅、资产挂钩费 | ★★★ | [打开](../21_org_wiki/073_README.md) |

> FactSet、晨星、Kensho 见[类别首页](../21_org_wiki/070_README.md)速览。

### 4.9 另类资管 Alternatives

| 机构 | 一句话 | 核心策略 | 规模量级 | AI | 页面 |
|---|---|---|---|---|---|
| 黑石 Blackstone | 全球最大另类资管 | PE、地产、信贷、对冲基金方案 | AUM 超 1 万亿美元 | ★★★ | [打开](../21_org_wiki/042_README.md) |
| KKR | PE + 信贷 + 基础设施 | 杠杆收购、私募信贷、实物资产 | AUM 约 6,000 亿美元 | ★★★ | [打开](../21_org_wiki/048_README.md) |
| 阿波罗 Apollo | 信贷 + 保险永续资本 | 私募信贷、保险、PE | AUM 约 7,000 亿美元 | ★★★ | [打开](../21_org_wiki/038_README.md) |
| 凯雷 Carlyle | PE + 信贷 + 地产 + 保险 | 行业型 PE、二级、政商网络 | AUM 约 4,000 亿美元量级 | ★★★ | [打开](../21_org_wiki/044_README.md) |
| Ares Management | 私募信贷 + PE + 保险 | 信贷打底、保险资金、二级 | AUM 约 5,000 亿美元量级 | ★★★ | [打开](../21_org_wiki/039_README.md) |
| EQT | PE + 基础设施 + 房地产 + 信贷 | 北欧工业基因、主题投资 | AUM 约 3,000 亿欧元量级 | ★★★ | [打开](../21_org_wiki/046_README.md) |
| CVC Capital Partners | PE + 信贷 + 二级 | 欧洲中大型并购 | AUM 约 2,000 亿欧元量级 | ★★★ | [打开](../21_org_wiki/045_README.md) |
| 贝恩资本 Bain Capital | PE + 信贷 + 公开市场 + 房地产 | 咨询方法 + 投后改造 | AUM 约 2,000 亿美元量级 | ★★★ | [打开](../21_org_wiki/040_README.md) |
| TPG | PE + 成长 + 影响力 + 房地产 | 科技/医疗/消费 | AUM 约 2,500 亿美元量级 | ★★★ | [打开](../21_org_wiki/051_README.md) |
| Advent International | PE + 成长 | 全球行业聚焦、跨境、投后 | AUM 约 1,000 亿美元量级 | ★★★ | [打开](../21_org_wiki/037_README.md) |
| Warburg Pincus | PE + 成长 | 老牌成长型 PE、长期持有 | AUM 约 1,000 亿美元量级 | ★★★ | [打开](../21_org_wiki/052_README.md) |
| BC Partners | PE + 信贷 | 欧洲大型并购 | AUM 约 400 亿欧元量级 | ★★★ | [打开](../21_org_wiki/041_README.md) |
| Permira | PE + 信贷 | 科技/消费/医疗/服务 | AUM 约 800 亿欧元量级 | ★★★ | [打开](../21_org_wiki/050_README.md) |

### 4.10 保险控股/综合投资 Insurance Holding

| 机构 | 一句话 | 核心利润来源 | AI | 页面 |
|---|---|---|---|---|
| 伯克希尔·哈撒韦 Berkshire Hathaway | 保险浮存金 + 实业 + 股票投资 | 承保利润、浮存金投资收益、实业经营 | ★ | [打开](../21_org_wiki/094_README.md) |

### 4.11 旗舰机构深度拆解

> 主页面回答“它是什么、怎么赚钱”；深度版回答“它为什么长成这样、数字怎么来的、关键时刻做对了什么/差点死在哪”。

| 机构 | 深度主题 | 深度版 |
|---|---|---|
| 贝莱德 BlackRock | 从债券风控到全球资管操作系统 | [打开](../21_org_wiki/056_01_deep_dive.md) |
| 高盛 Goldman Sachs | 合伙人文化、交易资本与 2008/1MDB 复盘 | [打开](../21_org_wiki/105_01_deep_dive.md) |
| Citadel | 多策略平台、2008 危机与 2022 大年 | [打开](../21_org_wiki/080_01_deep_dive.md) |
| Jane Street | ETF 套利、OCaml 工程与 2024 印度监管事件 | [打开](../21_org_wiki/116_01_deep_dive.md) |
| 幻方 High-Flyer | 算力、DeepSeek 与量化主业的边界 | [打开](../21_org_wiki/126_01_deep_dive.md) |
| 蚂蚁 Ant Group | 支付入口、信贷利润与监管重塑 | [打开](../21_org_wiki/022_01_deep_dive.md) |
| 伯克希尔 Berkshire | 浮存金、资本配置与阿贝尔接班 | [打开](../21_org_wiki/095_01_deep_dive.md) |
| 黑石 Blackstone | 永续资本、地产周期与私人信贷扩张 | [打开](../21_org_wiki/043_01_deep_dive.md) |

### 4.12 中国机构扩展页

> 这些机构原本只在中国榜单里出现，现在补了独立页：业务地图、收入公式、AI、风险、常见误解。

| 类别 | 机构 | 一句话 | 页面 |
|---|---|---|---|
| 券商 | 华泰证券 | 经纪/财富科技/资管 | [打开](../21_org_wiki/107_README.md) |
| 券商 | 国泰海通 | 国泰君安+海通合并，全牌照 | [打开](../21_org_wiki/106_README.md) |
| 券商 | 中信建投 | 投行/债承强 | [打开](../21_org_wiki/102_README.md) |
| 券商 | 招商证券 | 招商局背景，经纪/资管 | [打开](../21_org_wiki/098_README.md) |
| 券商 | 广发证券 | 经纪/资管/参股基金 | [打开](../21_org_wiki/103_README.md) |
| 券商 | 东方证券 | 东方红资管 | [打开](../21_org_wiki/110_README.md) |
| 公募 | 易方达 | 主动权益起家，全产品线头部 | [打开](../21_org_wiki/060_README.md) |
| 公募 | 华夏基金 | 首批公募，ETF/养老金强 | [打开](../21_org_wiki/059_README.md) |
| 公募 | 南方基金 | 指数/固收/养老 | [打开](../21_org_wiki/066_README.md) |
| 公募 | 广发基金 | 主动权益强 | [打开](../21_org_wiki/062_README.md) |
| 量化 | 世纪前沿 | 高频/指增/中性/CTA | [打开](../21_org_wiki/123_README.md) |
| 量化 | 顽岩资产 | 量化多策略 | [打开](../21_org_wiki/133_README.md) |
| 量化 | 龙旗科技 | 量化选股/中性 | [打开](../21_org_wiki/128_README.md) |
| 另类 | 高瓴 Hillhouse | PE/VC/二级，一二级联动 | [打开](../21_org_wiki/047_README.md) |
| 另类 | 太盟 PAG | 私募信贷/PE/地产 | [打开](../21_org_wiki/049_README.md) |
| 互联网银行 | 微众银行 | 微粒贷/微业贷，AI 风控 | [打开](../21_org_wiki/029_README.md) |

### 4.13 保险资管

> 管理保险资金 + 第三方资金，核心是“久期/信用/资产负债匹配”，赚“管理费 + 投资收益/利差”。

| 机构 | 一句话 | 主要配置 | 页面 |
|---|---|---|---|
| 国寿资产 | 中国人寿旗下，保险资金+第三方 | 固收/另类/权益 | [打开](../21_org_wiki/089_README.md) |
| 平安资管 | 平安集团，多资产+科技 | 固收/另类/权益 | [打开](../21_org_wiki/091_README.md) |
| 泰康资产 | 泰康保险，长期资金+养老 | 固收/另类/医养 | [打开](../21_org_wiki/092_README.md) |
| 太保资产 | 中国太保，稳健配置 | 固收/权益/另类 | [打开](../21_org_wiki/090_README.md) |

---

## 5. 推荐阅读路径

### 路径 A：我想快速看懂“金融机构怎么赚钱”（2 小时）

1. [十种盈利模式](../21_org_wiki/002_01_business_models.md)
2. [全球版图与榜单](../21_org_wiki/001_00_global_landscape.md)
3. 选 3 个代表：贝莱德、高盛、Citadel
4. [风险管理框架](../21_org_wiki/005_04_risk_management.md)

### 路径 B：我是投资者/研究员，想看基金（半天）

1. [策略/模型/算法总谱](../21_org_wiki/004_03_strategy_models_algorithms.md)
2. [对冲基金类别首页](../21_org_wiki/075_README.md)
3. 桥水、Citadel、文艺复兴、AQR、幻方
4. [中国金融机构榜单](../21_org_wiki/010_09_china_finance_rankings.md)
5. [尽调清单](../21_org_wiki/006_05_due_diligence_checklist.md)

### 路径 C：我是工程师，想看 AI 怎么在金融落地（半天）

1. [AI 盈利地图](../21_org_wiki/003_02_ai_profit_map.md)
2. [AI 原生金融](../21_org_wiki/031_README.md)
3. [金融科技](../21_org_wiki/020_README.md) + [数据终端](../21_org_wiki/070_README.md)
4. [策略/模型/算法总谱](../21_org_wiki/004_03_strategy_models_algorithms.md) 的“模型与算法”部分

### 路径 D：我想比较“做市商 vs 对冲基金 vs 资管”（1 小时）

1. [做市商类别首页](../21_org_wiki/112_README.md)
2. [对冲基金类别首页](../21_org_wiki/075_README.md)
3. [资产管理类别首页](../21_org_wiki/053_README.md)
4. [65 家机构横向对比矩阵](../21_org_wiki/011_10_global_org_matrix.md)
5. 看三者的“收入公式/风险承担/监管资本”对比

### 路径 E：我想深挖一家机构（2–3 小时）

1. 先读该机构的 `README.md`（商业模式/收入公式/风险）
2. 再读 `01_deep_dive.md`（历史/收入桥/架构/事件复盘）
3. 对照 [财报阅读指南](../21_org_wiki/012_11_financial_statement_guide.md)
4. 最后看 [风险管理框架](../21_org_wiki/005_04_risk_management.md) 与 [尽调清单](../21_org_wiki/006_05_due_diligence_checklist.md)

---

## 6. 数据口径与免责声明

- **AUM**：资产管理规模，按管理/顾问口径；不同机构是否计入咨询资产、托管资产、未调用承诺，差异很大。
- **13F**：美国 SEC 要求机构披露的美股多头持仓，**不等于 AUM**，也不含空头、衍生品、非美股。
- **市值**：上市公司股权价值，**不等于 AUM**，也不等于公司管理的客户资产。
- **收入/利润**：来自财报或公开报道；未上市机构多为估算。
- **排名**：本 Wiki 引用用户提供的 2026 年榜单与公开资料，仅作量级参照；不同榜单不可直接跨类比较。
- **算例**：所有标注“示意”的数字都是为了解释商业逻辑，不是公司真实财报。
- **AI 评分**：作者主观评分，用于快速筛选，不是精确排名。

> 本文档只用于理解商业模式与投资研究方法，**不构成投资建议**。历史业绩不代表未来收益。

---

## 7. 如何扩展

1. 复制 [`_template.md`](../21_org_wiki/018__template.md) 到 `financial_org/<org_type>/<org_name>/README.md`。
2. 按 [`_writing_guide.md`](../21_org_wiki/019__writing_guide.md) 填 10 节，至少包含 1 个算例。
3. 在对应类别 `README.md` 的对比表里加一行。
4. 在本页“机构总索引”里加一行。
5. 检查链接、口径、免责声明。

---

## 8. 相关文档

- [全球版图与榜单](../21_org_wiki/001_00_global_landscape.md)
- [十种盈利模式](../21_org_wiki/002_01_business_models.md)
- [AI 盈利地图](../21_org_wiki/003_02_ai_profit_map.md)
- [策略/模型/算法总谱](../21_org_wiki/004_03_strategy_models_algorithms.md)
- [风险管理框架](../21_org_wiki/005_04_risk_management.md)
- [机构尽调清单](../21_org_wiki/006_05_due_diligence_checklist.md)
- [中国金融机构地图](../21_org_wiki/007_06_china_finance_map.md)
- [金融术语速查](../21_org_wiki/008_07_glossary.md)
- [AI 金融案例库](../21_org_wiki/009_08_ai_finance_cases.md)
- [中国金融机构榜单](../21_org_wiki/010_09_china_finance_rankings.md)
- [65 家机构横向对比矩阵](../21_org_wiki/011_10_global_org_matrix.md)
- [金融机构财报阅读指南](../21_org_wiki/012_11_financial_statement_guide.md)
- [上市机构数据附录](../21_org_wiki/013_12_data_appendix.md) · [CSV 数据目录](../21_org_wiki/069_README.md) · [2020–2024 趋势](../21_org_wiki/014_13_trends.md)
- [机构组合：按风险桶配置](../21_org_wiki/015_14_asset_allocation.md)
- 静态浏览索引 index.html · 全文搜索 search.html · 数据看板 dashboard.html · 趋势图 trends.html
- 上级知识库：AI 量化对冲基金知识库

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
