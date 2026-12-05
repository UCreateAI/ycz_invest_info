---
title: 19 · 与 aiinvest 系统的映射
part: 18_fund_life
order: 20
desc: 这一篇讲书里的每个动作，对应仓库里的哪段代码；哪些已有、哪些还缺。
origin: ai_quant_fund_lifetime/19_与ai_invest系统的映射.md
source: wiki
---
# 19 · 与 ai_invest 系统的映射

> 这一篇讲**书里的每个动作，对应仓库里的哪段代码；哪些已有、哪些还缺**。
> 目的：让手册能"落地"，而不是停留在 PPT。

---

## 1. 一张能力矩阵

| 基金环节 | 仓库位置 | 状态 | 缺口 |
|---|---|---|---|
| 数据接入/清洗 | `ai_trading_data/atd/`、`ai_data_miner/` | ✅ 强 | 分钟/tick 覆盖、双源校验 |
| 数据治理/血缘 | `engine/{lineage,quality,data_certificate,data_audit}.py` | ✅ 中上 | SLA 看板 |
| PIT/复权/成分 | `engine/{pit,adjustment,membership,global_membership}.py` | ✅ 强 | 更长官方历史 |
| 因子库 | `ai_trading/ai_factors/`、`ai_trading_quant/` | ✅ 强 | 因子平台化/衰减监控 |
| 模型训练/注册 | `engine/{model_registry,model_card,training,inference}.py`、`ai_trading/ai_model/` | ✅ 强 | 实验管理/一键复现 |
| 回测 | `ai_trading_quant/`、`engine/{simulator,matching,intraday,l3}.py` | 🟡 强但碎片 | **统一核心引擎** |
| 组合优化 | `ai_trading/ai_model_trading_method/` | 🟡 研究可用 | **生产级优化器** |
| 风控限额 | `engine/{risk,pre_trade_risk}.py`、`org_charter.py` | ✅ 核心 | Barra/压力测试 |
| 风险归因 | `engine/{attribution,factor_attribution,attribution_risk}.py` | ✅ 中上 | 风险模型 |
| 执行/OMS/TCA | `ai_trading_ops/{oms,tca,reconcile}.py`、`engine/{orders,lifecycle}.py` | 🟡 最小可用 | 算法单/真实券商 |
| 模拟盘/影子 | `ai_trading_sim/{engine,ui,ui/desktop}`、`engine/shadow.py` | ✅ 强 | 真实行情接入 |
| 实盘 | `ai_trading/live_trading_app/`、`engine/broker_gateway.py`（Mock） | 🔴 半自动 | **真实券商网关** |
| 评估/准入 | `engine/{statistics,multiple_testing,evaluation}.py`、`ai_trading_ops/{trials,holdout}.py` | ✅ 强 | 真正启用 holdout |
| 组织/治理 | `engine/aqo*.py`、`design/ai_quant_org/` | ✅ 框架 | UI/审批中心 |
| 报告 | `engine/{report,report_html,report_compare}.py` | ✅ 强 | 投资人版模板 |
| **基金会计/份额** | `ai_fund_ops/{ledger,valuation,transfer_agent}.py` | 🟡 骨架 | 总账/估值/TA 已可跑，缺托管对账/多份额类别 |
| **费用计提** | `ai_fund_ops/fees.py` | 🟡 骨架 | 管理费/托管费/业绩报酬/高水位已实现 |
| **合规/适当性** | `ai_trading_projects/quant_bridge_mvp/app/compliance.py` | 🔴 原型 | **KYC/AML/双录** |
| **披露/投资者门户** | `quant_bridge_mvp/` | 🔴 弱 | **月报/季报/门户** |
| **生产调度/监控** | `atd/scheduler.py`、`agent_scheduler.py`、`alerts.py` | 🟡 部分 | **交易日 DAG + 监控** |
| **容量/冲击模型** | — | ❌ 缺 | **容量曲线** |
| 募资/IR | `ai_trading_projects/design/`、`quant_bridge_mvp/` | 🟡 设计+原型 | 生产化 |

---

## 2. 按生命周期的映射

### 2.1 创立（第 01 章）

| 动作 | 仓库支持 |
|---|---|
| 团队/组织设计 | `design/ai_quant_org/02_量化组织模型与生命周期.md` |
| 产品条款/合规 | `ai_trading_projects/design/08_合规风控与安全.md` |
| 主体/系统架构 | `ai_trading_sim/design/02_总体架构与技术选型.md` |

