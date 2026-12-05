---
title: 08-00 · 项目全景：每个目录在基金里的位置
part: 17_quant_wiki
order: 43
desc: 这一章是“地图”：你现在有什么零件、它们在哪、怎么串起来。
origin: ai_quant_fund_know/08_project/00_project_landscape.md
source: wiki
---
# 08-00 · 项目全景：每个目录在基金里的位置

> 这一章是“地图”：**你现在有什么零件、它们在哪、怎么串起来。**
> 读完你应该知道：要做数据/因子/模型/组合/Agent/模拟，该去哪个目录。

---

## 1. 一张总图

```text
数据层
├─ ai_data_miner/          全球宏观/贸易/航运/天气/新闻/论文
├─ ai_invest/data/         行情缓存（美股/ETF/加密等）
├─ ai_trading_sim/data/    A 股 PIT 行情/成分/财务/市场库
└─ quant/qlib/             qlib bin（A 股日线/因子）

研究/策略层
├─ ai_trading_factors/     多因子 10 策略
├─ ai_trading_quant/       33 策略工程
├─ ai_history_fund/        28 历史基金思想策略
├─ ai_trading/ai_models_global/  16 国 × 9 资产 × 29 模型
├─ ai_trading/{Bond_models,FX_models,macro_models,ETF_trading,stock_index_futures}/
├─ ai_trading/statistical_model/  配对/OU/HMM/Kalman/TSMOM/GARCH
├─ ai_trading/frontier/    共形Kelly/路径签名/PCA/跳/ NCO
├─ ai_trading/sota/        Agentic/AlphaGen/DRL/robust EVaR/TRA
└─ ai_trading/ai_model_trading_method/  20 种组合/交易手法

模型/评估层
├─ ai_trading/my_trading/  生产预测线（LGBM/AFT/HybridDual）
├─ ai_trading/ai_model*    模型训练/评估/家族/发现/元学习
├─ ai_trading/portfolio/   准入/分配/治理
└─ ai_trading/models_improve/ + ai_trading_models_improve/  改进实验

执行/模拟层
├─ ai_trading/live_trading_app/  实盘计划/下单/对账/GUI
├─ ai_trading/paper_trading/     纸面交易
├─ ai_trading_sim/               模拟基金/PIT/撮合/Agent
└─ ai_trading/my_trading/fleet_system/  算力舰队/任务调度/MCP

Agent/治理层
├─ ai_trading_agents/design/    五套 AI 交易系统设计
├─ ai_invest/doc/design/quant_system/  全 AI 私募系统设计
├─ ai_invest/doc/design/fleet_system/  算力舰队设计
└─ ai_trading_sim/design/ai_quant_org/ AI 量化组织/员工/赛季

文档/论文
├─ ai_trading/doc/backtest/     最新回测报告（真实数字）
├─ ai_trading/doc/models_eval/  模型评估/排名
├─ ai_trading/doc/model_risk/   风险
├─ ai_trading/doc/models_profitability/ 盈利
├─ ai_invest/doc/research/      100+ 论文精读
└─ ai_trading_agents/design/papers/  38 篇 PDF+txt
```

---

## 2. 数据流

```text
外部源（世界银行/IMF/FRED/akshare/通达信/Binance/...）
  → ai_data_miner（raw/standard/export/qlib）
  → ai_trading_sim/data/market.db（A 股 PIT）
  → quant/qlib（bin）
  → 因子/模型（ai_factors/ai_model/my_trading）
  → 信号/组合（portfolio/ai_model_trading_method）
  → 回测（各 run_*.py）
  → 报告（doc/backtest）
  → 治理（portfolio/cards）
  → 实盘/模拟（live_trading_app/ai_trading_sim）
```

---

## 3. 目录速查

