---
title: 07-02 · 第 2 周：跑通一次可复现回测
part: 17_quant_wiki
order: 38
desc: 本周目标：用本项目真实数据/引擎，跑一次“扣费、T+1、含约束”的回测，并能解释每一个数字。
origin: ai_quant_fund_know/07_simulation/02_week2_run_backtest.md
source: wiki
---
# 07-02 · 第 2 周：跑通一次可复现回测

> 本周目标：**用本项目真实数据/引擎，跑一次“扣费、T+1、含约束”的回测，并能解释每一个数字。**
> 产出：回测报告（模板在 `07_simulation/00`）。

---

## 1. 选一个入口

| 入口 | 命令 | 适合 |
|---|---|---|
| 多因子 33 策略 | `python ai_invest/ai_trading_quant/run_quant_strategies.py --only-ids` | 股票 |
| 多因子 10 策略 | `python ai_invest/ai_trading_factors/run_all.py --windows W4` | 股票 |
| 历史基金 28 策略 | `python ai_invest/ai_history_fund/run_all.py --list` | 多资产 |
| 20 种组合方法 | `python ai_invest/ai_trading/ai_model_trading_method/common/runner.py --methods all --timing none --tag base` | 组合 |
| 全球资产 | `python ai_invest/ai_trading/ai_models_global/run_global.py run --policy elite2` | 全球 |
| 模拟基金 | `python -m ai_trading_sim...`（见 README） | 全流程 |

**建议**：第一次用 `ai_history_fund` 或 `ai_trading_factors`，因为文档全、跑得快。

---

## 2. 跑之前先查口径

| 问题 | 检查 | 不合格后果 |
|---|---|---|
| universe | PIT 成分？含退市？ | 幸存者偏差 |
| 信号/成交 | T-1 收盘 → T 开盘？ | 前视 |
| 费用 | 佣金/印花税/过户费/滑点？ | 高估 |
| 撮合 | 涨跌停/停牌/成交量？ | 无法成交 |
| 标签 | 与持有期匹配？ | IC 高但不赚钱 |
| 切分 | train/valid/test？ | 过拟合 |
| 基准 | 同源/PIT？ | 超额虚高 |

---

## 3. 跑一次（示例：历史基金策略）

```powershell
cd F:\ProjectsAI\projects\ycz_ai_platform\ai_invest\ai_history_fund
python run_all.py --list
python run_all.py --only dennis_turtles,antonacci_gem,thorp_pairs
```

产物：
```text
output/<strategy>/
├── daily.csv          # 逐日净值/现金/仓位/费用/换手
├── trades.csv         # FIFO round-trip
├── fills.csv          # 逐笔成交
├── monthly_returns.csv
├── yearly_returns.csv
└── metrics.json       # 指标 + 参数
```

---

## 4. 读结果：先看什么

| 顺序 | 指标 | 为什么 |
|---|---|---|
| 1 | MDD/Calmar | 能不能活 |
| 2 | Sharpe/Sortino | 风险调整 |
| 3 | 分窗/分年 | 稳不稳 |
| 4 | 换手/费用 | 成本 |
| 5 | 交易笔数/胜率/PF | 样本/质量 |
| 6 | 单笔占比 | 是否靠一笔 |
| 7 | 与基准 | 超额 |
| 8 | 相关性 | 组合价值 |

---

## 5. 必做的四个实验

### 5.1 成本敏感性

```text
0bps / 10bps / 20bps
```

- 20bps 后 Sharpe 是否 ≥60%？
- 盈亏平衡点在哪？
- 高换手策略会崩。

### 5.2 分窗

```text
W1/W2/W3/W4 各自收益/Sharpe/MDD
```

- 是否 ≥3/4 正？
- 熊窗超额？
- 是否靠某一窗？

### 5.3 参数邻档

```text
主参数 ±20%
```

- 绩效保持率 ≥0.5？
- 是否“参数针尖”？

### 5.4 多 seed（ML 模型）

```text
seed 42/7/101
```

- Sharpe 方差？
- 是否单 seed 运气？

---

## 6. 回测报告模板

```markdown
# 回测报告：<策略>

## 1. 口径
- 区间：
- 池：
- 信号/成交：
- 费用：
- 约束：
- 基准：

## 2. 结果
| 指标 | 值 |
|---|---|
| 累计 | |
| 年化 | |
| Sharpe | |
| MDD | |
| Calmar | |
| 换手 | |
| 费用/本金 | |

## 3. 分窗
| 窗 | 区间 | 累计 | Sharpe | MDD |
|---|---|---|---|---|

## 4. 交易统计
| 笔数 | 胜率 | PF | 平均持仓 | 最大单笔 | 单笔占比 |
|---|---|---|---|---|---|

## 5. PIT/前视审计
- universe：
- 特征：
- 标签：
- 结论：

## 6. 成本敏感性
| 成本 | 年化 | Sharpe | 结论 |
|---|---:|---:|---|

## 7. 参数邻档
| 参数 | 绩效保持率 |
|---|---:|

## 8. 结论
- 可用/观察/淘汰：
- 理由：
- 下一步：
```

---

## 7. 常见错误

| 错误 | 症状 | 修正 |
|---|---|---|
| 用全样本标准化 | IC 高、实盘崩 | 只用训练窗 |
| 用当日收盘成交 | 收益虚高 | T+1 |
| 漏印花税 | 高换手虚高 | 加 5bp |
| 用今天成分股 | 幸存者 | PIT |
| 单窗/单 seed | 运气 | 多窗/多 seed |
| 反复调参 | 过拟合 | 预注册/DSR |

---

## 8. 本周任务清单

- [ ] 选一个入口，跑通；
- [ ] 找到 output 文件；
- [ ] 读 metrics/daily/trades；
- [ ] 做成本/分窗/参数/seed；
- [ ] 查 PIT/前视；
- [ ] 写回测报告；
- [ ] 让 AI 挑 3 个漏洞。

---

## 9. 评分（本周 30 分）

| 项 | 分值 |
|---|---:|
| 跑通/可复现 | 8 |
| 口径正确 | 8 |
| 成本/分窗/参数 | 8 |
| PIT 审计 | 4 |
| 报告清晰 | 2 |

---

## 10. 下一步

- 第 3 周：去 [07_simulation/03_week3_portfolio_risk.md](../17_quant_wiki/039_03_week3_portfolio_risk.md)
- 想看回测偏差：去 [05_evaluation/01_backtest_bias_pit.md](../17_quant_wiki/025_01_backtest_bias_pit.md)
- 想看 DSR/PBO：去 [05_evaluation/02_dsr_pbo_multiple_testing.md](../17_quant_wiki/026_02_dsr_pbo_multiple_testing.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
