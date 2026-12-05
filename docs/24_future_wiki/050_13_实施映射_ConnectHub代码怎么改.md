---
title: 13 · 实施映射：ConnectHub 代码怎么改
part: 24_future_wiki
order: 50
desc: 一句话：不需要重写平台，只需要在结算后面接一条“分池管道”，在前面加三个“入口”。
origin: ai_future/connect_platform_equal/13_实施映射_ConnectHub代码怎么改.md
source: wiki
---
# 13 · 实施映射：ConnectHub 代码怎么改

> **一句话：不需要重写平台，只需要在结算后面接一条“分池管道”，在前面加三个“入口”。**

---

## 1. 现状盘点

ConnectHub 已有 11 个迁移版本、20+ 域，核心能力齐全：

| 能力 | 目录 | 状态 |
|---|---|---|
| 身份/权利/委托 | `src/rights/` `src/agents/` | ✅ |
| Agent 互联/协商 | `src/aip/` | ✅ |
| 注意力/分发 | `src/flow/` | ✅ |
| 交易/托管/结算 | `src/exchange/` | ✅ |
| 数据/训练许可 | `src/data/` | ✅ |
| 治理/审计 | `src/governance/` | ✅ |
| 盈利/归因/分账 | `src/profit/` | ✅ |
| 创作/沙箱 | `src/creation/` `src/sandbox/` | ✅ |
| 账本 | `src/rights/ledger.py` | ✅（哈希链） |

**缺的正是分配层。** 新增 6 个域即可闭环：

```text
src/treasury/   瀑布 + 池子 + 水位 + 对账
src/dividend/   资格 + 权重 + 发放
src/floor/      保底任务队列 + 优先级 + 补差
src/levy/       生产率贡献金 + 梯度费率 + 集中度费
src/capacity/   算力券发放/使用/转让/折现
src/mutual/     收入保险 + 互助池
```

---

## 2. 数据模型（迁移 v12–v15）

### 2.1 v12：treasury

```sql
CREATE TABLE treasury_pools (
  pool_id        TEXT PRIMARY KEY,          -- dp/fp/cp/if/gf
  name           TEXT NOT NULL,
  ratio_bp       INTEGER NOT NULL,          -- 基点，2200 = 22%
  balance_cents  INTEGER NOT NULL DEFAULT 0,
  committed_cents INTEGER NOT NULL DEFAULT 0, -- 下季度承诺
  water_level_bp INTEGER NOT NULL DEFAULT 10000,
  updated_at     TEXT NOT NULL
);

CREATE TABLE treasury_entries (
  entry_id       TEXT PRIMARY KEY,
  ts             TEXT NOT NULL,
  kind           TEXT NOT NULL,             -- pool.in/pool.out/adjust
  pool_id        TEXT NOT NULL,
  amount_cents   INTEGER NOT NULL,          -- 正入负出
  source_type    TEXT NOT NULL,             -- settlement/levy/data/attention/procurement
  source_id      TEXT NOT NULL,
  rule_name      TEXT NOT NULL,
  rule_version   TEXT NOT NULL,
  prev_hash      TEXT,
  hash           TEXT NOT NULL,
  audit_status   TEXT NOT NULL DEFAULT 'pending'
);
CREATE UNIQUE INDEX ux_treasury_source ON treasury_entries(source_type, source_id, pool_id, kind);
CREATE INDEX ix_treasury_pool_ts ON treasury_entries(pool_id, ts);

CREATE TABLE treasury_waterfalls (
  waterfall_id   TEXT PRIMARY KEY,
  settlement_id  TEXT NOT NULL UNIQUE,      -- 幂等键
  gmv_cents      INTEGER NOT NULL,
  direct_cost_cents INTEGER NOT NULL,
  dv_cents       INTEGER NOT NULL,
  ratios_json    TEXT NOT NULL,
  created_at     TEXT NOT NULL
);

CREATE TABLE treasury_reconciliations (
  recon_id       TEXT PRIMARY KEY,
  day            TEXT NOT NULL,
  business_cents INTEGER NOT NULL,
  ledger_cents   INTEGER NOT NULL,
  diff_cents     INTEGER NOT NULL,
  status         TEXT NOT NULL,             -- ok/frozen
  created_at     TEXT NOT NULL
);
```

### 2.2 v13：dividend + capacity

