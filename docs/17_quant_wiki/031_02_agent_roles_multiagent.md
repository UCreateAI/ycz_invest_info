---
title: 06-02 · Agent 角色手册与多智能体协作模式
part: 17_quant_wiki
order: 31
desc: 一句话：多 Agent 不是“开更多聊天窗口”，而是“把不同职责、不同证据、不同权限的角色，用结构化契约组织起来”。
origin: ai_quant_fund_know/06_ai_org/02_agent_roles_multiagent.md
source: wiki
---
# 06-02 · Agent 角色手册与多智能体协作模式

> 一句话：**多 Agent 不是“开更多聊天窗口”，而是“把不同职责、不同证据、不同权限的角色，用结构化契约组织起来”。**
> 这一章给角色手册、六种协作模式、论文对照、反模式。

---

## 1. 角色手册（基金版）

### 1.1 投研线

| 角色 | 目标 | 输入 | 输出 | 关键约束 |
|---|---|---|---|---|
| **研究 Agent** | 提可检验假设 | 论文/失败记录/数据能力 | `Hypothesis` | 必须可证伪 |
| **因子 Agent** | 挖因子/写表达式 | 假设/数据 | `FactorCandidate` + IC | 必须过沙盒/PIT |
| **模型 Agent** | 训模型/调参 | 因子/标签/切分 | `ModelArtifact` | 不能看测试集 |
| **回测 Agent** | 跑统一口径回测 | 模型/策略/费用 | `BacktestReport` | 不能改成本/撮合 |
| **评估 Agent** | 挑战过拟合 | 回测/稳健性 | `ReviewReport` | 独立复算 |
| **宏观 Agent** | regime/叙事 | 宏观序列/新闻 | `RegimeState` | 不能编数据 |

### 1.2 交易线

| 角色 | 目标 | 输入 | 输出 | 关键约束 |
|---|---|---|---|---|
| **PM Agent** | 合成论点/目标权重 | Evidence + 模型分数 | `Thesis[]` | 不能下单 |
| **组合 Agent** | 优化/约束 | Thesis/风险预算 | `TargetPosition` | 不能改限额 |
| **交易 Agent** | 订单构造 | TargetPosition | `OrderIntent` | 必须过风控 |
| **执行分析 Agent** | 滑点/成交分析 | Fill | 执行报告 | 不能改账本 |

### 1.3 风控/治理线

| 角色 | 目标 | 输入 | 输出 | 关键约束 |
|---|---|---|---|---|
| **风控 Agent** | 一票否决 | OrderIntent | `RiskVerdict` | fail-closed |
| **持仓审查 Agent** | HOLD/REDUCE/SELL | 持仓/论点 | 建议 | 不能直接卖 |
| **审计 Agent** | 留痕/复核 | 全链路 | 审计报告 | 不能删记录 |
| **复盘 Agent** | 归因/教训 | 结果 | `Lesson[]` | 必须有数字 |
| **元层 Agent** | 赛马/资源/仲裁 | 季度记录 | 提案 | 不能改红线 |

---

## 2. 六种多智能体协作模式

### 2.1 流水线（Pipeline）

```text
数据 → 因子 → 模型 → 回测 → 评估 → 组合 → 风控 → 执行
```

- 优点：清晰、可审计；
- 缺点：串行、慢；
- 适合：日频/周频。

**本项目**：`FundCycle` / `CycleDag`。

### 2.2 辩论（Debate）

```text
看多 Agent ↔ 看空 Agent → 裁判/PM → 决策
```

- 优点：多视角、减少确认偏误；
- 缺点：成本、可能“和稀泥”；
- 适合：事件/个股/宏观判断。

**论文**：TradingAgents、AlphaAgents、FinCon。

### 2.3 委员会（Committee / Ensemble）

```text
多个 Agent 独立打分 → 聚合（投票/加权/置信度）→ 决策
```

- 优点：稳健、可并行；
- 缺点：聚合偏差、相关性；
- 适合：选股/评分。

### 2.4 黑板（Blackboard）

```text
共享工作区：Agent 读写证据/假设/结果
```

- 优点：灵活、可追踪；
- 缺点：并发/冲突；
- 适合：长周期研究。

### 2.5 层次（Hierarchical）

```text
元层 Agent → 子团队（研究/交易/风控）→ 员工
```

- 优点：可扩展、分工；
- 缺点：信息损失、协调成本；
- 适合：多策略基金。

