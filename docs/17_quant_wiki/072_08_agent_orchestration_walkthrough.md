---
title: 12-08 · Agent 编排实战：FundCycle、DAG、调度器与工具权限
part: 17_quant_wiki
order: 72
desc: 这一章从代码层讲：Agent 怎么被编排成一条研究/交易流水线，怎么审批、怎么降级、怎么审计。
origin: ai_quant_fund_know/12_bottomup/08_agent_orchestration_walkthrough.md
source: wiki
---
# 12-08 · Agent 编排实战：FundCycle、DAG、调度器与工具权限

> 这一章从代码层讲：**Agent 怎么被编排成一条研究/交易流水线，怎么审批、怎么降级、怎么审计。**
> 目标：你知道一个“AI 基金”在代码里长什么样。

---

## 1. 编排模块

| 模块 | 文件 | 作用 |
|---|---|---|
| FundCycle | `engine/agent_cycle.py` | 单组织研究闭环 |
| DAG | `engine/cycle_dag.py` | 并行任务/依赖/审批 |
| 调度器 | `engine/agent_scheduler.py` | 并发/配额/优先级/预算 |
| 工具 | `engine/agent_tools.py` | 权限化工具 |
| 组织 | `engine/org.py` / `org_loop.py` | 组织/运营 |
| 员工 | `engine/employee.py` | 员工/合同/牌照 |
| 赛季 | `engine/league.py` | 竞争/排名 |
| 资本 | `engine/capital_alloc.py` | 配资 |

---

## 2. FundCycle 状态机

```text
idea → data → model → backtest → evaluate
  → [approve 闸门] → allocate → monitor → done
```

- 只执行调用方注册的 handler；
- 不内置下单/改账本；
- `evaluate` 后自动生成 `allocate` 提案，停在 `approve`；
- `resume(decision)` 才进入 `allocate/monitor`；
- 失败/阻断 → 停止。

### 2.1 代码（示意）

```python
from engine.agent_cycle import FundCycleRunner

runner = FundCycleRunner(handlers={
    "idea": idea_handler,
    "data": data_handler,
    "model": model_handler,
    "backtest": backtest_handler,
    "evaluate": eval_handler,
    "allocate": alloc_handler,
    "monitor": monitor_handler,
})
state = runner.start(cycle_input)
state = runner.resume(decision="approve", approver="user")
```

（接口以 `agent_cycle.py` 为准。）

---

## 3. CycleDag

```python
from engine.cycle_dag import DagNode, CycleDag, run_dag

dag = CycleDag([
    DagNode("data", "research", load_data),
    DagNode("model_a", "model", train_a, depends_on=("data",)),
    DagNode("model_b", "model", train_b, depends_on=("data",)),
    DagNode("approve", "human", None, depends_on=("model_a","model_b"), approval_required=True),
])
result = run_dag(dag, max_workers=4, approvals=["approve"])
```

**规则**：
- 拓扑排序；
- 依赖失败 → 下游 skipped；
- 审批节点未获批 → `awaiting_approval`；
- 环检测。

---

## 4. AgentScheduler

```python
from engine.agent_scheduler import AgentPolicy, ScheduledTask, AgentScheduler

scheduler = AgentScheduler(policies={
    "research": AgentPolicy(max_concurrent=2, max_tasks=10, budget=100000),
    "coder": AgentPolicy(max_concurrent=1, max_tasks=5, budget=200000),
})
scheduler.submit(ScheduledTask(agent="research", priority=1, payload={...}))
scheduler.run()
```

**能力**：
- 全局并发；
- 每 Agent 配额；
- 优先级；
- 超时/重试；
- 预算；
- 结构化结果/事件。

---

## 5. 工具权限

| 工具 | 权限 | 说明 |
|---|---|---|
| `sim_query` | 只读 | 资产池/时钟/组合/分支 |
| `sim_report` | 只读 | 报告/结果 |
| `sim_propose_model` | 提案 | 写提案，等审批 |
| `sim_train` | 任务 | 训练 |
| `sim_backtest` | 任务 | 回测 |
| `place_order` | **禁止** | 永远拒绝 |
| `update_ledger` | **禁止** | 永远拒绝 |
| `set_allocation` | **禁止** | 永远拒绝 |

**原则**：
- LLM 只能读/提案；
- 写操作要审批；
- 下单/改账本物理隔离。

---

## 6. 失败策略

| 失败 | 动作 |
|---|---|
| 数据失败 | 停止新开仓 |
| 模型失败 | 用上一版/规则 |
| LLM 超时 | 降级规则 |
| schema 失败 | 重试/丢弃 |
| 风控失败 | 拒绝所有订单 |
| 审批超时 | 不执行 |

---

## 7. 审计

- 会话 JSONL；
- 工具调用（actor/args/result/hash）；
- 提案/审批；
- 决策/订单/成交；
- 可重放。

---

## 8. 一个完整示例

```text
D1 研究 Agent 提假设 → Hypothesis
D2 数据 Agent 检查 PIT → DataView
D3 模型 Agent 训练 → ModelArtifact
D4 回测 Agent 跑 → BacktestReport
D5 评估 Agent 挑刺 → ReviewReport
D6 审批节点（人）→ approve
D7 组合 Agent 配资 → Allocation
D8 监控 Agent 跟踪 → 报告
```

---

## 9. 常见坑

| 坑 | 现象 | 修正 |
|---|---|---|
| Agent 万能 | 权限过大 | 最小权限 |
| 无预算 | 成本失控 | 预算 |
| 无审批 | 擅自上线 | 审批节点 |
| 无重放 | 不可审计 | 日志 |
| 无降级 | 一挂全停 | fail-closed/规则 |
| 自报指标 | 不可信 | 独立复算 |

---

## 10. 检查清单

- [ ] 状态机/依赖？
- [ ] 审批节点？
- [ ] 并发/配额/预算？
- [ ] 工具权限（读/提案/任务/禁止）？
- [ ] 失败降级？
- [ ] 审计/重放？
- [ ] LLM 不能下单/改账本？
- [ ] 人工总开关？

---

## 11. 下一步

- 基金模拟：去 [12_bottomup/09_fund_simulation_walkthrough.md](../17_quant_wiki/073_09_fund_simulation_walkthrough.md)
- 从模型到基金：去 [12_bottomup/10_bottomup_to_fund_case.md](../17_quant_wiki/074_10_bottomup_to_fund_case.md)
- Agent 设计：去 [06_ai_org/02_agent_roles_multiagent.md](../17_quant_wiki/031_02_agent_roles_multiagent.md)
- 项目设计：去 `ai_invest/ai_trading_sim/design/09_量化基金闭环与Agentic智能.md`

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