```sql
CREATE TABLE dividend_eligibility (
  user_did       TEXT PRIMARY KEY,
  verified       INTEGER NOT NULL DEFAULT 0,
  need_factor_bp INTEGER NOT NULL DEFAULT 10000,  -- 1.0
  part_factor_bp INTEGER NOT NULL DEFAULT 10000,
  status         TEXT NOT NULL,              -- active/suspended/revoked
  reason         TEXT,
  updated_at     TEXT NOT NULL
);

CREATE TABLE dividend_runs (
  run_id         TEXT PRIMARY KEY,
  period         TEXT NOT NULL,              -- 2026-11
  pool_cents     INTEGER NOT NULL,
  distributed_cents INTEGER NOT NULL,
  recipients     INTEGER NOT NULL,
  coef_bp        INTEGER NOT NULL,           -- 水位系数
  status         TEXT NOT NULL,
  created_at     TEXT NOT NULL
);

CREATE TABLE dividend_payouts (
  payout_id      TEXT PRIMARY KEY,
  run_id         TEXT NOT NULL,
  user_did       TEXT NOT NULL,
  weight_bp      INTEGER NOT NULL,
  amount_cents   INTEGER NOT NULL,
  status         TEXT NOT NULL,              -- pending/paid/failed
  paid_at        TEXT,
  UNIQUE(run_id, user_did)
);

CREATE TABLE capacity_credits (
  credit_id      TEXT PRIMARY KEY,
  user_did       TEXT NOT NULL,
  period         TEXT NOT NULL,
  issued         INTEGER NOT NULL,
  used           INTEGER NOT NULL DEFAULT 0,
  transferred    INTEGER NOT NULL DEFAULT 0,
  cashed_out     INTEGER NOT NULL DEFAULT 0,
  expires_at     TEXT NOT NULL,
  UNIQUE(user_did, period)
);
```

### 2.3 v14：floor + mutual

```sql
CREATE TABLE floor_tasks (
  task_id        TEXT PRIMARY KEY,
  source         TEXT NOT NULL,              -- public/merchant/platform/creator
  title          TEXT NOT NULL,
  description    TEXT,
  market_rate_cents INTEGER NOT NULL,        -- 市场价/小时
  floor_rate_cents  INTEGER NOT NULL,        -- 保底价/小时
  hours          REAL NOT NULL,
  priority       TEXT NOT NULL,              -- P0..P3
  quota          INTEGER NOT NULL,
  status         TEXT NOT NULL,
  created_at     TEXT NOT NULL
);

CREATE TABLE floor_assignments (
  assignment_id  TEXT PRIMARY KEY,
  task_id        TEXT NOT NULL,
  user_did       TEXT NOT NULL,
  assigned_at    TEXT NOT NULL,
  due_at         TEXT NOT NULL,
  status         TEXT NOT NULL,              -- assigned/submitted/accepted/rejected
  proof_json     TEXT,
  subsidy_cents  INTEGER NOT NULL DEFAULT 0,
  UNIQUE(task_id, user_did, assigned_at)
);

CREATE TABLE mutual_policies (
  policy_id      TEXT PRIMARY KEY,
  user_did       TEXT NOT NULL,
  plan           TEXT NOT NULL,
  premium_cents  INTEGER NOT NULL,
  status         TEXT NOT NULL,
  started_at     TEXT NOT NULL,
  UNIQUE(user_did, plan)
);

CREATE TABLE mutual_claims (
  claim_id       TEXT PRIMARY KEY,
  policy_id      TEXT NOT NULL,
  period         TEXT NOT NULL,
  baseline_cents INTEGER NOT NULL,
  actual_cents   INTEGER NOT NULL,
  payout_cents   INTEGER NOT NULL,
  status         TEXT NOT NULL,
  proof_json     TEXT,
  created_at     TEXT NOT NULL
);
```

### 2.4 v15：levy

```sql
CREATE TABLE levy_assessments (
  assessment_id  TEXT PRIMARY KEY,
  subject_did    TEXT NOT NULL,              -- 企业/商家
  kind           TEXT NOT NULL,              -- productivity/concentration
  period         TEXT NOT NULL,
  base_cents     INTEGER NOT NULL,           -- 节省额/头部 GMV
  rate_bp        INTEGER NOT NULL,
  beta_bp        INTEGER NOT NULL DEFAULT 10000,
  amount_cents   INTEGER NOT NULL,
  status         TEXT NOT NULL,
  evidence_json  TEXT,
  created_at     TEXT NOT NULL
);

CREATE TABLE tiered_rates (
  tier_id        TEXT PRIMARY KEY,
  category       TEXT NOT NULL,
  gmv_min_cents  INTEGER NOT NULL,
  gmv_max_cents  INTEGER,
  rate_bp        INTEGER NOT NULL,
  version        TEXT NOT NULL,
  effective_from TEXT NOT NULL
);
```