| 你想做什么 | 去这里 | 关键文件 |
|---|---|---|
| 全球宏观数据 | `ai_data_miner/` | `miner/cli.py`、`README.md` |
| A 股 PIT 数据 | `ai_trading_sim/data/market.db` | `design/03`、`design/18` |
| qlib bin | `quant/qlib/` | `README`、`doc/qlib_data_pipeline.md` |
| 多因子 10 策略 | `ai_trading_factors/` | `run_all.py`、`README.md` |
| 33 策略 | `ai_trading_quant/` | `run_quant_strategies.py` |
| 历史基金 28 策略 | `ai_history_fund/` | `run_all.py` |
| 全球 16 国×9 资产 | `ai_trading/ai_models_global/` | `run_global.py` |
| 债券 | `ai_trading/Bond_models/` | `README`、`run_all.py` |
| 外汇 | `ai_trading/FX_models/` | `README` |
| 宏观 | `ai_trading/macro_models/` | `README` |
| 股指期货 | `ai_trading/stock_index_futures/` | `README`、`out/final_summary.md` |
| 统计模型 | `ai_trading/statistical_model/` | `MODEL_RANKING.md` |
| 前沿 | `ai_trading/frontier/` | `README.md` |
| SOTA | `ai_trading/sota/` | `README.md` |
| 20 种组合 | `ai_trading/ai_model_trading_method/` | `common/runner.py` |
| 模型准入 | `ai_trading/portfolio/` | `README.md`、`admission.py` |
| 模型评估 | `ai_trading/doc/models_eval/` | `08_模型排名总榜.md` |
| 风险 | `ai_trading/doc/model_risk/` | `01_风险度量方法大全` |
| 盈利 | `ai_trading/doc/models_profitability/` | `01_盈利能力度量方法大全` |
| 实盘 | `ai_trading/live_trading_app/` | `README`/GUI 指南 |
| 模拟基金 | `ai_trading_sim/` | `design/09`、`README` |
| AI Agent 设计 | `ai_trading_agents/design/` | `00_README`、`06_十二道闸门` |
| 全 AI 私募 | `ai_invest/doc/design/quant_system/` | `00_总览` |
| AI 组织 | `ai_trading_sim/design/ai_quant_org/` | `00_总览` |
| 算力舰队 | `ai_trading/my_trading/fleet_system/` | `README.md` |
| 回测报告 | `ai_trading/doc/backtest/` | 最新日期文件 |
| 论文 | `ai_invest/doc/research/` | 各主题目录 |
| 论文包 | `ai_trading_agents/design/papers/` | `INDEX.md` |

---

## 4. 关键设计文档

| 文档 | 内容 |
|---|---|
| `ai_trading_agents/design/00_README_总览与导航.md` | 五套系统 A–E、三条闭环、十条原则 |
| `ai_trading_agents/design/06_闭环_研究到实盘的十二道闸门.md` | G0–G11 |
| `ai_trading_agents/design/07_架构_七层系统与接口契约.md` | L0–L7、契约 |
| `ai_invest/doc/design/quant_system/00_总览_全AI量化私募系统设计.md` | 全 AI 私募蓝图 |
| `ai_trading_sim/design/ai_quant_org/00_总览与设计原则.md` | AI 组织/员工/赛季 |
| `ai_trading_sim/design/09_量化基金闭环与Agentic智能.md` | FundCycle/Agent |
| `ai_trading/portfolio/README.md` | 准入/分配/治理 |
| `ai_trading/doc/models_eval/08_模型排名总榜.md` | 104 模型排名 |
| `ai_trading/doc/model_risk/README.md` | 风险 |
| `ai_trading/doc/models_profitability/README.md` | 盈利 |

---

## 5. 真实数字锚点

- A 股多因子 LightGBM：+13.3%/年、Sharpe 0.87、MDD 14.0%；
- LGBM TP8/SL8 Top5 满仓：+36.9%/年、Sharpe 1.18、MDD 30.6%；
- sm_tsmom_l60：+26.4%/年、Sharpe 1.42、MDD 18.4%；
- 债券×股 50/50：+9.5%/年、Sharpe 2.04、MDD 2.7%；
- 宏观 M6：+9.0%/年、Sharpe 1.14、MDD 5.2%；
- 全球黄金实际利率：+14.2%/年、Sharpe 1.66、MDD 7.5%；
- 治理：A=0、B=6、C=11；
- 四轮 424 试验，DSR 0.34–0.72，全部 <0.95。

---

## 6. 下一步

- 想看数据/模型/策略清单：去 [08_project/01_data_model_strategy_assets.md](../17_quant_wiki/044_01_data_model_strategy_assets.md)
- 想看回测索引：去 [08_project/02_backtest_index.md](../17_quant_wiki/045_02_backtest_index.md)
- 想看运行/坑：去 [08_project/03_runbook_and_pitfalls.md](../17_quant_wiki/046_03_runbook_and_pitfalls.md)
- 想看“哪些策略/模型真的赚钱、怎么用”：去 [13_playbook/00_index_and_top_picks.md](../17_quant_wiki/076_00_index_and_top_picks.md)
- 想回到总目录：去 [README.md](../17_quant_wiki/000_README.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
