---
title: 06-04 · 数据工程、特征商店、因子工厂、模型工厂
part: 17_quant_wiki
order: 33
desc: 一句话：基金的规模化能力，不在于“有一个好模型”，而在于“能持续、可审计地生产好数据和好模型”。
origin: ai_quant_fund_know/06_ai_org/04_data_factor_model_factory.md
source: wiki
---
# 06-04 · 数据工程、特征商店、因子工厂、模型工厂

> 一句话：**基金的规模化能力，不在于“有一个好模型”，而在于“能持续、可审计地生产好数据和好模型”。**
> 这一章讲四个工厂：数据、特征、因子、模型。

---

## 1. 数据工厂

### 1.1 数据分层

```text
Raw（原始快照，可重放/审计）
  → Standard（标准化长表/宽表，主键去重）
  → PIT（按 available_at 的时点视图）
  → Feature（特征商店，版本化）
  → Label（标签，版本化）
```

**本项目**：
- `ai_data_miner/raw` → `db/eco_miner.db` → `export/` → `qlib bin`；
- `ai_trading_sim/data/market.db`：A 股 PIT 成分/行业/财务/日线；
- `ai_data_service`：数据供应链 + G0–G8 闸门。

### 1.2 数据契约

每张表/数据集必须有：
- 字段/类型/粒度/主键；
- 时间语义（event/knowledge/available/valid）；
- 来源/许可；
- 质量分；
- 版本/哈希；
- 更新频率/SLA。

### 1.3 质量闸门

| 检查 | 阈值 | 失败动作 |
|---|---|---|
| 完整性 | 缺失率 | 阻断/告警 |
| 准确性 | 异常值/MAD | 告警 |
| 及时性 | 陈旧天数 | 阻断 |
| 一致性 | 跨源对账 | 告警 |
| 唯一性 | 主键重复 | 阻断 |
| PIT | available_at | 阻断 |
| 覆盖度 | universe 覆盖 | 告警 |
| 稳定性 | 分布漂移 | 告警 |

**原则**：闸门不过，宁可停机（fail-safe），不可带病运行。

---

## 2. 特征商店

### 2.1 为什么需要

- 避免重复计算；
- 版本/血缘；
- 训练/推理一致；
- 可回放。

### 2.2 特征定义

```yaml
feature_id: mom_20
version: 1.2
formula: close / close.shift(20) - 1
universe: csi300_pit
frequency: daily
available_at: T close
owner: research
lineage: [price_close]
quality: {coverage: 0.99, missing: 0.01}
```

### 2.3 特征血缘

```text
raw.price → feature.ret_1 → feature.mom_20 → model.lgbm_v3 → signal
```

- 任一环节可追；
- 变更影响可评估；
- 事故可定位。

**本项目**：
- `ai_factors/`：alpha101/gtja191/style/ta/380 因子库；
- `ai_data_service/design/03_特征商店`；
- `doc/design/quant_system/03_特征商店`.

---

## 3. 因子工厂

### 3.1 自动挖掘循环

```text
假设（LLM/人）
  → 表达式/代码（DSL/沙盒）
  → 单因子体检（IC/ICIR/覆盖/相关）
  → 三闸门（经济逻辑/统计/增量）
  → 入库（版本/血缘）
  → 衰减监控
  → 退役
```

### 3.2 论文对照

| 论文 | 方法 | 可用点 | 坑 |
|---|---|---|---|
| AlphaGen (2306.12964) | RL 协同 alpha 挖掘 | 自动搜索 | 过拟合 |
| AlphaGPT (2308.00016) | 人机交互挖掘 | 假设生成 | 人工成本 |
| QuantFactorREINFORCE (2409.05144) | 动态 alpha | 自适应 | 不稳定 |
| RDAgentQ (2505.15155) | LLM+模型协同 | 端到端 | 工程 |
| LLM-MCTS (2505.11122) | 蒙特卡洛树搜索 | 探索 | 计算 |
| AlphaForge (2406.18394) | 组合因子挖掘 | 组合 | 复杂 |
| AlphaAgent (2502.16789) | 抗 alpha 衰减 | 衰减控制 | 需验证 |
| FactorMiner (2602.14670) | 自进化 agent | 自动化 | 治理 |
| AlphaR1 (2512.23515) | LLM 推理筛选 | 可解释 | 样本 |
| GTJA191 | 191 因子库 | 现成 | 只有 14 个过三关 |

