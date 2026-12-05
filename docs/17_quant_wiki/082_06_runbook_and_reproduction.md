---
title: 13-06 · 运行手册：从回测到模拟盘，怎么跑、怎么复现
part: 17_quant_wiki
order: 82
desc: 这一章是“施工手册”：环境、数据、命令、产物、复现、实盘检查清单。
origin: ai_quant_fund_know/13_playbook/06_runbook_and_reproduction.md
source: wiki
---
# 13-06 · 运行手册：从回测到模拟盘，怎么跑、怎么复现

> 这一章是“施工手册”：**环境、数据、命令、产物、复现、实盘检查清单。**
> 目标：让你在 30 分钟内跑通第一个策略，在 30 天内搭出一个可复现的模拟组合。
>
> 所有命令默认在 `F:\ProjectsAI\projects\ycz_ai_platform` 下执行；
> 中文路径/编码问题先设 `$env:PYTHONIOENCODING='utf-8'`。

---

## 1. 环境准备

```powershell
cd F:\ProjectsAI\projects\ycz_ai_platform
$env:PYTHONIOENCODING='utf-8'
python --version            # 3.10+
pip install pandas numpy pyarrow lightgbm scikit-learn akshare
```

按需安装：

| 用途 | 依赖 |
|---|---|
| A 股/qlib | `qlib`（仅部分脚本需要；多因子/量化工程直读 bin） |
| 树模型 | `lightgbm`、`xgboost`、`catboost` |
| 期权 | `scipy`、`numpy` |
| 测试 | `pytest` |
| 可视化 | `matplotlib` |

**Windows 注意**：
- 控制台默认 GBK，中文报告可能乱码；用 `PYTHONIOENCODING=utf-8`；
- 路径含空格/中文时用引号；
- 长任务用后台运行，避免终端关闭。

---

## 2. 数据准备与健康检查

### 2.1 数据地图

| 数据 | 路径 | 用途 |
|---|---|---|
| A 股日线 bin | `quant/qlib/data/cn/stock/day` | 多因子/量化工程 |
| A 股 PIT 市场库 | `ai_invest/ai_trading_sim/data/market.db` | 成分/财务/日线 |
| 全球宏观/另类 | `ai_invest/ai_data_miner/` | 宏观/商品/航运/新闻 |
| 全球 ETF/股票缓存 | `ai_invest/ai_trading/ai_models_global/data/cache/` | 全球模型 |
| 债券数据 | `ai_invest/ai_trading/Bond_models/data/cache/` | B1~B5 |
| 期货 | `quant/qlib/data/futures/csv_merged/` | 国债/股指/商品 |
| ETF/期权/转债 | `ai_invest/data/trade_types/` | T+0 赛道 |

### 2.2 五分钟健康检查

```powershell
# 1) 全球数据
cd ai_invest\ai_data_miner
python -m miner.cli status
python -m miner.cli quality

# 2) A 股 PIT 库（SQLite）
cd ..\ai_trading_sim
python -c "import sqlite3; c=sqlite3.connect('data/market.db'); print(c.execute('select count(*),min(date),max(date) from daily_bar').fetchone())"

# 3) qlib bin 是否存在
cd F:\ProjectsAI\projects\ycz_ai_platform
dir quant\qlib\data\cn\stock\day | Select-Object -First 5
```

**检查项**：
- 日期范围覆盖 2022-10 ~ 2026-10；
- 股票数/ETF 数是否正常；
- 是否有大量 NaN/断裂（单日 >30% 需清洗）；
- 成分股是否 PIT（不是今天的 300 只）。

---

## 3. 十分钟冒烟：先跑通一个策略

### 3.1 A 股多因子（最推荐的第一站）

```powershell
cd ai_invest\ai_trading_factors
python run_all.py --windows W4 --models multifactor_ml low_vol
```

预期：
- 产物：`output/<model>/backtest_mf_*_W4.json` + `_daily.csv` + `_trades.csv`；
- 单窗冒烟会自动加 `_partial` 后缀，不覆盖主结果；
- 看到 `LightGBM 多因子融合` 的 W4 收益/回撤。

全量：