### 2.2 研究（第 03 章）

| 动作 | 仓库支持 |
|---|---|
| 因子库 | `ai_trading/ai_factors/`（Alpha101/GTJA191/style/ta） |
| 因子评估 | `ai_factors/eval_ic.py`、`ai_trading_quant/factor_ic.py` |
| 模型训练 | `ai_trading/ai_model/`、`engine/training.py` |
| 模型注册/卡片 | `engine/model_registry.py`、`model_card.py` |
| 试验账本 | `ai_trading_ops/trials.py` |
| Agent 研究 | `design/ai_quant_org/05_研究进化与模型策略闭环.md` |

### 2.3 回测（第 04 章）

| 动作 | 仓库支持 |
|---|---|
| PIT/复权 | `engine/pit.py`、`adjustment.py` |
| 撮合 | `engine/matching.py`、`intraday.py`、`l3.py` |
| 回测驱动 | `ai_trading_quant/run_quant_strategies.py`、`engine/simulator.py` |
| 统计检验 | `engine/statistics.py`、`multiple_testing.py` |
| holdout | `ai_trading_ops/holdout.py` |
| 对账/TCA | `ai_trading_ops/reconcile.py`、`tca.py` |

### 2.4 实盘（第 05、07 章）

| 动作 | 仓库支持 |
|---|---|
| 模拟盘 | `ai_trading_sim/ui/`（12 面板）、`engine/simulator.py` |
| 影子交易 | `engine/shadow.py`、`realtime.py` |
| 订单/生命周期 | `engine/orders.py`、`lifecycle.py` |
| 券商通道 | `engine/channels.py`、`broker_gateway.py`（Mock，需接真实） |
| OMS | `ai_trading_ops/oms.py` |
| 实盘半自动 | `ai_trading/live_trading_app/` |

### 2.5 风控（第 08 章）

| 动作 | 仓库支持 |
|---|---|
| 限额 | `engine/risk.py`、`pre_trade_risk.py` |
| 风险偏好 | `engine/org_charter.py` |
| 暴露 | `engine/factor_model.py`（轻量） |
| 风险归因 | `engine/attribution_risk.py` |
| 风险预算 | `engine/capital_alloc.py` |
| 熔断 | `engine/kill_switch.py`、`live_gate.py` |
| 对账 | `ai_trading_ops/reconcile.py`、`engine/reconcile.py` |

### 2.6 资金/仓位（第 09、10 章）

| 动作 | 仓库支持 |
|---|---|
| 账户/NAV | `engine/account.py`、`multi_asset.py` |
| 费用 | `engine/fees.py` |
| 汇率/交收 | `engine/fx.py`、`settlement.py` |
| 组合约束 | `engine/portfolio_policy.py` |
| 再平衡 | `engine/rebalance.py` |
| 仓位方法 | `ai_trading/ai_model_trading_method/` |

### 2.7 运营/合规（第 13 章）

| 动作 | 仓库支持 |
|---|---|
| 合规原型 | `quant_bridge_mvp/app/compliance.py` |
| 审计/留痕 | `engine/aqo_store.py`（哈希链）、`lineage.py` |
| 报告 | `engine/report.py`、`report_html.py` |
| **会计/份额/费用** | 🟡 `ai_fund_ops/` 骨架已落地（记账/估值/TA/费用/日终/批量/对账/SQLite/月报，83 个测试） |

### 2.8 闭环/指标（第 14、17 章）

| 动作 | 仓库支持 |
|---|---|
| 指标 | `engine/metrics.py` |
| 归因 | `engine/attribution*.py` |
| 评分卡 | `engine/scorecard.py` |
| 组织闭环 | `engine/org_loop.py`、`league.py` |
| 报告 | `engine/report*.py` |

---

## 3. 还需要新建/补齐的系统