**要点：**

- 金额一律用 **整数分（cents）**，禁止 float；
- 所有入账表都有 **幂等唯一索引**；
- 规则带 `rule_version`，支持历史重放；
- 哈希链复用 `rights/ledger.py` 的写法。

---

## 3. 核心算法（伪代码）

### 3.1 瀑布

```python
def waterfall(settlement):
    gmv = settlement.gmv_cents
    direct = settlement.direct_cost_cents
    dv = gmv - direct
    if dv <= 0:
        return {"ok": False, "error": "dv <= 0"}

    # I7：保底/工资已在 direct 中优先扣除
    ratios = load_ratios()  # dp .22 fp .13 cp .08 if .07 gf .06 reinvest .40 capital .04
    for pool, ratio in ratios.items():
        amount = round_half_up(dv * ratio)
        credit_pool(pool, amount, source=("settlement", settlement.id),
                    rule=("waterfall", RULE_VERSION))
    return {"ok": True, "dv": dv}
```

### 3.2 红利

```python
def run_dividend(period):
    pool = get_pool("dp")
    coef = water_level_coef(pool)          # 0.5..1.0
    budget = min(pool.balance_cents - reserve(pool), pool.monthly_commit_cents) * coef
    users = eligible_users(period)
    weights = {u: base(u) * need(u) * part(u) for u in users}
    total = sum(weights.values())
    median = median_weight(weights)

    payouts = []
    for u, w in weights.items():
        amt = budget * w / total
        amt = clamp(amt, 0.3 * median_amt, 3 * median_amt)   # I13 防套利
        payouts.append((u, amt))
    payouts = normalize_to_budget(payouts, budget)            # 再平衡，确保不超发
    persist(run=period, payouts=payouts, coef=coef)
```

### 3.3 保底补差

```python
def settle_floor(assignment):
    task = load_task(assignment.task_id)
    hours = actual_hours(assignment)
    market = task.market_rate_cents * hours
    floor = task.floor_rate_cents * hours
    subsidy = max(0, floor - market)
    subsidy = min(subsidy, monthly_cap(assignment.user_did) - used_subsidy(...))
    # I14：必须有可验证交付
    if not assignment.proof_json or not qc_pass(assignment):
        return {"ok": False, "error": "delivery proof required"}
    return {"ok": True, "market": market, "subsidy": subsidy}
```

### 3.4 贡献金

```python
def assess_productivity_levy(subject, period):
    saved = max(0, subject.labor_cost_base_cents - subject.labor_cost_actual_cents)
    if saved < 100_000_000:           # ¥100 万豁免（单位：分）
        return {"ok": True, "amount": 0, "reason": "exempt"}
    alpha = progressive_alpha(saved)  # 3%/6%/8%
    beta = 0.7 if subject.no_layoff_pledge else 1.0
    amount = saved * alpha * beta
    amount = min(amount, saved * 0.10)  # 上限 10%
    return {"ok": True, "amount": amount}
```

---

## 4. 接入点：只改 5 个地方

| # | 位置 | 改什么 | 风险 |
|---|---|---|---|
| 1 | `exchange_accept` 成功后 | 发 `settle.done` 事件 → `treasury.waterfall` | 幂等 |
| 2 | `cp_settle` 成功后 | 同上，带 `campaign_id` | 重复结算 |
| 3 | `content_license_set` | 数据分红 → `treasury.credit(dp, data)` | 许可撤回 |
| 4 | `cp_track_event` | 注意力分红 → `dividend.attention` | 刷量 |
| 5 | `gov_proposal_create` | 参数提案 → `treasury.param` | 越权 |

**原则：** 不改现有业务逻辑，只在“结算完成”后挂一个**幂等消费者**。

---

## 5. CLI 新增命令（约 28 条）