```powershell
python run_all.py                 # 10 模型 × 4 窗，约 10~15 分钟
python gen_backtest_docs.py       # 生成 doc/backtest/*.md
```

### 3.2 历史基金策略（最快看到多资产结果）

```powershell
cd ai_invest\ai_history_fund
python run_all.py --list
python run_all.py --only antonacci_gem,browne_permanent,thorp_pairs
python run_all.py --latest          # 输出最新目标权重
python -m pytest tests -q
```

### 3.3 债券 B2/B3

```powershell
cd ai_invest\ai_trading\Bond_models
python -m bond_common.fetch --force       # 首次，10~20 分钟
python 02_curve_rotation/curve_rotation.py --timing --gate-floor 0.3
python 03_tsmom_mom/tsmom_mom.py --vol-target 3 --gate-floor 0.3
```

### 3.4 股指期货贴水

```powershell
cd ai_invest\ai_trading\stock_index_futures
python run_all.py --cffex
python 07_final/final_model.py
python 08_leverage/leverage_analysis.py
```

### 3.5 宏观 M6

```powershell
cd ai_invest\ai_trading\macro_models
python -m mm_common.fetch --force
python run_all.py --models m6 --compare
python detail_4y.py
```

---

## 4. 完整复现：Top 策略逐一跑

### 4.1 HybridDual / BroadUniverse / Hierarchy

```powershell
cd ai_invest\ai_trading
# HybridDual
# 入口/参数见 ai_model/HybridDual/DESIGN.md；先复现 H2b_w60（不含 β）
# BroadUniverse
# 见 ai_model_family/README.md 的 BroadUniverse 章节
# Hierarchy
# 见 ai_model_family/README.md 的 HierarchyE2E 章节
```

**要点**：
- 先确认数据快照日期（前复权数据修订会让结果漂移）；
- 先复现锚点（如 CTL_lgbm_v1），再跑生产配置；
- 不要直接引用 H2_w60 的旧 β 数字（快照已失效）。

### 4.2 全球多资产

```powershell
cd ai_invest\ai_trading\ai_models_global
python run_global.py fetch --workers 6
python run_global.py run --policy elite2 --resume --workers 6
python tools/elite_report.py --policy elite2
python tools/global_rank.py
python tools/deflated.py
python tools/global_portfolio.py
```

产物：
- `output/ELITE_REPORT.md`、`COUNTRY_RANKING.md`、`GLOBAL_PORTFOLIO.md`、`DEFLATED_SHARPE.md`；
- 单模型：`runs/<country>/<asset>/<mode>/<model>/aggregate.json` + `daily.csv`。

### 4.3 CTA 多资产

```powershell
cd ai_invest\ai_trading_cta
python run_backtest.py
python run_backtest.py --no-ml        # 跳过 ML，快速冒烟
python cost_sensitivity.py            # 成本 1.5×/2×
python make_orders.py --sid S21 --capital 1000000
python report.py
```

### 4.4 策略多样性（桥水式）

```powershell
cd ai_invest\ai_trading_diversity
python dv_run.py --skip-ml
python dv_run.py                      # 全部 33 策略（含 ML，约 6~8 分钟）
python dv_portfolio.py                # 组合/成本压力/归因
python dv_report.py
python -m pytest tests/test_dv.py -q
```

### 4.5 中国对冲

```powershell
cd ai_invest\ai_trading_cn_hedge
python cn_run.py
python cn_portfolio.py
python cn_report.py
```

产物：`output/metrics.csv`、`portfolio_metrics.json`、`daily_CN*.csv`。

### 4.6 T+0 赛道

```powershell
cd ai_invest\ai_trading
python -m ai_trade_types.pipeline --quick --offline    # 离线自检
python -m ai_trade_types.cb_t0.run --start 2021-01-01 --universe-size 40
python -m ai_trade_types.xborder_etf.run --market 纳指 标普 恒生科技
python -m ai_trade_types.option_vol.run --underlying 300etf --leverage 2
python -m ai_trade_types.cashpool.run --position 0.7
python -m ai_trade_types.summary --tag y4
python -m ai_trade_types.portfolio --tag y4 --method inv_vol --rebalance monthly --include-shortvol
```

