---
title: 06-03 · Prompt、记忆、工具、评测与重放
part: 17_quant_wiki
order: 32
desc: 一句话：Agent 的可靠性不来自“更聪明的模型”，而来自“更窄的角色 + 更严的 schema + 更好的工具 + 更完整的重放”。
origin: ai_quant_fund_know/06_ai_org/03_prompt_memory_tools_eval.md
source: wiki
---
# 06-03 · Prompt、记忆、工具、评测与重放

> 一句话：**Agent 的可靠性不来自“更聪明的模型”，而来自“更窄的角色 + 更严的 schema + 更好的工具 + 更完整的重放”。**
> 这一章讲 Agent 工程的五件套：Prompt、记忆、工具、评测、可观测性。

---

## 1. Prompt 工程

### 1.1 五层 Prompt 结构

```text
1. 系统角色（你是谁、不能做什么）
2. 任务目标（今天要产出什么）
3. 输入数据（只给需要的字段）
4. 输出 schema（JSON/字段/枚举）
5. 校验/失败策略（不合格怎么办）
```

### 1.2 一个“研究员 Agent”的 Prompt 骨架

```markdown
你是量化研究员 Agent，运行在 PIT 数据环境中。

## 你能做
- 读论文/研报/失败记录
- 提出可证伪假设
- 写因子/策略代码草稿
- 跑回测/读结果

## 你不能做
- 下单/改账本/改限额/读未来数据
- 修改评价标准
- 删除失败记录

## 输出（JSON）
{
  "hypothesis": "...",
  "mechanism": "...",
  "falsification": "...",
  "data_needs": ["..."],
  "test_plan": "...",
  "risks": ["..."]
}

## 失败
- 数据不可得 → 返回 {"status":"blocked","reason":"..."}
- 不确定 → 返回 {"status":"needs_review","questions":[...]}
```

### 1.3 Prompt 的五个坑

1. **太长**：塞全表 → 模型迷失；
2. **太自由**：没有 schema → 不可解析；
3. **太信任**：让 Agent 自报指标；
4. **太静态**：不随数据/市场更新；
5. **不可重放**：没有版本/哈希。

---

## 2. 结构化输出

### 2.1 为什么必须 schema

- 可解析/可校验；
- 可审计；
- 可降级；
- 可重放。

### 2.2 校验清单

| 校验 | 例子 |
|---|---|
| 字段完整 | 必填字段 |
| 类型 | int/float/enum |
| 范围 | 权重 0–1 |
| 业务规则 | 单票 ≤20% |
| 证据 | evidence_ids 非空 |
| PIT | available_at ≤ as_of |
| 一致性 | 权重和 ≤1 |

### 2.3 失败处理

```text
重试 N 次 → 降级（规则/丢弃）→ 记录 → 不阻断整份报告
```

---

## 3. 记忆

### 3.1 三类记忆

| 类型 | 内容 | 存储 |
|---|---|---|
| **工作记忆** | 当前任务上下文 | prompt/会话 |
| **情景记忆** | 历史决策/结果 | 决策日志/JSONL |
| **语义记忆** | 已验证规律/负结果 | 知识库/向量库 |

### 3.2 记忆的五个要求

1. **可追溯**：每条记忆有来源/时间/证据；
2. **可检索**：按 scope/trigger/资产；
3. **可过期**：市场变了要失效；
4. **可审计**：不能删；
5. **不污染**：未验证观点不入库。

### 3.3 本项目

- `ai_models_discovery` 的 `memory` 表；
- `fleet_system` 的 `events.jsonl`/`state.db`；
- `ai_trading_sim` 的 `agent_sessions`/`experiments`/`knowledge`；
- `docs/research/ai_roles` 的角色记忆。

---

## 4. 工具

### 4.1 工具注册表

| 工具 | 权限 | 说明 |
|---|---|---|
| `get_market_snapshot` | 只读 | PIT 行情 |
| `get_events` | 只读 | 事件 |
| `get_fundamentals` | 只读 | 财报 |
| `score_universe` | 只读 | 模型打分 |
| `run_backtest` | 任务 | 回测（沙盒） |
| `train_model` | 任务 | 训练（预算/审批） |
| `write_memory` | 写 | 记忆（受限） |
| `submit_order` | **禁止 LLM** | 执行器专用 |

