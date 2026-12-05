# 投资资料库 · ycz_invest_info

> 经济 · 金融 · 资产 · 策略 · 风险 · 组合
> 一套可离线阅读的静态投资资料库
---

## 这套资料库是什么

- **678 篇文档**：17 个主库部分（102 篇，数据驱动）+ 专题文库 8 个部分（572 篇，行业/人物/历史/未来）+ 4 篇总览。
- **138 张图表**：全部由只读数据库生成，标注来源与截止日。
- **48 张数据表**（均可下载 CSV）：可下载复核。
- **单库数据底座**：`data/ycz_invest.db` 汇总月频序列、A 股/公司面板、招投标、负面事件与维度表。
- **不预测、不建议**：只描述历史与当前位置，并给出可执行的检查清单。

## 目录

点击部分名可直接打开 `docs/` 下的 Markdown 文档（每个部分的第一篇为入口，其余文章在同目录按序号排列）。

| 部分 | 内容 |
|---|---|
| [`00_intro`](docs/00_intro/00_总览与阅读指南.md) | 导览、数据方法论、风险与免责 |
| [`01_foundation`](docs/01_foundation/00_风险与收益.md) | 风险收益、复利、资产类别、市场结构、行为金融 |
| [`02_macro`](docs/02_macro/00_宏观分析框架.md) | 增长、通胀、就业、货币、财政、汇率、周期、中美对照 |
| [`03_financial_system`](docs/03_financial_system/00_金融体系全景.md) | 银行、非银、央行、监管 |
| [`04_rates_bonds`](docs/04_rates_bonds/00_债券基础.md) | 债券基础、收益率曲线、久期、信用、中国债市 |
| [`05_equity`](docs/05_equity/00_股票与市场结构.md) | 市场结构、估值、基本面、行业风格、中国市场、股息、行业龙头、美股龙头 |
| [`06_technical`](docs/06_technical/00_技术分析的定位.md) | K线量价、趋势、形态、指标、统计检验 |
| [`07_quant`](docs/07_quant/00_量化投资全景.md) | 全景、PIT、因子、组合优化、回测偏差、成本、ML、运维 |
| [`08_derivatives`](docs/08_derivatives/00_衍生品全景.md) | 全景、期货基差、期权、波动率、对冲套利 |
| [`09_commodities_alts`](docs/09_commodities_alts/00_商品与另类全景.md) | 商品、黄金、原油、金属农产品、加密、REITs、航运 |
| [`10_global`](docs/10_global/00_全球宏观框架.md) | 全球框架、美元、TIC、地缘、国家资产负债表 |
| [`11_risk`](docs/11_risk/00_风险管理框架.md) | 框架、度量、回撤、压力测试、流动性、治理 |
| [`12_portfolio`](docs/12_portfolio/00_资产配置.md) | 配置、再平衡、费用、生命周期、复盘 |
| [`13_cases`](docs/13_cases/00_案例研究方法.md) | 研究方法、泡沫史、危机复盘、成败案例、事件研究 |
| [`14_data`](docs/14_data/00_数据字典总览.md) | 数据字典、数据源、口径、质量、公司行业数据 |
| [`15_reference`](docs/15_reference/00_公式速查.md) | 公式、指标、清单、术语 |
| [`16_wiki_guide`](docs/16_wiki_guide/00_专题文库总览.md) | 专题文库总览：来源、读法、数据契约差异 |
| [`17_quant_wiki`](docs/17_quant_wiki/000_README.md) | AI 量化基金知识库（101 篇） |
| [`18_fund_life`](docs/18_fund_life/000_README.md) | 量化基金的一生（23 篇） |
| [`19_model_ops`](docs/19_model_ops/000_00_README_索引与总纲.md) | 模型运维：监控、归因、切换、重训（14 篇） |
| [`20_trading_lab`](docs/20_trading_lab/000_README.md) | 4 年 TOP1000 回测画像 + 失败档案（21 篇） |
| [`21_org_wiki`](docs/21_org_wiki/000_README.md) | 全球金融机构图谱（135 篇） |
| [`22_people_wiki`](docs/22_people_wiki/000_README.md) | 投资人物志（68 篇） |
| [`23_history_wiki`](docs/23_history_wiki/000_README.md) | 1602–2026 投资史案例（23 篇） |
| [`24_future_wiki`](docs/24_future_wiki/000_README.md) | AI 与未来：平台、价值创造、名人观点（187 篇） |
| [`25_monthly_dashboard`](docs/25_monthly_dashboard/00_一体化投资仪表盘.md) | 月频一体化仪表盘：宏观、A 股、公司与全球龙头、实体信号、数据口径（7 篇） |