### 4.7 模型准入/组合

```powershell
cd ai_invest\ai_trading\portfolio
python build_model_cards.py
python verify_cards.py
python s6_plateau.py
python dashboard.py
python allocator.py
python combo_backtest.py
python audit_pack.py
```

### 4.8 期权/对冲

```powershell
cd ai_invest\ai_trading_hedge
python run_backtest.py
python run_backtest.py S16 S23 S24 S28 S29
python report_extra.py
```

### 4.9 事件驱动

```powershell
cd ai_invest\ai_major_global_events
python data/fetch_global_etf.py
python events/build_events.py
python research/event_study.py
python run_backtest.py
python make_docs.py
```

### 4.10 SOTA/前沿（研究）

```powershell
cd ai_invest\ai_trading\sota
python drl_portfolio/run_drl.py --windows W4 --iters 3 --seeds 42 --out-name smoke_drl
python agentic_trading/run_agents.py --windows W4 --out-name smoke_agents
python robust_evar/run_robust.py --windows W4 --epochs 4 --seeds 42 --out-name smoke_robust
python alphagen_rl/run_alphagen.py --windows W4 --iters 30 --batch 8 --out-name smoke_alphagen
python tra_routing/run_tra.py --windows W4 --epochs 4 --seeds 42 --out-name smoke_tra
```

> 这些是**研究冒烟**，不是实盘配置；单 seed/小样本结果不要外推。

### 4.11 模拟基金 / Agent（研究/基础设施）

```powershell
cd ai_invest\ai_trading_sim
python -m engine.cli --help

cd ..\ai_trading_agents
# 五套 AI 交易系统设计：design/00_README_总览与导航.md
# 38 篇论文：design/papers/INDEX.md
```

- `ai_trading_sim`：PIT 数据、撮合、FundCycle、多模型/多 Agent 模拟；
- `ai_trading_agents`：系统 A~E 设计 + 十二道闸门，**没有可直接引用的收益数字**；
- `ai_trading/live_trading_app`：实盘计划/下单/对账/GUI；
- 这些是“基金操作系统”，不是策略；先跑通数据/回测，再谈 Agent。

---

## 5. 复现一个结果的标准流程

```text
1. 找到报告（ai_invest/ai_trading/doc/backtest/...）
2. 读“口径”章节：窗口/池/成本/杠杆/持仓数/执行
3. 找到代码入口（报告末尾通常有命令）
4. 确认数据版本/日期
5. 先跑单窗 W4 冒烟
6. 再跑 4 窗全量
7. 对比报告：累计/年化/Sharpe/MDD/交易数
8. 差异 >1%：查数据修订/随机种子/成本/参数
9. 记录复现日志（环境/版本/差异）
```

**原则**：
- 同数据、同配置、同 seed；
- 不要“跑出更好的结果就换口径”；
- 差异写进报告，不隐藏。

---

## 6. 已知坑（数据/回测）

| 坑 | 现象 | 处理 |
|---|---|---|
| 中文编码 | 报告乱码 | `PYTHONIOENCODING=utf-8`，读文件 `encoding='utf-8'` |
| Yahoo 403 | 下载失败 | 用 Sina/东财/Binance/FRED |
| 复权断裂 | 单日 >30% | 清洗/截断，重建 OHLC |
| 宏观期末 vs 发布日 | PIT 偏差 | 用 `available_date` + 保守滞后 |
| 财报修订 | 前视 | 用 `available_at` |
| 成分股 | 幸存者偏差 | `csi300_pit` |
| 当日收盘成交 | 收益虚高 | T-1 信号/T 开盘 |
| 全样本标准化 | 泄漏 | 只用训练窗 |
| 漏印花税 | 高换手虚高 | 卖出 5bp（2023-08 后） |
| 涨跌停/停牌 | 无法成交 | 引擎约束 |
| 期货主连 | 低估 carry | 用 `06_roll_true` 真实展期 |
| 期权合成 | 不是真实成交 | 标注“模型价” |
| LLM mock | 不是真实 LLM | 标注 mock |
| 网格最优 | 多重比较 | 看参数高原/DSR/PBO |