**论文**：HedgeAgents、Steward。

### 2.6 市场/赛马（Market / Competition）

```text
多个组织/策略并行 → 榜单 → 资本分配 → 淘汰
```

- 优点：自然选择、抗过拟合；
- 缺点：短期主义、运气；
- 适合：多策略/多团队。

**本项目**：`ai_quant_org` 赛季/联盟。

---

## 3. 论文对照

| 论文 | 核心思想 | 可用点 | 坑 |
|---|---|---|---|
| **TradingAgents** | 分析师/研究员/交易员/风控多角色辩论 | 角色分工、辩论、记忆 | 回测短、成本高 |
| **FinCon** | 概念化组织、层级沟通 | 组织架构 | 实现复杂 |
| **FinMem** | 分层记忆（短期/长期） | 记忆设计 | 遗忘/检索 |
| **HedgeAgents** | 多 Agent 对冲基金 | 风控/协作 | 模拟环境 |
| **Steward** | 监督/治理 | 元层治理 | 需要证据 |
| **MarketSenseAI** | GPT-4 选股 | 文本/多信号 | 前视/样本 |
| **QuantAgent** | 多 Agent 量化 | 流水线 | 工程 |
| **AlphaAgents** | 基本面/情绪/估值辩论 | 辩论模式 | 小样本 |
| **ContestTrade** | 多 Agent 竞赛 | 赛马 | 短期 |
| **KTD-FIN** | 知识/工具/数据 | 工具调用 | 工程 |

---

## 4. 协作的五个反模式

### 4.1 “所有人都是交易员”

- 每个 Agent 都能下单 → 灾难；
- 正确：只有执行器能下单，LLM 不能。

### 4.2 “辩论到 consensus”

- 强制一致 → 和稀泥/沉默；
- 正确：保留分歧/置信度/反方论点。

### 4.3 “Agent 自报指标”

- Agent 说自己 Sharpe 2.0 → 不可信；
- 正确：独立复算/门禁。

### 4.4 “无限循环/无限预算”

- Agent 反复研究 → 成本失控；
- 正确：轮次/Token/试验次数预算。

### 4.5 “没有记忆”

- 重复踩坑；
- 正确：决策日志/经验记忆/负结果库。

---

## 5. 协作的五个设计原则

1. **角色边界清晰**：每个 Agent 只做一件事；
2. **结构化输出**：JSON schema，不读自由文本；
3. **证据可追溯**：每条结论有来源/时间；
4. **权限最小化**：只读/提案/任务/审批分离；
5. **可重放**：输入/模型/prompt/输出/结果全记录。

---

## 6. 一个多 Agent 日频流程（示例）

```text
07:30  Data Steward：数据质量检查 → 通过/阻断
08:00  News/Earnings/Macro/Technical：产出 Evidence
08:20  PM Agent：合成 Thesis（含 bull/bear/invalidation）
08:30  Model Service：LGBM/HRF 打分
08:40  组合 Agent：约束/优化 → TargetPosition
08:50  风控 Agent：预检 → RiskVerdict
09:30  执行器：订单切片/下单（LLM 不参与）
15:00  对账
20:00  复盘 Agent：归因 → Lesson
```

---

## 7. 检查清单

- [ ] 每个 Agent 有明确输入/输出/权限？
- [ ] LLM 不能下单/改账本/改限额？
- [ ] 结构化输出 + 校验？
- [ ] 证据可追溯/PIT？
- [ ] 有预算/轮次限制？
- [ ] 有记忆/负结果库？
- [ ] 有独立复算/门禁？
- [ ] 有重放/审计？
- [ ] 有失败降级（fail-closed）？
- [ ] 有人工审批/总开关？

---

## 8. 下一步

- 想看 Prompt/记忆/工具：去 [06_ai_org/03_prompt_memory_tools_eval.md](../17_quant_wiki/032_03_prompt_memory_tools_eval.md)
- 想看数据/因子/模型工厂：去 [06_ai_org/04_data_factor_model_factory.md](../17_quant_wiki/033_04_data_factor_model_factory.md)
- 想看执行/监控：去 [06_ai_org/05_execution_monitoring_compliance.md](../17_quant_wiki/034_05_execution_monitoring_compliance.md)
- 想看论文：去 [09_papers/00_literature_map.md](../17_quant_wiki/047_00_literature_map.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
