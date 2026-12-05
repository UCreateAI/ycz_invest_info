---
title: AI 交易策略 4 年回测分析（TOP1000）
part: 20_trading_lab
order: 0
desc: 本目录分析 aiinvest/aitrading/doc/backtest 下已落盘的 4 年回测产物：
origin: ai_trading_strategy/README.md
source: wiki
---
# AI 交易策略 4 年回测分析（TOP1000）

> 本目录分析 `ai_invest/ai_trading/doc/backtest` 下已落盘的 4 年回测产物：
> 从 5,306 条原始结果中，经基准剔除、4 年口径筛选、去重、硬门槛剔除后，得到 **2,622 条候选、279 个策略族**；
> 再按年化排序取 **候选级 TOP1000**，做逐年盈利、风险、交易数、交易额与盈亏归因。
>
> 生成日期：2026-12-01　｜　口径：只读已落盘产物，不重跑回测　｜　本金统一 100 万

---

## 1. 这个目录回答什么问题

1. **榜单**：4 年回测里，哪些策略/模型年化最高？分族去重的 TOP100 和候选级 TOP1000 分别长什么样？
2. **逐年**：4 年里每年赚多少、亏多少？2022–2026 的收益是均匀的，还是靠某一年？
3. **风险**：Sharpe、最大回撤、波动、最差年份；高年化是否伴随高回撤？
4. **交易**：交易笔数、平均持仓、年换手、估算年交易额、4 年费用/本金。
5. **归因**：钱从哪来——市场 beta、行业/主题、风格、选股 alpha、交易成本、杠杆各占多少？
6. **注意事项**：哪些模型族/策略族不能直接信？为什么盈利、为什么亏损？怎么复核？

---

## 2. 阅读顺序

| # | 文档 | 一句话 |
|---|---|---|
| 0 | [00_总览与结论.md](../20_trading_lab/001_00_总览与结论.md) | 先看这页：10 条结论 + 必读表 |
| 1 | [01_榜单与口径_TOP1000.md](../20_trading_lab/002_01_榜单与口径_TOP1000.md) | 榜单怎么来的、TOP1000 分布、怎么读 |
| 2 | [02_四年逐年指标与覆盖度.md](../20_trading_lab/003_02_四年逐年指标与覆盖度.md) | 逐年收益/风险/交易数/交易额，以及数据缺口 |
| 3 | [03_策略族画像与盈亏归因.md](../20_trading_lab/004_03_策略族画像与盈亏归因.md) | 按族拆：赚在哪、亏在哪、要注意什么 |
| 4 | [04_评估方法与准入门槛.md](../20_trading_lab/005_04_评估方法与准入门槛.md) | 五层评估、A/B/C、硬门槛、DSR/PBO |
| 5 | [05_收益分解与资金属性.md](../20_trading_lab/006_05_收益分解与资金属性.md) | beta / 溢价 / alpha / 微观结构 / 组合 / 杠杆 |

配套知识（本仓库既有 wiki）：

- 收益分解框架：[`../ai_quant_fund_lifetime/11_盈利模式_钱到底从哪来.md`](../18_fund_life/012_11_盈利模式_钱到底从哪来.md)
- 六层归因与 P&L 桥：[`../ai_model_ops/03_归因方法_把亏损拆开.md`](../19_model_ops/003_03_归因方法_把亏损拆开.md)
- 五层评估与指标口径：[`../ai_quant_fund_know/05_evaluation/00_framework_and_metrics.md`](../17_quant_wiki/024_00_framework_and_metrics.md)
- 回测偏差与 PIT：[`../ai_quant_fund_know/05_evaluation/01_backtest_bias_pit.md`](../17_quant_wiki/025_01_backtest_bias_pit.md)
- DSR/PBO/多重检验：[`../ai_quant_fund_know/05_evaluation/02_dsr_pbo_multiple_testing.md`](../17_quant_wiki/026_02_dsr_pbo_multiple_testing.md)
- 稳健性/准入/归因：[`../ai_quant_fund_know/05_evaluation/03_robustness_admission_attribution.md`](../17_quant_wiki/027_03_robustness_admission_attribution.md)

---

## 3. 数据文件

所有表都在 `data/` 下，可机读、可复现。

