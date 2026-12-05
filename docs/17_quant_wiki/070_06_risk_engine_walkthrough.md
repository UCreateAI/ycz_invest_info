---
title: 12-06 · 风险引擎实战：限额、预检、熔断与压力测试
part: 17_quant_wiki
order: 70
desc: 这一章从代码层讲：风控怎么写成代码、怎么在订单前拦截、怎么在盘中熔断。
origin: ai_quant_fund_know/12_bottomup/06_risk_engine_walkthrough.md
source: wiki
---
# 12-06 · 风险引擎实战：限额、预检、熔断与压力测试

> 这一章从代码层讲：**风控怎么写成代码、怎么在订单前拦截、怎么在盘中熔断。**
> 目标：你知道一个订单从“意图”到“成交”要过哪些风控。

---

## 1. 风控模块

| 模块 | 文件 | 作用 |
|---|---|---|
| 风险引擎 | `engine/risk.py` | 限额/告警/决策 |
| 订单预检 | `engine/pre_trade_risk.py` | 订单前检查 |
| 熔断 | `engine/kill_switch.py` | 停止/清仓 |
| 风控事件 | `engine/risk.py` | `RiskAlert` |
| 组合约束 | `engine/portfolio_policy.py` | 权重/集中度 |

---

## 2. 风控四层

```text
事前：限额/预检
事中：监控/熔断
事后：归因/复盘
治理：规则/审批/审计
```

---

## 3. 限额

### 3.1 常见限额

| 限额 | 建议 |
|---|---|
| 单票 | 5–20% |
| 单策略 | 20–40% |
| 单资产 | 30–50% |
| 行业 | 20–30% |
| 总杠杆 | 1–2× |
| 现金 | 2–10% |
| 换手 | 按策略 |
| 流动性 | ≤10% ADV |

### 3.2 代码（示意）

```python
from engine.risk import RiskLimits, RiskEngine, RiskContext

limits = RiskLimits(
    max_single_weight=0.10,
    max_strategy_weight=0.40,
    max_gross_leverage=1.2,
    min_cash=0.05,
    max_drawdown_warn=0.10,
    max_drawdown_stop=0.15,
)
engine = RiskEngine(limits)
decision = engine.check(RiskContext(weights=..., nav=..., peak=...))
```

（字段以 `risk.py` 为准。）

---

## 4. 订单预检

`engine/pre_trade_risk.py::check_order(...)`：

- 价格在涨跌停内；
- 数量符合最小单位；
- 买入有止损；
- 可用资金/持仓；
- 单票/行业/总仓位；
- 流动性（ADV）；
- 禁止自成交/对敲。

**返回**：
- approve；
- reject；
- modify/scale（只能减）。

---

## 5. 熔断

### 5.1 规则（本项目组合层）

```text
−10% → 减半
−15% → 清仓
冷却 20 天 → 重估
```

### 5.2 代码（示意）

```python
def circuit_breaker(nav, peak, state):
    dd = nav / peak - 1
    if dd <= -0.15:
        return "KILL"
    if dd <= -0.10:
        return "DELEVERAGE"
    return "NORMAL"
```

### 5.3 动作

| 动作 | 含义 |
|---|---|
| WARN | 通知/报告 |
| DELEVERAGE | 目标仓位 ×0.5 |
| STOP_BUY | 只允许卖出 |
| KILL | 清仓/暂停 |

**原则**：
- 规则事前写死；
- 只减不加；
- fail-closed；
- 人工总开关。

---

## 6. 压力测试

| 情景 | 假设 | 检查 |
|---|---|---|
| 股票 −30% | 一周 | 回撤/保证金 |
| 债券 −5% | 利率 +100bp | 久期 |
| 商品 −20% | 需求崩 | CTA |
| 相关性 +0.3 | 分散失效 | 组合 |
| 波动 ×2 | 期权/降仓 | 保证金 |
| 流动性 −50% | 冲击 ×2 | 容量 |

---

## 7. 风险指标

| 指标 | 代码/公式 |
|---|---|
| 波动 | `returns.std()*sqrt(252)` |
| MDD | `nav/nav.cummax()-1` |
| VaR | `-np.percentile(returns,5)` |
| CVaR | `-returns[returns<=-VaR].mean()` |
| 集中度 | `sum(w**2)` |
| 杠杆 | `sum(abs(w))` |

---

## 8. 常见坑

| 坑 | 现象 | 修正 |
|---|---|---|
| 风控事后 | 已亏 | 事前预检 |
| 规则可绕过 | 事故 | 代码硬约束 |
| 只减不加 | 风控加仓 | 强制 |
| fail-open | 风控挂=放行 | fail-closed |
| 熔断太近/远 | 频繁/太晚 | 回测 |
| 无冷却 | 反复进出 | 冷却期 |

---

## 9. 检查清单

- [ ] 限额（单票/策略/资产/行业/杠杆/现金）？
- [ ] 订单预检？
- [ ] 熔断/冷却？
- [ ] 只减不加？
- [ ] fail-closed？
- [ ] 压力测试？
- [ ] 风险事件/审计？
- [ ] 人工总开关？

---

## 10. 下一步

- 执行 OMS：去 [12_bottomup/07_execution_oms_walkthrough.md](../17_quant_wiki/071_07_execution_oms_walkthrough.md)
- Agent 编排：去 [12_bottomup/08_agent_orchestration_walkthrough.md](../17_quant_wiki/072_08_agent_orchestration_walkthrough.md)
- 风险方法：去 [04_portfolio_risk/02_risk_metrics_drawdown.md](../17_quant_wiki/021_02_risk_metrics_drawdown.md)
- 压力测试：去 [04_portfolio_risk/03_stress_cost_capacity.md](../17_quant_wiki/022_03_stress_cost_capacity.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
