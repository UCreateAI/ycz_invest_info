---
title: 08-01 · 数据、模型、策略资产清单
part: 17_quant_wiki
order: 44
desc: 这一章是“家底”：项目里到底有哪些数据、模型、策略，能怎么用。
origin: ai_quant_fund_know/08_project/01_data_model_strategy_assets.md
source: wiki
---
# 08-01 · 数据、模型、策略资产清单

> 这一章是“家底”：**项目里到底有哪些数据、模型、策略，能怎么用。**
> 读完后，你应该能快速判断“这个想法有没有现成零件”。

---

## 1. 数据资产

### 1.1 全球宏观/另类（`ai_data_miner`）

| 类别 | 数据集 | 频率 |
|---|---|---|
| 宏观 | World Bank WDI、IMF WEO、OECD MEI、BIS CPI、FRED、ECB、Eurostat | 日~年 |
| 中国 | akshare 中国宏观（GDP/CPI/PPI/PMI/M2/社融/进出口/FDI/用电/货运/房价） | 月/季 |
| 利率 | 美国国债、中国/美国收益率曲线 | 日 |
| 贸易 | Comtrade、IMF DOTS、HS2 | 年 |
| 航运 | 波罗的海 BDI/BCI/BPI/BCTI、中国出口集装箱运价、PortWatch | 日 |
| 商品 | 国内期货库存/仓单、COMEX 金银库存、EIA 能源 | 日/周 |
| 市场 | A 股/港股/全球指数、中国商品期货、美股 ETF、加密 | 日 |
| 另类 | 天气（ERA5）、空气质量、GDELT、SEC 基本面、CFTC 持仓、arXiv | 日/季/周 |
| 目录 | 100+ 全球数据源目录 | — |

**入口**：`python -m ai_invest.ai_data_miner.miner.cli list/status/summary/quality/export`

### 1.2 A 股 PIT（`ai_trading_sim/data/market.db`）

| 表 | 内容 |
|---|---|
| `daily_bar` | 日线 OHLCV |
| `csi300_pit` | 逐日成分（含调出/退市） |
| `industry` | 行业分类 |
| `fundamentals` | 财务（PIT） |
| `calendar` | 交易日历 |
| `stock_codes` | 代码/名称 |

**入口**：`ai_trading_sim/design/03_PIT时间与数据可见性.md`、`18_数据源与SQLite市场库.md`

### 1.3 qlib bin（`quant/qlib/data/cn/stock/day`）

- A 股日线 `.day.bin`（前复权）；
- 可直接 `qlib.init(provider_uri=...)`；
- `ai_trading_quant`/`ai_trading_factors` 直读（快 10 倍）。

### 1.4 其他

- `ai_invest/data/usa`：美股指数/ETF 缓存；
- `ai_history_fund`：38 只全球 ETF、A 股 ETF、加密、CSI300 PIT 面板；
- `ai_models_global`：16 国 × 9 类资产面板；
- `ai_trading_agents/design/papers`：38 篇 arXiv PDF+txt。

---

## 2. 模型资产

### 2.1 生产/主力模型

| 模型 | 目录 | 用途 | 实测 |
|---|---|---|---|
| LightGBM alpha158 | `my_trading/predict/` | A 股选股 | +13.3%/年（多因子融合） |
| AFT Transformer | `my_trading/models/` | A 股选股 | +8.1%/年 |
| HybridDual（AFT+LGBM） | `my_trading/models/HybridDual/` | 双引擎 | 生产 W4b |
| RegimeSizer（GRU 仓位） | `my_trading/` | 仓位 β | 覆盖层 +59.4pp/窗 |
| HierarchyE2E resmlp | `ai_trading/ai_model_family/` | 指数→行业→个股 | +15.6%/年、Sharpe 0.97 |
| BroadUniverse MLP/MV | `ai_model_family/` | CSI300 全池 | +13.8%/年、Sharpe 1.03 |
| panel LGBM/MLP/Ridge | `ai_model_family/` | 全球面板 | 见报告 |
| MASTER/StockMixer | `ai_model_family/` | 面板/排序 | 多为负结果 |
| Kronos/Mamba | `ai_model_family/` | 待跑 | — |
| GNN v1/v2/ListNet | `ai_model_family/` | 图 | v1 +10.1%，v2 负 |
| HybridSeq VLSTM | `ai_model_family/` | 序列 | −10.3% |
| DRL（PPO） | `sota/drl_portfolio/` | 组合/执行 | +14.0%/年 |
| AlphaGen | `sota/alphagen_rl/` | 因子挖掘 | +8.5%/年 |
| Robust EVaR | `sota/robust_evar/` | 鲁棒组合 | +10.1%/年 |
| Agentic Trading | `sota/agentic_trading/` | 多 Agent | mock +15.6%/年 |
| TRA Routing | `sota/tra_routing/` | 路由 | +? |

### 2.2 统计模型

| 模型 | 目录 | 实测 |
|---|---|---|
| 配对 OU | `statistical_model/01` | +10.4%/年（单次） |
| OU mispricing | `statistical_model/02` | −9.9% |
| HMM regime | `statistical_model/03` | −8.7% |
| Kalman trend | `statistical_model/04` | +8.2%、MDD 58% |
| TSMOM | `statistical_model/05` | +26.4%、Sharpe 1.42 |
| GARCH vol | `statistical_model/06` | −16.7% |

### 2.3 模型改进实验