| 文件 | 内容 | 用法 |
|---|---|---|
| [`data/top1000_4y.csv`](../../data/wiki/top1000_4y.csv) | 候选级 TOP1000 全字段（含 family / mode / ann / sharpe / mdd / n / turn / feepct / y2022…y2026） | 自己筛、自己画图 |
| [`data/top1000_4y_stats.json`](../../data/wiki/top1000_4y_stats.json) | 分档 / 分族 / 分年的统计摘要 | 快速取数 |
| [`data/top100_family_diverse.md`](../20_trading_lab/010_top100_family_diverse.md) | 分族去重 TOP100（每族 1 条冠军） | 看“每族最强” |
| [`data/family_profile.md`](../20_trading_lab/008_family_profile.md) | 族画像：冠军明细 + 族内分化 + 冠军逐年 | 判断冠军是否孤例 |
| [`data/yearly_returns.md`](../20_trading_lab/012_yearly_returns.md) | 有 yearly 字段的条目（按 4 年年化排序） | 看逐年 |
| [`data/window_breakdown.md`](../20_trading_lab/011_window_breakdown.md) | 模型库逐窗 W1–W4（47 个实验/生产臂） | 看“哪一年赚的” |
| [`data/extra_tables.md`](../20_trading_lab/007_extra_tables.md) | 交易额/费用换算、分族逐年、分类型逐年、头部族风险画像 | 看交易与尾部 |
| [`data/source_buckets.md`](../20_trading_lab/009_source_buckets.md) | 按“钱从哪来”分桶（TOP1000 / 全池 / 亏损池） | 看收益来源 |

