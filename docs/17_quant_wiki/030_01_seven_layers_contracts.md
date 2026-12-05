---
title: 06-01 · 七层架构与接口契约
part: 17_quant_wiki
order: 30
desc: 一句话：模块之间只通过契约通信，不互相偷数据、不互相改状态。
origin: ai_quant_fund_know/06_ai_org/01_seven_layers_contracts.md
source: wiki
---
# 06-01 · 七层架构与接口契约

> 一句话：**模块之间只通过契约通信，不互相偷数据、不互相改状态。**
> 这一章给一张七层图、八条铁律、核心 dataclass 契约、一次日频决策的时序、失败模式矩阵。

---

## 1. 七层总图

```text
┌──────────────────────────────────────────────────────────────────┐
│ L7 治理/记忆  Strategy Registry · Decision Log · Lessons · Replay │
├──────────────────────────────────────────────────────────────────┤
│ L6 风控       Hard Rules · Risk Budget · Circuit Breaker · Audit  │
├──────────────────────────────────────────────────────────────────┤
│ L5 执行       Order Builder · Slicer · Broker Adapter · Recon    │
├──────────────────────────────────────────────────────────────────┤
│ L4 组合       Allocator · Constraints · No-Trade Zone · Collision│
├──────────────────────────────────────────────────────────────────┤
│ L3 信号/Agent Signals · Evidence · Thesis · Debate · Regime      │
├──────────────────────────────────────────────────────────────────┤
│ L2 模型       LGBM · MASTER · StockMixer · Kronos · Meta-Learn   │
├──────────────────────────────────────────────────────────────────┤
│ L1 特征/因子  Alpha158 · 380 factors · Event factors · Text      │
├──────────────────────────────────────────────────────────────────┤
│ L0 数据       PIT Store · Events · Prices · Fundamentals · Macro │
└──────────────────────────────────────────────────────────────────┘
```

---

## 2. 八条铁律

1. **L0 只由数据服务写入**；其他层只读。
2. **L1 只消费 L0 的 PIT 视图**；不允许各模块自己拉全市场数据。
3. **L2 只输出分数/概率**，不输出订单。
4. **L3 的 LLM 只输出结构化证据/论点/建议权重**；不输出股数。
5. **L4 的输出是“目标权重”**，不是订单。
6. **L5 的输出是“订单意图”**，必须过 L6。
7. **L6 是唯一可以“一票否决”的层**；LLM 不可修改。
8. **L7 记录一切**；任何层出问题都能重放。

> **跨层直接读写 = 事故的种子。**

---

## 3. 一次日频决策的时序

```text
盘前 08:00
  L0 数据服务：增量同步、PIT 校验、质量报告
  L1 特征：生成当日特征/事件因子
  L3 Agent：新闻/财报/宏观分析师产出 Evidence
       │
盘前 08:30
  L2 模型：打分/排名
  L3 PM Agent：合成 Thesis + 目标权重建议
       │
盘前 09:00
  L4 组合：约束、no-trade zone、collision、目标权重
  L6 风控：硬规则预检（仓位/行业/现金/止损）
       │
开盘 09:30
  L5 执行：订单构造、切片、下单、成交回报
       │
盘中
  L6：熔断监控（纯代码，每 30 分钟）
       │
收盘 15:00
  L5：对账（订单/成交/持仓/现金）
       │
盘后 20:00
  L7：归因、评分、记忆更新、日报
```

**关键**：LLM 在 08:00–09:00 工作，**开盘后不再参与下单**；盘中只有确定性代码。

---

## 4. 核心契约

### 4.1 MarketSnapshot（L0 → L1）

```python
@dataclass(frozen=True)
class MarketSnapshot:
    as_of: datetime
    trade_date: date
    universe: list[str]
    prices: dict[str, Bar]
    features: dict[str, dict[str, float]]
    events: list[Event]
    regime: RegimeState
    data_quality: DataQuality
```

### 4.2 Evidence（L3 分析师 → PM）

```python
@dataclass(frozen=True)
class Evidence:
    evidence_id: str
    as_of: datetime
    source_type: str       # news/announcement/fundamental/technical/macro
    subject: str
    claim: str
    direction: int         # +1/-1/0
    strength: float        # 0..1
    confidence: float      # 0..1
    horizon_days: int
    evidence_span: str     # 原文片段，必须可追溯
    source_url: str
    available_at: datetime
    extractor: str         # rule/llm/model
    version: str
```

**校验**：
- `evidence_span` 必须出现在源文本；
- `available_at <= as_of`；
- `subject` 在 universe/行业表；
- 失败 → 丢弃该条，不阻断整份报告。

### 4.3 Thesis（PM → 组合）

