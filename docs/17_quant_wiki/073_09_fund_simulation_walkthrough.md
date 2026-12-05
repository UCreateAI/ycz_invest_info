---
title: 12-09 · 基金模拟实战：组织、多模型、资本分配与赛季
part: 17_quant_wiki
order: 73
desc: 这一章从代码层讲：怎么把多个模型/组织放进一个模拟基金，跑赛季、排名、配资、淘汰。
origin: ai_quant_fund_know/12_bottomup/09_fund_simulation_walkthrough.md
source: wiki
---
# 12-09 · 基金模拟实战：组织、多模型、资本分配与赛季

> 这一章从代码层讲：**怎么把多个模型/组织放进一个模拟基金，跑赛季、排名、配资、淘汰。**
> 目标：你知道“AI 量化组织”在代码里怎么落地。

---

## 1. 模拟基金模块

| 模块 | 文件 | 作用 |
|---|---|---|
| 组织 | `engine/org.py` | 组织/章程/标的/风格 |
| 组织模拟 | `engine/org_sim.py` | 多组织运营 |
| 组织循环 | `engine/org_loop.py` | 日/周/季循环 |
| 多模型 | `engine/multi_model.py` | 多模型子账户/NAV |
| 资本分配 | `engine/capital_alloc.py` | 配资/再分配 |
| 赛季 | `engine/league.py` | 排名/晋级/淘汰 |
| 评估 | `engine/evaluation.py` | 门禁/评分 |
| 多模型测试 | `engine/multiple_testing.py` | BH/SPA/MCS |

---

## 2. 组织模型

### 2.1 组织

```python
from engine.org import Organization

org = Organization(
    org_id="org_A",
    name="低波价值",
    charter={...},
    capital=2_500_000,
    universe="csi300_pit",
    style="low_vol_value",
    risk_limits={...},
)
```

### 2.2 章程（Charter）

- 目标/基准；
- 标的域；
- 风格；
- 风险限额；
- 员工编制；
- 考核口径；
- 禁止事项。

### 2.3 员工

```python
from engine.employee import Employee

emp = Employee(
    emp_id="emp_research_01",
    role="research",
    permissions=["observe","propose"],
    budget={...},
    license="research",
)
```

---

## 3. 多模型基金

```python
from engine.multi_model import MultiModelFund

fund = MultiModelFund(capital=10_000_000)
fund.add_model("mdl_lgbm", weight=0.4)
fund.add_model("mdl_tsmom", weight=0.3)
fund.add_model("mdl_bond", weight=0.3)
nav = fund.step(date, returns={...})
```

**能力**：
- 多模型子账户；
- 权重/再平衡；
- 费用；
- NAV；
- 归因。

---

## 4. 资本分配

### 4.1 规则

```text
A 级 ≤40%、B 级 ≤25%、C 级 0%
风险平价/逆波动率
熔断/回撤
```

### 4.2 代码（示意）

```python
from engine.capital_alloc import allocate

weights = allocate(
    models=[
        {"id":"a","grade":"B","vol":0.12},
        {"id":"b","grade":"A","vol":0.08},
    ],
    total=1.0,
    caps={"A":0.40,"B":0.25,"C":0.0},
)
```

---

## 5. 赛季/排名

### 5.1 赛季

```python
from engine.league import League

league = League(season="S1", start="2026-01-05", end="2026-06-30")
league.add_org("org_A")
league.add_org("org_B")
league.settle()
```

### 5.2 评分

| 维度 | 权重 |
|---|---:|
| 收益 | 30% |
| Sharpe | 25% |
| MDD | 20% |
| 稳定/正窗 | 15% |
| 治理/合规 | 10% |

**规则**：
- 同数据/同费用/同规则；
- 按风格/风险分组；
- 淘汰有证据/申诉；
- 资本再分配。

---

## 6. 评估/门禁

```python
from engine.evaluation import Evaluation, evaluate_metrics

report = evaluate_metrics(
    metrics={"sharpe":1.2,"mdd":-0.15,"trades":120,...},
    gates={"G1":..., "G2":..., "S2":..., "S4":..., "S6":...},
)
```

**输出**：A/B/C + 条件 + 证据。

---

## 7. 一个完整模拟流程

```text
1. 创建赛季/组织
2. 招聘员工/发牌照
3. 研究→因子→模型→回测→评估
4. 审批/配资
5. 日/周/月运营
6. 赛季结算/排名
7. 晋级/降级/淘汰
8. 进化/新组织
```

---

## 8. 命令（示例）

```powershell
cd ai_invest\ai_trading_sim
python -m engine.cli --help
python -m engine.cli cycle-start --input cycle.json --out result.json
python -m engine.cli cycle-resume --input resume.json --out result.json
python -m engine.cli schedule
```

（具体子命令以 `engine/cli.py` 为准。）

---

## 9. 常见坑

| 坑 | 现象 | 修正 |
|---|---|---|
| 不同口径比较 | 排名不公 | 同数据/费用 |
| 高波动靠运气 | 赛季冠军 | 分组/风险调整 |
| 淘汰无证据 | 争议 | 证据/申诉 |
| 配资过快 | 风险 | 上限/观察 |
| 无审计 | 不可追 | 日志 |
| 模拟=实盘 | 误导 | shadow/小资金 |

---

## 10. 检查清单

- [ ] 组织/章程/标的/风格？
- [ ] 员工/权限/牌照？
- [ ] 多模型/权重/费用？
- [ ] 资本分配/上限？
- [ ] 赛季/评分/分组？
- [ ] 评估/门禁？
- [ ] 淘汰/申诉/知识？
- [ ] 审计/重放？

---

## 11. 下一步

- 从模型到基金：去 [12_bottomup/10_bottomup_to_fund_case.md](../17_quant_wiki/074_10_bottomup_to_fund_case.md)
- 检查清单：去 [12_bottomup/11_bottomup_checklists.md](../17_quant_wiki/075_11_bottomup_checklists.md)
- AI 组织：去 [06_ai_org/00_ai_native_fund.md](../17_quant_wiki/029_00_ai_native_fund.md)
- 项目设计：去 `ai_invest/ai_trading_sim/design/ai_quant_org/`

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