### 4.2 工具安全

- 白名单；
- 参数校验；
- 沙盒（无网络/文件/进程）；
- 预算/超时；
- 审计（actor/args/result/hash）。

### 4.3 本项目

- `fleet_system` 的 MCP 8 工具：`fleet_summary/search/submit/detail/metrics/report/cancel/compare`；
- `ai_trading_sim` 的 `sim_*` 工具；
- `ai_data_service` 的 G0–G8 闸门。

---

## 5. 评测

### 5.1 三层评测

| 层 | 评什么 | 方法 |
|---|---|---|
| **单元** | 工具/解析/schema | 单测 |
| **任务** | 假设/因子/回测 | 金标准集 |
| **系统** | 全流程/收益/风险 | 回测/模拟盘 |

### 5.2 LLM-as-judge 的坑

- 偏好长答案/自信语气；
- 不理解数字；
- 可被 prompt 操纵；
- 与人类判断不一致。

**正确做法**：
- 数字由代码复算；
- judge 只评“结构/逻辑/证据”；
- 人工抽检；
- 多 judge/一致性。

### 5.3 行为等价

- 两份代码在同样行情下逐 bar 动作一致；
- 用于 LLM 生成代码的验收；
- 本项目 `MintEval` 式行为等价。

### 5.4 评测指标

| 指标 | 含义 |
|---|---|
| schema 通过率 | 输出可解析 |
| 证据可追溯率 | evidence_span 命中 |
| PIT 合规率 | available_at ≤ as_of |
| 数字复算一致率 | agent vs 代码 |
| 任务完成率 | 假设/因子/回测 |
| 成本/时延 | token/时间 |
| 人工采纳率 | 提案被采纳 |

---

## 6. 可观测性与重放

### 6.1 记录什么

```text
decision_id = hash(as_of + strategy_id + input_snapshot_hash + model_version)
```

- 输入快照；
- 模型版本；
- prompt 版本；
- 工具调用；
- 输出；
- 下游结果。

### 6.2 双写日志

- `events.jsonl`：实时事件；
- `decisions.db`：结构化决策；
- 用 `decision_id` 关联。

### 6.3 重放

- 同输入 → 同输出（或可解释差异）；
- 用于审计/事故/复盘；
- 本项目 `replay_decision`。

---

## 7. 成本与预算

| 预算 | 建议 |
|---|---|
| 单 cycle 试验次数 | 20 |
| 单 Agent 轮次 | 30 |
| Token/cycle | 可配 |
| 并发 Agent | 3 |
| 单训练时长 | 2h |
| 单回测时长 | 10min |

**规则**：
- 预算耗尽 → 收尾 + 输出未完成事项；
- 所有消耗记录 `agent_usage`；
- 不让 Agent 无限循环。

---

## 8. 检查清单

- [ ] Prompt 有角色/目标/输入/schema/失败策略？
- [ ] 输出有 schema 校验？
- [ ] 证据可追溯/PIT？
- [ ] 记忆有来源/过期/可检索？
- [ ] 工具白名单/沙盒/审计？
- [ ] LLM 不能下单/改账本/改限额？
- [ ] 有单元/任务/系统评测？
- [ ] 数字由代码复算？
- [ ] 有 decision_id/重放？
- [ ] 有预算/成本记录？

---

## 9. 下一步

- 想看数据/因子/模型工厂：去 [06_ai_org/04_data_factor_model_factory.md](../17_quant_wiki/033_04_data_factor_model_factory.md)
- 想看执行/监控：去 [06_ai_org/05_execution_monitoring_compliance.md](../17_quant_wiki/034_05_execution_monitoring_compliance.md)
- 想看 90 天：去 [06_ai_org/06_ai_worker_and_90days.md](../17_quant_wiki/035_06_ai_worker_and_90days.md)
- 想看项目 Agent 设计：去 `ai_invest/ai_trading_agents/design/13_Agent工程_提示词_记忆_工具与评测.md`

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