| 实验 | 内容 | 关键结论 |
|---|---|---|
| M1 融合 | lgb/lgb_rank/lgb_q10/panelgp/gru | 融合有增量但换手 |
| M2 标签 | zscore/winsor/trimmed/rank/blend/barrier | 标签影响大 |
| M3 损失 | mse/hinge/listnet/topk/sharpe/band | gru_hinge 风险改善 |
| M4 稳定 | EMA/λ混合/滞回 | ema 最稳低成本 |
| M5 门控 | DEUP+conformal | 弃权会冻结持仓 |
| M6 PanelGP | IPCA/核岭 | 全线负 |
| M7 图 | bootstrap/小波 | 一次性相关图负 |
| M8 晋升 | DSR/PBO/anytime | 15 账本全部 <0.95 |

---

## 3. 策略资产

### 3.1 A 股多因子

| 目录 | 策略数 | 关键结果 |
|---|---:|---|
| `ai_trading_factors` | 10 | LightGBM +64.6%、低波 +47.2% |
| `ai_trading_quant` | 33 | 53 因子、4 窗 |
| `ai_history_fund` | 28 | Thorp +76.1%、GEM +99.8%、SEPA −29.4% |

### 3.2 全球/多资产

| 目录 | 内容 | 关键结果 |
|---|---|---|
| `ai_models_global` | 16 国×9 资产×29 模型、1449 次 | 组合 Sharpe ~2.0 |
| `ai_trading/macro_models` | 6 族：跨市场/regime/商品/利率/基差/元 | M6 +9.0%、Sharpe 1.14 |
| `ai_trading/Bond_models` | 8 族：LGBM/曲线/TSMOM/期货/杠杆/骑乘/跨资产/零售 | B2 定尺 Sharpe 1.66 |
| `ai_trading/FX_models` | 动量/carry/价值 | xsmomcarry +5.9% |
| `ai_trading/ETF_trading` | ETF 轮动/套利 | 见 README |
| `ai_trading/stock_index_futures` | 基差/carry/预测/杠杆/展期 | E2 Sharpe 1.02 |
| `ai_history_fund` | 趋势/配置/选股/套利/波动/arXiv | 28 策略 |

### 3.3 组合/交易手法

| 目录 | 内容 | 关键结果 |
|---|---|---|
| `ai_trading/ai_model_trading_method` | 20 手法 × base/MA | MinVar Top30 +45%、18 号 +51.1% |
| `ai_trading/portfolio` | 准入/分配/组合回测 | 4 B 模型 Sharpe 1.20 |
| `ai_trading/frontier` | 共形 Kelly/路径签名/PCA/跳/NCO | NCO +7.0%、Kelly 回撤 43.6% |
| `ai_trading/models_improve` | RMT/半协方差/不确定性/softmin | 见报告 |
| `ai_trading_models_improve` | 8 个模型本体改进 | 424 试验 |

### 3.4 交易类型

| 目录 | 内容 |
|---|---|
| `ai_trading/ai_trade_types/cashpool` | 现金池 |
| `.../cb_t0` | 可转债 T+0 |
| `.../option_vol` | 期权波动率 |
| `.../xborder_etf` | 跨境 ETF |
| `.../portfolio` | 组合 |

### 3.5 Agent/模拟

| 目录 | 内容 |
|---|---|
| `ai_trading_agents` | 五套系统 A–E + 38 论文 |
| `ai_trading_sim` | 模拟基金/PIT/撮合/Agent/FundCycle |
| `ai_trading/live_trading_app` | 实盘计划/下单/对账/GUI |
| `ai_trading/my_trading/fleet_system` | 算力舰队/MCP/任务调度 |

---

## 4. 怎么选零件（决策表）

| 目标 | 首选 | 备选 |
|---|---|---|
| A 股选股 | `ai_trading_factors` LightGBM | `my_trading` LGBM/AFT |
| A 股高收益 | LGBM TP8/SL8 Top5 | LGBM TP10/SL5 |
| A 股防御 | 低波/价值质量 | 红利/债券 |
| 全球配置 | `ai_models_global` 组合 | `macro_models` M6 |
| 商品 CTA | `ai_history_fund` 海龟/TSMOM | `statistical_model/05` |
| 债券 | `Bond_models` B2/B3 | 债券 ETF |
| 股指期货 | `stock_index_futures` E2 | `speculation/stock_index_futures` |
| 组合优化 | `ai_model_trading_method` MinVar/HRP | `portfolio` 分配器 |
| 模型评估 | `portfolio` + `doc/models_eval` | `models_improve` |
| Agent 系统 | `ai_trading_agents` 设计 | `ai_trading_sim` 实现 |
| 算力调度 | `fleet_system` | 手动 |

---

## 5. 下一步

- 想看回测索引：去 [08_project/02_backtest_index.md](../17_quant_wiki/045_02_backtest_index.md)
- 想看运行/坑：去 [08_project/03_runbook_and_pitfalls.md](../17_quant_wiki/046_03_runbook_and_pitfalls.md)
- 想看项目全景：去 [08_project/00_project_landscape.md](../17_quant_wiki/043_00_project_landscape.md)
- 想看“哪些策略/模型真的赚钱、怎么用”：去 [13_playbook/00_index_and_top_picks.md](../17_quant_wiki/076_00_index_and_top_picks.md)
- 想回到总目录：去 [README.md](../17_quant_wiki/000_README.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