```python
@dataclass(frozen=True)
class Thesis:
    thesis_id: str
    as_of: datetime
    code: str
    action: str            # buy/hold/sell/avoid
    target_weight: float   # 0..cap
    conviction: float      # 0..1
    horizon_days: int
    bull_case: str
    bear_case: str         # 反方论点，必须写
    invalidation: str      # 什么情况下论点失效
    evidence_ids: list[str]
    model_score: float
    risk_notes: list[str]
```

**校验**：
- `target_weight <= 单票上限`；
- `bear_case` 非空；
- `invalidation` 非空；
- `evidence_ids` 至少 1 条（纯量化可例外）。

### 4.4 TargetPosition（组合 → 执行）

```python
@dataclass(frozen=True)
class TargetPosition:
    as_of: datetime
    weights: dict[str, float]
    cash_weight: float
    constraints: dict
    expected_turnover: float
    reason: str
```

### 4.5 OrderIntent（执行 → 风控）

```python
@dataclass(frozen=True)
class OrderIntent:
    order_id: str
    as_of: datetime
    code: str
    side: str              # buy/sell
    quantity: int
    order_type: str        # market/limit
    limit_price: float | None
    target_weight: float
    stop_loss: float | None
    take_profit: float | None
    reason: str
    parent_decision_id: str
```

**校验**：
- 买入必须有 `stop_loss`（股票多头）；
- `quantity` 符合最小单位（100/200 股）；
- 价格在涨跌停范围内；
- `parent_decision_id` 可追溯。

### 4.6 RiskVerdict（风控 → 执行）

```python
@dataclass(frozen=True)
class RiskVerdict:
    order_id: str
    verdict: str           # approve/reject/modify/scale
    approved_quantity: int
    reasons: list[str]
    rule_ids: list[str]
    checked_at: datetime
```

**规则**：
- `reject` → 不下单；
- `modify/scale` → 只能减，不能加；
- 风控超时/异常 → **reject**（fail-closed）。

### 4.7 Fill / Attribution / Lesson

```python
@dataclass(frozen=True)
class Fill:
    order_id: str
    code: str
    side: str
    quantity: int
    price: float
    fee: float
    slippage_bps: float
    filled_at: datetime

@dataclass(frozen=True)
class Attribution:
    date: date
    portfolio_return: float
    market: float
    industry: float
    style: float
    selection: float
    execution: float
    residual: float

@dataclass(frozen=True)
class Lesson:
    lesson_id: str
    scope: str
    trigger: str
    root_cause: str
    evidence: str
    action: str
    created_at: datetime
    expires_at: datetime | None
```

---

## 5. Agent 运行时

### 5.1 角色

| 角色 | 层 | 输入 | 输出 | 能否下单 |
|---|---|---|---|---|
| Data Steward | L0 | 源/质量 | 质量报告、阻断建议 | 否 |
| News Analyst | L3 | 新闻/公告 | `Evidence[]` | 否 |
| Earnings Analyst | L3 | 财报 | `Evidence[]` | 否 |
| Macro Analyst | L3 | 宏观序列 | `RegimeState` + 叙事 | 否 |
| Technical Analyst | L3 | 量价 | `Evidence[]` + 评级 | 否 |
| Factor Librarian | L1/L7 | 因子库/记忆 | 因子候选/退役建议 | 否 |
| PM Agent | L3 | `Evidence[]` + 模型分数 | `Thesis[]` | 否 |
| Risk Manager | L6 | `OrderIntent` | `RiskVerdict` | 否（只否决） |
| Position Reviewer | L6 | 持仓/论点 | HOLD/REDUCE/SELL | 否 |
| Execution Analyst | L5/L7 | 成交/滑点 | 执行报告 | 否 |
| Evening Analyst | L7 | 结果 | `Lesson[]` | 否 |
| Meta Reflector | L7 | 季度记录 | 提案（门控后） | 否 |

### 5.2 一次调用的标准流程

```text
1. 组装输入：只给该角色需要的字段
2. 调用 LLM：结构化输出（JSON schema）
3. 校验：schema + 业务规则（权重上限、证据可追溯）
4. 失败：重试 N 次 → 降级（规则/丢弃）→ 记录
5. 落库：输入快照 + 模型版本 + prompt 版本 + 输出 + 耗时 + token
6. 下游：只读落库结果，不读 LLM 自由文本
```

### 5.3 失败策略（fail-closed）

| 失败 | 动作 |
|---|---|
| News agent 失败 | 当日事件因子缺失 → 只用量化信号；标记 degraded |
| Earnings agent 失败 | 不交易该股票的事件信号 |
| Macro agent 失败 | regime 用规则版 |
| PM agent 失败 | 当日不新增仓位；只执行卖出/止损 |
| Risk Manager 失败 | 所有订单 reject |
| Position Reviewer 失败 | 不主动卖；券商止损仍有效 |
| 数据质量失败 | 停止新开仓；只允许减仓 |