```text
# 池子/瀑布
treasury_status {}                          # 各池余额/水位
treasury_waterfall {"settlementId":"stl_..."}
treasury_entries {"pool":"dp","limit":50}
treasury_export {"from":"2026-11-01","to":"2026-11-30"}
treasury_reconcile {"day":"2026-11-28"}

# 红利
dividend_enroll {"user":"did:...","needFactor":1.6}
dividend_run {"period":"2026-11"}
dividend_payouts {"runId":"dr_..."}
dividend_my {"user":"did:..."}

# 算力券
capacity_issue {"user":"did:...","period":"2026-11"}
capacity_use {"user":"did:...","amount":200,"purpose":"video"}
capacity_transfer {"from":"did:...","to":"did:...","amount":100}
capacity_cashout {"user":"did:...","amount":100}

# 保底
floor_task_create {"source":"public","title":"...","marketRate":14,"floorRate":22,"hours":2,"priority":"P1","quota":50}
floor_enroll {"user":"did:...","priority":"P1"}
floor_assign {"taskId":"flt_...","user":"did:..."}
floor_submit {"assignmentId":"fla_...","proof":{...}}
floor_settle {"assignmentId":"fla_..."}
floor_quota {}

# 互助
mutual_enroll {"user":"did:...","plan":"income"}
mutual_claim {"policyId":"mp_...","period":"2026-11","proof":{...}}
mutual_pool {}

# 贡献金/费率
levy_assess {"subject":"did:...","period":"2026-11","laborBase":8000000,"laborActual":0,"noLayoff":true}
levy_list {"period":"2026-11"}
rate_tier_set {"category":"tea","gmvMin":0,"gmvMax":5000000,"rate":150}
rate_effective {"merchant":"cpm_...","monthGmv":300000}

# 治理
gov_param_propose {"key":"dp_ratio","value":0.22,"reason":"..."}
gov_budget_approve {"proposalId":"gov_...","amount":50000}
```

**约定：** 全部返回 `{ok, ...}`；错误带 `error`；金额用元（内部转分）；日期用 ISO。

---

## 6. REST 路由（与现有风格一致）

```text
GET  /treasury/v1/status
GET  /treasury/v1/entries?pool=dp
POST /treasury/v1/waterfall
POST /treasury/v1/reconcile

POST /dividend/v1/enroll
POST /dividend/v1/run
GET  /dividend/v1/payouts/{runId}
GET  /dividend/v1/me

POST /capacity/v1/issue
POST /capacity/v1/use
POST /capacity/v1/transfer
POST /capacity/v1/cashout

POST /floor/v1/tasks
POST /floor/v1/enroll
POST /floor/v1/assign
POST /floor/v1/submit
POST /floor/v1/settle
GET  /floor/v1/quota

POST /mutual/v1/enroll
POST /mutual/v1/claim
GET  /mutual/v1/pool

POST /levy/v1/assess
GET  /levy/v1/list
POST /rate/v1/tier
GET  /rate/v1/effective

POST /gov/v1/param
POST /gov/v1/budget
```

**鉴权：** 复用现有 Bearer token；`/treasury/*` 写操作需 `admin` 或 `council` 角色；个人接口只能读自己。

---

## 7. 配置（新增 3 份 YAML）

### 7.1 `config/treasury.yaml`

```yaml
version: v1.0
ratios:
  reinvest: 0.40
  dp: 0.22
  fp: 0.13
  cp: 0.08
  if: 0.07
  gf: 0.06
  capital: 0.04
water_level:
  healthy: 2.0
  warn: 1.0
  critical: 0.5
coef:
  healthy: 1.0
  warn: 0.9
  critical: 0.7
  emergency: 0.5
reserve_quarters: 1
```

### 7.2 `config/dividend.yaml`

```yaml
need_factors:
  default: 1.0
  low_income: 1.6
  disability: 1.8
  caregiving: 1.5
  unemployed_6m: 1.4
  high_income: 0.5
part_factors:
  active_delivery: 1.2
  login_only: 1.0
  inactive_6m: 0.8
caps:
  per_user_multiple_of_median: 3.0
  floor_multiple_of_median: 0.3
```

### 7.3 `config/floor.yaml`

