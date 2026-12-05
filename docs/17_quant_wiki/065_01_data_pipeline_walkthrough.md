---
title: 12-01 · 数据管线实战：market.db、PIT 与数据证书
part: 17_quant_wiki
order: 65
desc: 这一章从代码层讲清：A 股数据怎么存、PIT 怎么保证、质量怎么审计、怎么拿到策略里用。
origin: ai_quant_fund_know/12_bottomup/01_data_pipeline_walkthrough.md
source: wiki
---
# 12-01 · 数据管线实战：market.db、PIT 与数据证书

> 这一章从代码层讲清：**A 股数据怎么存、PIT 怎么保证、质量怎么审计、怎么拿到策略里用。**
> 目标：你能独立查数、验数、复现一条数据链。

---

## 1. market.db 的表结构

`ai_invest/ai_trading_sim/data/market.db` 是 A 股 PIT 核心库。

### 1.1 `instrument`（标的）

```sql
CREATE TABLE instrument (
  code TEXT PRIMARY KEY,
  name TEXT,
  exchange TEXT,
  asset_class TEXT,
  currency TEXT,
  list_date TEXT,
  delist_date TEXT,
  is_active INTEGER,
  source TEXT,
  quality TEXT,
  updated_at TEXT
);
```

**用途**：股票/ETF/指数/期货的元数据；`list_date/delist_date` 用于生存期过滤。

### 1.2 `index_member`（PIT 成分）

```sql
CREATE TABLE index_member (
  universe_id TEXT,   -- e.g. csi300_pit
  code TEXT,
  start_date TEXT,
  end_date TEXT,
  weight REAL,
  source TEXT,
  quality TEXT,
  PRIMARY KEY (universe_id, code, start_date)
);
```

**用途**：逐日成分；`start_date <= as_of <= end_date`；调出/退市可见。

### 1.3 `industry_member`（PIT 行业）

```sql
CREATE TABLE industry_member (
  code TEXT, standard TEXT, level1 TEXT, level2 TEXT, level3 TEXT,
  industry_code TEXT, start_date TEXT, end_date TEXT, source TEXT, quality TEXT,
  PRIMARY KEY (code, standard, start_date)
);
```

### 1.4 `fundamental`（PIT 财务）

```sql
CREATE TABLE fundamental (
  code TEXT, report_date TEXT, publish_date TEXT,
  year INTEGER, quarter INTEGER,
  eps REAL, bps REAL, roe REAL, ni_yoy REAL, rev_yoy REAL,
  gross_margin REAL, debt REAL, ni REAL, revenue REAL,
  net_asset REAL, total_asset REAL, source TEXT,
  PRIMARY KEY (code, report_date, publish_date)
);
```

**关键**：`publish_date` 是可得时间；查询用 `publish_date <= as_of`，不是 `report_date`。

### 1.5 `daily_bar`（行情）

```sql
CREATE TABLE daily_bar (
  code TEXT, date TEXT,
  open REAL, high REAL, low REAL, close REAL,
  volume REAL, amount REAL, factor REAL,
  PRIMARY KEY (code, date)
);
```

- `factor` 是复权因子；
- 复权价 = 原始价 × factor（口径以项目为准）；
- `amount` 成交额，用于流动性/ADV。

---

## 2. PIT 引擎（`engine/pit.py`）

### 2.1 核心对象

| 对象 | 作用 |
|---|---|
| `PitContext` | 决策时点/数据截止 |
| `ViewProof` | 数据视图证明（cutoff/manifest_hash） |
| `ModelProof` | 模型版本/训练截止 |
| `UniverseProof` | 成分证明 |
| `PriceProof` | 价格证明 |
| `FeeProof` | 费用证明 |
| `AccessProof` | 访问控制 |
| `RiskProof` | 风控证明 |
| `OrderProof` | 订单证明 |
| `PitAttestation` | 证明汇总 |
| `PitVerifier` | 校验器 |

### 2.2 校验逻辑（简化）

```python
ctx = PitContext(as_of=..., decision_ts=..., view=..., model=..., universe=...)
checks = PitVerifier().run_checks(ctx)
if not all(c.ok for c in checks):
    raise PitDenied(attestation)
```