| 系统 | 目录 | 状态 | 最小功能 |
|---|---|---|---|
| 基金会计/总账 | `ai_invest/ai_fund_ops/` | 🟡 骨架 | 复式记账、科目、试算平衡 |
| 估值/净值 | `ai_invest/ai_fund_ops/valuation.py` | 🟡 骨架 | 持仓估值、NAV、单位净值 |
| 份额登记（TA） | `ai_invest/ai_fund_ops/transfer_agent.py` | 🟡 骨架 | 申赎、分红、转让、锁定期 |
| 费用计提 | `ai_invest/ai_fund_ops/fees.py` | 🟡 骨架 | 管理费/托管费/业绩报酬/高水位 |
| 日终结算 | `ai_invest/ai_fund_ops/daily_close.py` | 🟡 骨架 | 估值→费用→净值→分录 |
| 批量日终 | `ai_invest/ai_fund_ops/batch.py` | 🟡 骨架 | 逐日滚动/累计费用/高水位 |
| 托管对账 | `ai_invest/ai_fund_ops/reconcile.py` | 🟡 骨架 | 逐字段/逐持仓差异 |
| 托管文件导入 | `ai_invest/ai_fund_ops/custodian.py` | 🟡 骨架 | CSV 汇总/持仓 + 字段别名 |
| 持久化 | `ai_invest/ai_fund_ops/sqlite_store.py` | 🟡 骨架 | SQLite 分录/份额/文档 |
| 月报/季报 | `ai_invest/ai_fund_ops/monthly_report.py` | 🟡 骨架 | 收益/波动/回撤/归因模板 |
| 合规中台 | `ai_invest/ai_compliance/` | ❌ 待建 | KYC/适当性/AML/投资限制 |
| 实盘执行 | `ai_invest/ai_execution/` | ❌ 待建 | 券商适配器/算法单/冲击 |
| 风险中台 | `ai_invest/ai_risk_center/` | ❌ 待建 | Barra/协方差/压力测试 |
| 调度监控 | `ai_invest/ai_platform_ops/` | ❌ 待建 | 交易日 DAG/告警 |
| 实验管理 | `ai_invest/ai_platform_ops/` | ❌ 待建 | 数据版本/复现/模型仓库 |

> `ai_fund_ops` 是**口径正确的骨架**，不是生产级系统；边界见其 README 第 7 节。
> 详细缺口分析见本书 README 与 `ai_invest/ai_trading_doc/11_薄弱点诊断与改进路线图.md`。

---

## 4. 一条最小可运行链路（命令级）

```powershell
# 1. 环境
cd ai_invest\ai_trading_sim
$env:PYTHONIOENCODING='utf-8'

# 2. 单模型日线模拟
python -m engine.cli simulate --input sim.json --out result.json --md result.md

# 3. 多模型基金模拟（含项目/分支）
python -m engine.cli fund-run --input fund.json --root projects/demo --out out.json

# 4. CN 日线闭环（同步→审计→模拟→归因→报告）
python -m engine.cli cn-loop --input cn.json --out cn_result.json

# 5. P0 自检（holdout/trials/OMS/对账/TCA）
cd ..\ai_trading_ops
python run_p0.py --sid mf_blend --account 1000000
```

**说明**：具体参数以各目录 README 为准；`sim.json`/`fund.json`/`cn.json` 需要按 schema 填写。

---

## 5. 从"模拟"到"真实基金"还差什么

```text
模拟盘（已有）
  │
  ├─ 真实券商网关（缺）
  ├─ 基金会计/TA（🟡 骨架已落地 ai_fund_ops）
  ├─ 合规/适当性（原型）
  ├─ 容量/冲击模型（缺）
  ├─ 生产调度/监控（部分）
  └─ 投资人披露/门户（弱）
  ▼
真实基金（目标）
```

**优先级**（与第 18 章一致）：

| 优先级 | 系统 |
|---|---|
| P0 | 统一回测引擎、holdout、真实券商、前置风控、容量模型 |
| P1 | 基金会计/TA/费用、合规/AML、Barra/压力测试、生产调度 |
| P2 | 投资者门户、税务、异常交易监控、灾备 |

---

## 6. 一页纸总结

```text
ai_invest 已有的：
  数据 + PIT + 因子 + 模型 + 回测 + 模拟 + 归因 + 组织

ai_invest 还缺的：
  基金后台（会计/份额/费用）
  + 合规中台（KYC/适当性/AML）
  + 真实执行（券商/算法单/冲击）
  + 风险中台（Barra/压力测试）
  + 生产运维（调度/监控/灾备）
```

> **把"研究平台"变成"基金"，差的不是策略，是后台、合规和执行。**

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