```yaml
wage:
  multiplier_over_minimum: 1.1
  monthly_hours_cap: 80
  continuous_months_cap: 12
priority:
  P0: {groups: [unemployed_6m, disability, dibao], max_months: 6}
  P1: {groups: [income_drop_30, single_parent, caregiving], max_months: 6}
  P2: {groups: [new_user, reskilling], max_months: 3}
quota:
  max_participants_ratio: 0.05
qc:
  reject_rate_threshold: 0.15
```

---

## 8. 测试矩阵（必须全绿）

| 测试 | 断言 | 对应不变量 |
|---|---|---|
| `test_waterfall_ratios` | 七项比例和 = 100%，分池精确到分 | I1 |
| `test_waterfall_idempotent` | 同一 settlement 重复调用只入账一次 | I6 |
| `test_rent_ratio_cap` | 任意订单租金率 ≤ 15% | I2 |
| `test_no_bid_in_ranking` | 排序输入无 bid 字段 | I3 |
| `test_approval_required` | 无审批卡的高风险动作 403 | I4 |
| `test_pool_purpose_whitelist` | marketing 出账被拒 | I5 |
| `test_reconcile_freeze` | 差异 > 0.01% 冻结出账 | I6 |
| `test_settle_order` | 逆序抛错 | I7 |
| `test_hhi_trigger` | HHI > 2500 触发多样性排序 | I8 |
| `test_agent_loyalty` | 平台自营偏好被审计标记 | I9 |
| `test_receipt_required` | 推荐/拒单无原因 → 校验失败 | I10 |
| `test_dispute_sla` | 72h 未响应自动升级 | I11 |
| `test_separation_of_powers` | 同一人兼任两权 → 拒绝 | I12 |
| `test_no_over_issue` | 发放 > 池子余额 → 拒绝 | I13 |
| `test_proof_required` | 无交付凭证不计收益 | I14 |
| `test_export_completeness` | 导出字段覆盖率 ≥ 90% | I15 |
| `test_dividend_weights` | 权重和发放额一致，上限生效 | — |
| `test_floor_subsidy_cap` | 补差不超过月上限 | — |
| `test_levy_exempt` | 节省 < ¥100 万免收 | — |
| `test_replay_ledger` | 历史重放余额一致 | — |

**目标：新增 ≥ 45 个用例，整体 ≥ 175 passed。**

---

## 9. 六周冲刺计划

| 周 | 交付 | 验收 |
|---|---|---|
| W1 | v12 迁移 + treasury 骨架 + 瀑布 | `test_waterfall_*` 绿 |
| W2 | 池子/水位/对账 + CLI + REST | `treasury_status` 可查 |
| W3 | v13 + 红利计算/发放 + 账本 | 100 个测试用户能算对 |
| W4 | 算力券 + 保底任务队列 | 50 个任务跑通 |
| W5 | v14 互助 + v15 贡献金/梯度费率 | 保险/费率算例通过 |
| W6 | 端到端 + 压测 + 文档 | `run_circulation_loop` 一键跑通 |

**新增一键闭环：**

```bash
python connect_cli.py run_circulation_loop
# 商家下单 → 结算 → 瀑布 → 红利 → 保底 → 算力券 → 保险 → 账本 → 循环率
```

---

## 10. 工程红线

| 红线 | 原因 |
|---|---|
| 金额禁用 float | 精度丢失，对账必炸 |
| 所有写操作幂等 | 事件会重投 |
| 池子出账双人复核 | 防挪用 |
| 规则版本化 | 可重放/可审计 |
| 个人数据最小化 | 合规 |
| 日志不含密钥/身份证 | 安全 |
| 时区统一 UTC 存储、本地展示 | 跨 Hub |
| 删除即软删 + 审计 | 可追溯 |

---

## 11. 与现有测试的兼容

- 不改现有表结构，只新增；
- 不改现有命令返回格式，只新增字段；
- 新域默认关闭（`TREASURY_ENABLED=false`），灰度开启；
- 迁移向下兼容：v11 数据库可直接升到 v15；
- 所有新表都有 `created_at`，便于清理/归档。

---

## 12. 本篇结论

> 这套系统不需要“重写”，需要“接线”。
>
> 结算已经有，账本已经有，治理已经有；缺的是：
> **一条瀑布、三个入口（红利/算力/保底）、一个开关（熔断）。**
>
> 工程上最难的不是算法，是**幂等、精度、对账、权限**这四件“无聊的事”。

---

> 下一篇：[14_质疑与回答](../24_future_wiki/051_14_质疑与回答_二十个尖锐问题.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