**规则**：
- `decision_ts <= as_of`；
- `view.cutoff <= as_of`；
- `model.train_end <= as_of`；
- 成分/价格/费用/订单都有证明；
- 失败 → `PitDenied`（fail-closed）。

---

## 3. 数据审计与证书

| 模块 | 作用 |
|---|---|
| `engine/data_audit.py` | 数据质量审计 |
| `engine/data_certificate.py` | 数据证书（签名/哈希） |
| `engine/quality.py` | 质量评分 |
| `engine/lineage.py` | 血缘 |
| `engine/data_source.py` | 数据源 |

**原则**：无证书的数据不得进入正式模型。

---

## 4. 查数示例

### 4.1 某日成分

```python
import sqlite3
con = sqlite3.connect(r"ai_invest/ai_trading_sim/data/market.db")
rows = con.execute("""
  SELECT code, weight FROM index_member
  WHERE universe_id='csi300_pit' AND start_date <= ? AND end_date >= ?
  ORDER BY code
""", ("2026-10-23","2026-10-23")).fetchall()
```

### 4.2 PIT 财务

```sql
SELECT code, report_date, publish_date, roe, ni_yoy
FROM fundamental
WHERE publish_date <= '2026-10-23'
  AND report_date <= '2026-10-23'
ORDER BY code, publish_date DESC;
```

**注意**：同一 `report_date` 可能有多个 `publish_date`（修订/快报/正式）；取 as_of 前最新。

### 4.3 行情 + 复权

```sql
SELECT code, date, close, factor, close*factor AS adj_close, amount
FROM daily_bar
WHERE code='sh600000' AND date BETWEEN '2025-01-01' AND '2026-10-23'
ORDER BY date;
```

---

## 5. 数据质量检查

| 检查 | 方法 | 失败 |
|---|---|---|
| 覆盖 | 每日股票数/成分数 | 缺失→告警 |
| 缺失 | null/0 比例 | 高→阻断 |
| 异常 | MAD z-score | 极端→核查 |
| 陈旧 | 最新日期 | 过期→阻断 |
| 一致 | 跨源对账 | 不一致→告警 |
| PIT | `available_at` | 未来→阻断 |
| 复权 | 价格断裂 | >50%→剔除 |
| 生存 | 退市/停牌 | 标记 |

---

## 6. 数据管线命令

```powershell
# 全球数据
cd ai_invest\ai_data_miner
python -m miner.cli status
python -m miner.cli quality
python -m miner.cli export --all --qlib

# A 股 PIT（按项目 README）
cd ai_invest\ai_trading_sim
python -m engine.cli --help
```

---

## 7. 常见坑

| 坑 | 现象 | 修正 |
|---|---|---|
| 用 report_date 而非 publish_date | 前视 | PIT |
| 用今天成分回测 | 幸存者 | index_member |
| 复权口径混用 | 收益错 | 统一 factor |
| 停牌/退市 | 无价 | fwd-fill/剔除 |
| 财务修订 | 多版本 | as_of 取最新 |
| 数据版本不明 | 不可复现 | 证书/哈希 |

---

## 8. 检查清单

- [ ] 表/字段清楚？
- [ ] PIT 用 publish/available？
- [ ] 成分/行业 PIT？
- [ ] 复权口径统一？
- [ ] 质量审计通过？
- [ ] 数据证书/血缘？
- [ ] 可复现？
- [ ] 失败阻断？

---

## 9. 下一步

- 因子研究：去 [12_bottomup/02_factor_research_walkthrough.md](../17_quant_wiki/066_02_factor_research_walkthrough.md)
- 模型训练：去 [12_bottomup/03_model_training_walkthrough.md](../17_quant_wiki/067_03_model_training_walkthrough.md)
- 回测引擎：去 [12_bottomup/04_backtest_engine_walkthrough.md](../17_quant_wiki/068_04_backtest_engine_walkthrough.md)
- 数据资产：去 [08_project/01_data_model_strategy_assets.md](../17_quant_wiki/044_01_data_model_strategy_assets.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