> 机读表的列含义见 [§6 数据字典](#6-数据字典)。

---

## 4. 三个必须先知道的限制

### 4.1 这是“回测收益榜”，不是“可交易榜”

榜单按 **4 年年化** 排序，天然偏向：

- 高杠杆（信息优势 V4–V7 的 `L2` / `L1.5`）；
- 高集中度主题（算力美元、链上美元、内存/存储）；
- 高换手/短持仓（突变事件、结构型、路径表示、拥挤度规避）；
- 参数扫描里的“最好那一组”（metrics_all 195 条、突变事件V3 77 条、RTL 49 条）。

所以：**年化高 ≠ 可信**。本目录用 A/B/C 分级、硬门槛、族内分化、逐年/逐窗四个维度来打折。

### 4.2 逐年字段只覆盖模型库

全池 2,622 条里只有 **196 条** 有 `yearly` 字段，且全部来自模型库（backfill）；TOP1000 里只有 **120 条**。
**非模型族的 2,400+ 条没有逐年收益**，只有 4 年聚合指标。

因此：

- 逐年结论只能代表“模型库”，不能直接外推到全部策略族；
- 策略族的“哪一年赚的”只能靠源文件的逐窗表（本目录只覆盖 47 个模型库臂）或原始报告；
- 文中所有“逐年”表都会标注样本量，不混用。

### 4.3 4 年不是同一个 4 年

各研究线的样本区间并不完全对齐：

- TOP1000 中只有 430 条填了 `start`、395 条填了 `end`，其中 416 条从 2022 年开始、393 条到 2026 年结束；
- 260 条的 `years` 是“收益反推”，85 条是 `n_months/12`；
- 多数模型库窗口是 2022-10-17 ~ 2026-10-16 的四个连续 1 年测试段。

所以跨族比较年化时，要接受 **±几个月** 的窗口差异；对“2022 年”“2026 年”的逐年比较尤其要谨慎。

---

## 5. 复现

脚本在 `ai_invest/ai_trading/doc/backtest/tools/`，均在 `ai_invest/ai_trading` 目录下运行：

```bash
# 1) 候选级 TOP1000（CSV + 统计 JSON）
python doc/backtest/tools/wiki_top1000_export.py --top 1000 \
  --out-stat ../../ai_invest_wiki/ai_trading_strategy/data/top1000_4y_stats.json \
  --out-csv  ../../ai_invest_wiki/ai_trading_strategy/data/top1000_4y.csv

# 2) 分族去重 TOP100 + 逐年表
python doc/backtest/tools/wiki_build_tables.py

# 3) 逐窗 W1–W4
python doc/backtest/tools/wiki_window_breakdown.py \
  ../../ai_invest_wiki/ai_trading_strategy/data/window_breakdown.md

# 4) 族画像 / 交易额 / 逐年分族
python doc/backtest/tools/wiki_family_profile.py \
  ../../ai_invest_wiki/ai_trading_strategy/data/family_profile.md 5
python doc/backtest/tools/wiki_extra_tables.py \
  ../../ai_invest_wiki/ai_trading_strategy/data/extra_tables.md
python doc/backtest/tools/wiki_source_buckets.py \
  ../../ai_invest_wiki/ai_trading_strategy/data/source_buckets.md

# 5) 归因统计（stdout；Windows 建议先设 PYTHONIOENCODING=utf-8）
python doc/backtest/tools/wiki_attribution_stats.py
```

口径来源：`gen_top100_family_diverse.py`（族分类、硬门槛、A/B/C）、`gen_top40_annualized.py`（合格/去重/单位归一）。

> **快照口径（重要）**：所有 `wiki_*.py` 都通过 `doc/backtest/tools/wiki_snapshot.py` 的 `build()` 取数。它在 `load_csvs()` 之后、去重之前剔除 `data/lgbm11_20261201/`（该目录在 2026-12-01 12:04 之后才落盘），因此能精确复现正文使用的
> `raw 5,306 → 剔基准 267 → 合格 3,574 → 去重 2,680 → 硬剔除 58 → kept 2,622 / 279 族`。
> 如果之后又有新产物落盘、而你想保持本目录数字不变，请把新目录名追加到 `wiki_snapshot.SNAPSHOT_EXCLUDE`；若想改用最新池，则需同步重跑全部表并更新正文（否则表会与正文口径不一致）。

原始榜单与普查：

- `2026-11-26_年化盈利TOP100_分族去重_4年回测.md`
- `2026-11-26_族分类与候选普查_4年回测.md`
- `00_总表_4年_全部策略.md`
- `00_总表_4年_生产口径.md`

> 注意：原始 TOP100 文档头部写的是 3,583 条（2026-11-26 快照）；本目录用 2026-12-01 重建口径，池子已增至 5,306 条。两套数字不要混用；以本目录的 5,306 → 2,622 → 279 为准。

---

## 6. 数据字典

### 6.1 `top1000_4y.csv` 关键列

| 列 | 含义 |
|---|---|
| `rank` | 候选级年化排名（1 = 最高） |
| `family` | 族名（研究线 × 子族；见 01 §2） |
| `mode` | 族类型：研究线族 / 研究线×子族 / 模型库族 / 主题族 |
| `line` | 研究线 |
| `name` | 策略/模型名（源文件口径） |
| `ann` | 4 年年化收益（小数，0.12 = 12%） |
| `total` | 4 年累计收益（小数） |
| `annual_profit` | 年化净利（元，按 100 万本金折算） |
| `sharpe` / `sortino` / `calmar` | 风险调整指标 |
| `mdd` | 最大回撤（负数） |
| `vol` | 年化波动 |
| `grade` | 可信度 A/B/C（见 04 §2） |
| `n` | 交易笔数 |
| `wins` / `losses` | 盈利 / 亏损笔数 |
| `winrate` / `pf` | 胜率 / 盈亏比 |
| `hold` | 平均持仓（交易日） |
| `turn` | 年换手倍数（源文件口径，单/双边不统一） |
| `fees` / `feepct` | 4 年费用（元）/ 费用占本金比例 |
| `start` / `end` / `years` | 样本起止与年数 |
| `years_src` | 年数来源：源文件 / 起止日期 / n_months/12 / 收益反推 |
| `y2022` … `y2026` | 逐年收益（仅模型库，空值多） |
| `src` | 源文件 |

### 6.2 派生口径

```text
4 年累计收益   = 净值末 / 净值初 − 1
年化（CAGR）   = (1 + 累计)^(1 / years) − 1
年化净利       = 累计收益 × 100 万 ÷ years
年交易额(估)   ≈ 年换手 × 100 万
4 年费用/本金  = fees ÷ 100 万（优先用源文件 feepct）
盈亏比 PF      = 盈利金额 ÷ |亏损金额|
```

> `年换手` 与 `费用/本金` 的分子分母在不同源文件不完全一致；本目录只在同一文件内做横向比较，不跨口径硬比。
> 分位口径：**p10/p90 = `sorted[int(p · n)]`（0 起下标）**；中位 = `statistics.median`（偶数样本取中间两值均值）。

---

## 7. 一句话带走

> **这份榜单最大的价值，不是告诉你“哪个策略年化 63%”，而是告诉你“63% 是怎么来的、哪一年赚的、要付多少成本、以及为什么不能直接上线”。**

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