**原则**：失败只移除动作，从不增加动作。

---

## 6. 工具注册表

| 工具 | 层 | 权限 | 说明 |
|---|---|---|---|
| `get_market_snapshot` | L0 | 只读 | PIT 行情/特征 |
| `get_events` | L0 | 只读 | 事件（含 available_at） |
| `get_fundamentals` | L0 | 只读 | 最新可见财报 |
| `get_macro` | L0 | 只读 | 宏观序列 |
| `score_universe` | L2 | 只读 | 模型打分 |
| `get_portfolio` | L4 | 只读 | 持仓/权重 |
| `risk_check` | L6 | 只读 | 预检订单 |
| `submit_order` | L5 | **写** | 只允许执行器调用 |
| `write_memory` | L7 | 写 | 只允许 Afternoon/Evening |
| `replay_decision` | L7 | 只读 | 重放历史 |

**安全规则**：
- LLM 只能调用 `read_only` 工具；
- `submit_order` 不在 LLM tool list（物理隔离）；
- 所有工具调用记录 `actor/args/result/hash`。

---

## 7. 失败模式矩阵

| 故障 | 影响 | 检测 | 自动动作 | 人工动作 |
|---|---|---|---|---|
| 数据源断供 | 信号缺失 | 质量/新鲜度 | 停止新开仓 | 切换源/修 |
| PIT 校验失败 | 回测/实盘不一致 | 哨兵测试 | 停发布 | 修数据 |
| 模型服务挂 | 无分数 | 心跳 | 用上一版/规则 | 重启 |
| LLM API 超时 | 无事件/论点 | 超时/重试 | 降级规则 | 检查配额 |
| LLM schema 失败 | 该条无效 | 校验 | 重试/丢弃 | 调 prompt |
| 风控服务挂 | 无法下单 | 心跳 | **拒绝所有订单** | 修复 |
| 券商 API 挂 | 无法成交 | 回报缺失 | 停止新单；保留止损 | 手动 |
| 订单价格越界 | 拒单 | 预检 | 修正/放弃 | 检查 |
| 当日亏损超限 | 风险 | 熔断 | 清仓/停买 | 复盘 |
| 决策日志写失败 | 无法审计 | 写入异常 | 停止交易 | 修复 |

---

## 8. 部署拓扑与延迟预算

```text
单机/工作站
├─ 调度器（cron/APScheduler）
├─ 数据服务（SQLite/Parquet/qlib bin）
├─ 模型服务（本地 Python）
├─ LLM 网关（API/本地推理）
├─ 组合/风控（纯 Python）
├─ 执行适配器（券商/模拟）
└─ GUI（live_trading_app）
```

| 阶段 | 预算 |
|---|---|
| 数据同步 | 10–30 分钟 |
| 特征/因子 | 5–15 分钟 |
| 模型打分 | 1–5 分钟 |
| LLM 投研 | 10–30 分钟（盘前） |
| 组合/风控 | <1 分钟 |
| 订单构造/下单 | <1 分钟 |
| 盘后归因 | 5–15 分钟 |

**盘中**：只有熔断监控，延迟 <1 分钟；LLM 不参与。

---

## 9. 验收清单

- [ ] 七层之间有明确契约，不跨层读写？
- [ ] LLM 的 tool list 不含 `submit_order`？
- [ ] 风控是唯一否决层，且 fail-closed？
- [ ] 每个决策有 `decision_id` 和输入快照？
- [ ] 每个 LLM 输出有 schema 校验与降级？
- [ ] 数据/特征/模型/prompt/策略/规则都有版本？
- [ ] 有影子模式与回放？
- [ ] 有失败模式矩阵与告警？
- [ ] 有延迟预算与盘中/盘后隔离？
- [ ] 能追溯“为什么买/为什么没买”？

---

## 10. 下一步

- 想看 Agent 角色：去 [06_ai_org/02_agent_roles_multiagent.md](../17_quant_wiki/031_02_agent_roles_multiagent.md)
- 想看 Prompt/记忆/工具：去 [06_ai_org/03_prompt_memory_tools_eval.md](../17_quant_wiki/032_03_prompt_memory_tools_eval.md)
- 想看执行/监控：去 [06_ai_org/05_execution_monitoring_compliance.md](../17_quant_wiki/034_05_execution_monitoring_compliance.md)
- 想看项目设计：去 `ai_invest/ai_trading_agents/design/07_架构_七层系统与接口契约.md`

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