### 3.3 三闸门

| 闸门 | 问题 | 门槛 |
|---|---|---|
| 经济逻辑 | 为什么赚钱？ | 一句话 |
| 统计 | IC/ICIR/稳定性 | RankIC≥0.02、ICIR≥0.3、4/5 年同号 |
| 增量 | 与现有因子相关？ | ≤0.7；消融有增量 |

**本项目**：
- `ai_factors/` 有 `FUTURE_RE` 防前视；
- `ai_trading_quant/factor_ic.py`；
- `ai_trading_factors/mf_common/factors.py`；
- 191 因子只有 14 个过三关。

---

## 4. 模型工厂

### 4.1 模型注册

每个模型一张“护照”：

```yaml
model_id: mdl_lgbm_a158_v3
version: 3.1.0
family: lightgbm
features: alpha158 + event_v1
train_window: 2016-2024
valid_window: 2024-2025
test_window: 2025-2026
metrics: {rank_ic: 0.041, icir: 0.52, sharpe: 1.42, mdd: -0.118}
capacity: 300000000
owner: research
artifacts: {path: ..., hash: ...}
status: candidate
```

### 4.2 赛马（Champion/Challenger）

```text
现任 champion
  ←  challenger（同区间/同费用/同执行）
  → 相对评估（Sharpe/MDD/换手/相关性）
  → Shadow（≥20 日）
  → 审批
  → 晋升/回滚
```

**规则**：
- 同口径；
- 多 seed；
- 记录试验；
- 不跳级。

### 4.3 自动重训

```text
监控（IC 衰减/回撤/regime）
  → RetrainProposal
  → 冻结 cutoff/PIT/复权
  → 训练 → walk-forward 评估
  → 与父模型/现任对比
  → Shadow
  → 审批 → 小比例 → 观察 → 正式/降级
```

**坑**：
- 用未来复权；
- 用评估段调参；
- 重训次数不记录（DSR）。

### 4.4 本项目

- `ai_models_discovery`：triage→生成→审计→回测→评级→记忆；
- `ai_model_family`：67 组 ML 回测；
- `ai_model_eval`：577 条目评估；
- `fleet_system`：训练/回测任务调度；
- `portfolio/`：模型卡/准入/分配。

---

## 5. 四个工厂的联动

```text
数据工厂 → 特征商店 → 因子工厂 → 模型工厂
   ↑                                  │
   └────── 归因/衰减/反馈 ←────────────┘
```

**闭环**：
- 归因发现瓶颈；
- 数据/特征/因子/模型改进；
- 回测/评估；
- 上线/退役；
- 记忆。

---

## 6. 检查清单

### 数据

- [ ] 分层（Raw/Standard/PIT/Feature/Label）？
- [ ] 数据契约（字段/时间/许可/版本）？
- [ ] 质量闸门（完整/准确/及时/一致/PIT）？
- [ ] 可重放/血缘？

### 特征/因子

- [ ] 特征版本/血缘？
- [ ] 三闸门（逻辑/统计/增量）？
- [ ] 相关性 ≤0.7？
- [ ] 衰减监控？

### 模型

- [ ] 模型护照（数据/窗口/指标/容量）？
- [ ] 赛马同口径？
- [ ] 多 seed/试验记录？
- [ ] Shadow/审批/回滚？

---

## 7. 下一步

- 想看执行/监控：去 [06_ai_org/05_execution_monitoring_compliance.md](../17_quant_wiki/034_05_execution_monitoring_compliance.md)
- 想看 90 天：去 [06_ai_org/06_ai_worker_and_90days.md](../17_quant_wiki/035_06_ai_worker_and_90days.md)
- 想看项目数据地图：去 [08_project/01_data_model_strategy_assets.md](../17_quant_wiki/044_01_data_model_strategy_assets.md)
- 想看项目设计：去 `ai_invest/doc/design/quant_system/07_因子工厂.md`、`08_模型工厂.md`

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
