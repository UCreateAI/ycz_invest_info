---
title: 12-04 · 回测引擎实战：撮合、费用、T+1 与对账
part: 17_quant_wiki
order: 68
desc: 这一章从代码层讲：回测引擎怎么撮合、怎么算费用、怎么处理 T+1/涨跌停/停牌、怎么对账。
origin: ai_quant_fund_know/12_bottomup/04_backtest_engine_walkthrough.md
source: wiki
---
# 12-04 · 回测引擎实战：撮合、费用、T+1 与对账

> 这一章从代码层讲：**回测引擎怎么撮合、怎么算费用、怎么处理 T+1/涨跌停/停牌、怎么对账。**
> 目标：你能看懂一个回测结果，知道每个数字是怎么来的。

---

## 1. 回测引擎的核心模块

| 模块 | 文件 | 作用 |
|---|---|---|
| 模拟主循环 | `engine/simulator.py` | 时间/账户/订单/成交 |
| 撮合 | `engine/matching.py` | 价格/数量/约束 |
| 费用 | `engine/fees.py` | 佣金/税/过户费 |
| 订单 | `engine/orders.py` | 订单生命周期 |
| 执行 | `engine/execution.py` | 切片/成交 |
| 账户 | `engine/account.py` | 现金/持仓 |
| 对账 | `engine/reconcile.py` | 订单/成交/持仓/现金 |
| 指标 | `engine/metrics.py` | 收益/风险/交易 |

---

## 2. 一次回测的流程

```text
初始化（资金/池/费用/约束）
  → 逐日：
    1. 更新行情/成分
    2. 生成信号（T-1 或 T）
    3. 目标权重
    4. 订单构造
    5. 风控预检
    6. 撮合（T+1 开盘/涨跌停/停牌/ADV）
    7. 成交/费用/持仓/现金
    8. 记录净值
  → 期末强平
  → 指标/报告/对账
```

---

## 3. T+1 与约束

### 3.1 T+1

- A 股当日买入不能卖出；
- 信号 T-1 收盘 → T 开盘成交；
- 回测必须模拟“可卖数量”。

### 3.2 涨跌停

- 涨停买不进；
- 跌停卖不出；
- 一字板：无法成交；
- 回测应“放弃/顺延”。

### 3.3 停牌

- 无价/无法交易；
- 用最后有效价估值；
- 复牌后处理。

### 3.4 成交量

```text
单日交易量 ≤ 10% ADV（前 5 日均量）
```

- 防大单冲击；
- 超限则缩减/拆分。

---

## 4. 费用

### 4.1 A 股

| 费用 | 费率 | 方向 |
|---|---:|---|
| 佣金 | 0.03% | 双边（最低 5 元） |
| 印花税 | 0.05% | 卖出（2023-08 后） |
| 过户费 | 0.001% | 双边 |
| 滑点 | 0–20bps | 双边 |

### 4.2 其他

- 融券费 8–15%/年；
- 融资利息 4–8%/年；
- 期货展期；
- 期权保证金。

### 4.3 代码

```python
from engine.fees import FeeRule, FeeRegistry
fee = FeeRule(commission=0.0003, min_commission=5, stamp_sell=0.0005, transfer=0.00001)
cost = fee.compute(side='buy', amount=100000)
```

（具体字段以 `fees.py` 为准。）

---

## 5. 撮合

### 5.1 撮合价格

| 方式 | 价格 | 用途 |
|---|---|---|
| 开盘价 | T 开盘 | 常用 |
| 收盘价 | T 收盘 | 不建议（前视） |
| VWAP | 均价 | 执行 |
| 限价 | 指定 | 控制 |

### 5.2 撮合数量

```text
quantity = min(目标数量, 可买/可卖, 10% ADV)
```

- 整手（100 股）；
- 资金/持仓约束；
- 涨跌停/停牌。

---

## 6. 对账

### 6.1 对什么

| 对象 | 检查 |
|---|---|
| 订单 | 状态/数量/价格 |
| 成交 | 价格/数量/费用 |
| 持仓 | 数量/成本/市值 |
| 现金 | 可用/冻结/总 |
| 净值 | NAV |
| 归因 | 分项和 = 总收益 |

### 6.2 代码

```python
from engine.reconcile import reconcile_snapshot
result = reconcile_snapshot(orders=..., fills=..., positions=..., cash=...)
```

**原则**：对账不平，不交易。

---

## 7. 指标

`engine/metrics.py` 计算：

- 累计/年化/波动/Sharpe/Sortino/Calmar；
- MDD/水下时间；
- 胜率/PF/平均盈亏/最大单笔；
- 换手/费用；
- 月度/年度；
- 分窗。

---

## 8. 一个最小回测配置

```python
from engine.simulator import SimConfig, run_simulation

cfg = SimConfig(
    start='2022-10-17',
    end='2026-10-23',
    initial_cash=1_000_000,
    universe='csi300_pit',
    topk=5,
    rebalance='weekly',
    take_profit=0.10,
    stop_loss=0.05,
    commission=0.0003,
    stamp_sell=0.0005,
    slippage_bps=10,
)
result = run_simulation(cfg)
```

（字段以 `SimConfig` 为准。）

---

## 9. 常见坑

| 坑 | 现象 | 修正 |
|---|---|---|
| 用收盘成交 | 前视 | T+1 开盘 |
| 忽略涨跌停 | 无法成交 | 约束 |
| 忽略停牌 | 虚假成交 | 约束 |
| 忽略 ADV | 容量虚高 | 10% |
| 漏印花税 | 高换手虚高 | 加 5bp |
| 期末不强平 | 收益虚高 | 强平 |
| 对账不平 | 账实不符 | 停 |

---

## 10. 检查清单

- [ ] T+1？
- [ ] 涨跌停/停牌？
- [ ] 10% ADV？
- [ ] 佣金/印花税/过户费/滑点？
- [ ] 期末强平？
- [ ] 对账？
- [ ] 指标口径？
- [ ] 可复现？

---

## 11. 下一步

- 组合优化：去 [12_bottomup/05_portfolio_optimizer_walkthrough.md](../17_quant_wiki/069_05_portfolio_optimizer_walkthrough.md)
- 风险引擎：去 [12_bottomup/06_risk_engine_walkthrough.md](../17_quant_wiki/070_06_risk_engine_walkthrough.md)
- 执行 OMS：去 [12_bottomup/07_execution_oms_walkthrough.md](../17_quant_wiki/071_07_execution_oms_walkthrough.md)
- 项目回测：去 [08_project/02_backtest_index.md](../17_quant_wiki/045_02_backtest_index.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
