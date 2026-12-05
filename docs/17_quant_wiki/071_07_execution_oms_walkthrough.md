---
title: 12-07 · 执行 OMS 实战：订单生命周期、切片与对账
part: 17_quant_wiki
order: 71
desc: 这一章从代码层讲：订单从意图到成交经过什么、怎么切片、怎么对账、怎么处理异常。
origin: ai_quant_fund_know/12_bottomup/07_execution_oms_walkthrough.md
source: wiki
---
# 12-07 · 执行 OMS 实战：订单生命周期、切片与对账

> 这一章从代码层讲：**订单从意图到成交经过什么、怎么切片、怎么对账、怎么处理异常。**
> 目标：你知道“回测/实盘”在订单层差在哪。

---

## 1. 订单生命周期

```text
OrderIntent（意图）
  → 风控预检（RiskVerdict）
  → Order（订单）
  → 切片/路由（Slicer/Router）
  → Broker/Exchange
  → Fill（成交）
  → Position/Cash
  → Reconcile（对账）
  → Attribution（归因）
```

### 1.1 状态

| 状态 | 含义 |
|---|---|
| `new` | 新建 |
| `approved` | 风控通过 |
| `submitted` | 已报 |
| `partial` | 部分成交 |
| `filled` | 全部成交 |
| `cancelled` | 撤销 |
| `rejected` | 拒绝 |

---

## 2. 代码模块

| 模块 | 文件 | 作用 |
|---|---|---|
| 订单 | `engine/orders.py` | 订单/状态 |
| 执行 | `engine/execution.py` | 执行/切片 |
| 券商网关 | `engine/broker_gateway.py` | 券商接口 |
| 实时路由 | `engine/live_router.py` | 实盘路由 |
| 对账 | `engine/reconcile.py` | 订单/成交/持仓/现金 |
| 账户 | `engine/account.py` | 现金/持仓 |
| 费用 | `engine/fees.py` | 费用 |

---

## 3. 订单校验

```python
# 伪代码
def validate(order):
    assert order.price within limit_up_limit_down
    assert order.qty % lot == 0
    assert order.side in ('buy','sell')
    assert order.qty <= available
    assert order.qty <= 0.1 * adv
    if order.side == 'buy':
        assert order.stop_loss is not None
```

**拒绝原因**：
- 价格越界；
- 数量不是整手；
- 资金/持仓不足；
- 超过 ADV；
- 涨跌停/停牌；
- 风控限额。

---

## 4. 切片

| 方法 | 规则 | 适合 |
|---|---|---|
| TWAP | 时间均分 | 流动性好 |
| VWAP | 跟随成交量 | 大单 |
| POV | 参与率 | 控制冲击 |
| IS | 实施差额 | 机构 |
| 冰山 | 隐藏大单 | 防冲击 |

**代码（示意）**：

```python
def twap_slices(total_qty, n_slices):
    base = total_qty // n_slices
    slices = [base] * n_slices
    slices[-1] += total_qty - sum(slices)
    return slices
```

---

## 5. 券商/模拟

### 5.1 模拟

- `engine/broker_gateway.py` 的模拟实现；
- 按开盘价/限价成交；
- 费用/滑点；
- 涨跌停/停牌。

### 5.2 实盘

- 券商 API/QMT/半自动；
- 下单/撤单/回报；
- 对账；
- 异常处理。

**原则**：
- LLM 不能直接下单；
- 执行器专用；
- 所有订单可追溯。

---

## 6. 对账

```python
from engine.reconcile import reconcile_snapshot
rec = reconcile_snapshot(
    orders=orders,
    fills=fills,
    positions=positions,
    cash=cash,
)
if not rec.ok:
    alert("对账不平")
    stop_new_orders()
```

**检查**：
- 订单状态；
- 成交价/量/费用；
- 持仓/成本；
- 现金；
- NAV；
- 归因分项和。

---

## 7. 异常处理

| 异常 | 动作 |
|---|---|
| 拒单 | 重试/放弃/告警 |
| 部分成交 | 剩余撤/追 |
| 重复下单 | 幂等键/去重 |
| 漏单 | 对账/补单 |
| 券商挂 | 停止新单/保留止损 |
| 价格越界 | 修正/放弃 |
| 风控挂 | 拒绝所有订单 |

---

## 8. 一个日频执行示例

```text
14:30 生成 T+1 计划
14:50 人工确认
09:30 T 日开盘：
  - 读取计划
  - 风控预检
  - 按开盘价/限价下单
  - 记录成交
15:00 对账/NAV
```

---

## 9. 常见坑

| 坑 | 现象 | 修正 |
|---|---|---|
| 无幂等 | 重复下单 | 幂等键 |
| 无对账 | 账实不符 | 对账 |
| 忽略涨跌停 | 无法成交 | 预检 |
| 忽略 ADV | 冲击 | 切片 |
| LLM 下单 | 事故 | 物理隔离 |
| 无审计 | 不可追 | 日志 |

---

## 10. 检查清单

- [ ] 订单状态机？
- [ ] 校验（价格/数量/资金/ADV/止损）？
- [ ] 切片/路由？
- [ ] 券商/模拟？
- [ ] 对账（订单/成交/持仓/现金/NAV）？
- [ ] 异常处理？
- [ ] 幂等/审计？
- [ ] LLM 不能下单？

---

## 11. 下一步

- Agent 编排：去 [12_bottomup/08_agent_orchestration_walkthrough.md](../17_quant_wiki/072_08_agent_orchestration_walkthrough.md)
- 基金模拟：去 [12_bottomup/09_fund_simulation_walkthrough.md](../17_quant_wiki/073_09_fund_simulation_walkthrough.md)
- 执行/监控：去 [06_ai_org/05_execution_monitoring_compliance.md](../17_quant_wiki/034_05_execution_monitoring_compliance.md)
- 项目实盘：去 `ai_invest/ai_trading/live_trading_app/`

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