---

## 7. 从回测到模拟盘：上线检查清单

### 7.1 模拟盘（Paper Trading）

- [ ] 用**实时/延迟数据**生成信号，不再用历史；
- [ ] 每日记录：信号、目标权重、实际成交、滑点、费用；
- [ ] 与回测同口径对账：T+1、涨跌停、整手、费用；
- [ ] 至少跑 20~60 个交易日；
- [ ] 偏离回测 >20% 要查原因（数据/执行/成本/参数）；
- [ ] 不接真钱，直到治理评级 ≥B 且人工签字。

### 7.2 实盘前

- [ ] 券商/期货/期权账户与适当性；
- [ ] 程序化交易报告（2025-07-07 起，沪深北交易所）；
- [ ] 单账户每秒申报+撤单 ≥300 笔或单日 ≥20000 笔 → 高频认定，需额外报告；
- [ ] 风控代码：限额、熔断、白名单、双人复核；
- [ ] 对账：成交/持仓/资金/费用；
- [ ] 灾难恢复：断网/断电/券商故障；
- [ ] 审计留痕：信号→订单→成交→归因。

### 7.3 每周/每月监控

| 频率 | 指标 |
|---|---|
| 每日 | 持仓/成交/滑点/费用/异常订单 |
| 每周 | 回撤/波动/相关/换手/IC |
| 每月 | 归因/容量/模型准入/退役 |
| 每季 | 压力测试/参数高原/审计 |

---

## 8. 30 天最小可行计划

| 周 | 目标 | 产出 |
|---|---|---|
| **第 1 周** | 环境 + 数据 + 跑通一个策略 | `ai_trading_factors` 单窗结果；数据健康报告 |
| **第 2 周** | 复现 3 个不同资产策略 | 多因子 + B2/B3 + SIF final 的报告对比 |
| **第 3 周** | 组合 + 风控 | 一个 3~5 腿组合、相关矩阵、回撤/压力测试 |
| **第 4 周** | 模拟盘 + 投委会 | 20 日模拟盘记录、模型卡、答辩材料 |

**每周产出必须包含**：
- 数字（收益/Sharpe/MDD/费用）；
- 口径（窗口/池/成本/杠杆）；
- 风险（最坏日/失效条件）；
- 反思（哪里可能自欺）。

---

## 9. 合规边界（务必看）

| 事项 | 要求 |
|---|---|
| 程序化交易 | 2025-07-07 起向券商报告；高频需额外报告服务器/测试/应急 |
| 期权 | 适当性（50 万 + 考试 + 模拟）；限仓 |
| 期货 | 适当性、保证金、追保 |
| 跨境 ETF | 额度/限购/汇率/税务 |
| 加密 | 监管/交易所/反洗钱 |
| 投顾/资管 | 牌照/适当性/信息披露 |
| AI 下单 | **不允许** LLM 直接下单/改限额；必须人工签字 + 硬风控 |

---

## 10. 一页纸命令速查

```powershell
# A 股多因子
cd ai_invest\ai_trading_factors
python run_all.py

# 历史基金
cd ..\ai_history_fund
python run_all.py --only antonacci_gem,browne_permanent,thorp_pairs

# 债券
cd ..\ai_trading\Bond_models
python 02_curve_rotation/curve_rotation.py --timing --gate-floor 0.3

# 股指期货
cd ..\stock_index_futures
python 07_final/final_model.py

# 宏观
cd ..\macro_models
python run_all.py --models m6

# 全球
cd ..\ai_models_global
python run_global.py run --policy elite2 --resume --workers 6

# CTA
cd ..\..\ai_trading_cta
python run_backtest.py

# 多样性
cd ..\ai_trading_diversity
python dv_run.py --skip-ml

# 中国对冲
cd ..\ai_trading_cn_hedge
python cn_run.py

# 组合治理
cd ..\ai_trading\portfolio
python build_model_cards.py
python dashboard.py
python allocator.py
python combo_backtest.py
```

> 下一步：数字口径怎么对 → [07_number_audit.md](../17_quant_wiki/083_07_number_audit.md)。

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