> 专题文库由 `ai_invest_wiki` 原样导入，属研究笔记与叙事资料；数字以原文引用来源为准，
> 不承诺可复现。需要本地数据验证时，回到前 16 个主库部分。

## 项目结构

```
ycz_invest_info/
├── design/     10 份设计文档（定位、架构、大纲、数据契约、图表规范、构建、质量、路线图、专题文库、公司与行业）
├── content/    源 Markdown（主库含 {{chart:}} {{table:}} {{stat:}} 指令；专题文库为导入原文）
├── tools/      构建代码：datasets / charts / tablelib / stats / expand / site / validate / import_wiki
├── docs/       ★ 最终 Markdown 文档（指令已展开）
├── charts/     ★ PNG 图表（按章节分目录）
├── data/       ★ CSV 数据表 + stats.json + wiki/ 原始数据
├── site/       ★ 离线 HTML 站点
└── build-report.md  构建与校验报告
```

### 关键文档

- 阅读入口：[`docs/00_intro/00_总览与阅读指南.md`](docs/00_intro/00_总览与阅读指南.md) · [数据与方法论](docs/00_intro/01_数据与方法论.md) · [风险与免责](docs/00_intro/02_风险与免责.md)
- 专题文库：[`docs/16_wiki_guide/00_专题文库总览.md`](docs/16_wiki_guide/00_专题文库总览.md)
- 月频仪表盘：[`docs/25_monthly_dashboard/00_一体化投资仪表盘.md`](docs/25_monthly_dashboard/00_一体化投资仪表盘.md)
- 查数参考：[数据字典总览](docs/14_data/00_数据字典总览.md) · [术语表](docs/15_reference/03_术语表.md) · [指标速查](docs/15_reference/01_指标速查.md)
- 设计文档：[项目定位](design/00_项目定位与目标.md) · [总体架构](design/01_总体架构.md) · [内容大纲](design/02_内容大纲.md) · [数据契约](design/03_数据契约.md) · [图表规范](design/04_图表规范.md) · [构建系统](design/05_构建系统.md) · [质量与校验](design/06_质量与校验.md) · [路线图](design/07_路线图.md) · [专题文库整合](design/08_专题文库整合.md) · [公司与行业数据](design/09_公司与行业数据.md)
- 构建结果：[`build-report.md`](build-report.md) · 离线站点：[`site/index.html`](site/index.html)

## 数据来源

只读引用 `ai_invest/ai_data_miner` 的本地数据库：

- `eco_miner.db`：28.3 万条全球宏观/市场序列，91 万行日行情
- `a_share_base.db`：A 股 6,110 只证券、37 万条月频因子
- `company_intel.db`：全球 5,690 家公司估值
- `nonconsensus.db`：A 股市场日频情绪面板
- `negative.db`：52 万条公告与 7,926 条事件收益

同时，`data/` 下的 CSV/JSON 与月频数据已合并为单库 **`data/ycz_invest.db`**（含维度表），
第 25 分册「月频投资仪表盘」直接读取该单库；构建方式见 `tools/build_data_sqlite.py`。

## 免责声明

本资料库为研究方法与历史数据整理，**不构成任何投资建议**。
历史表现不代表未来收益。数据可能存在缺失、修订与口径差异，
详见 `design/03_数据契约.md` 与各章节脚注。