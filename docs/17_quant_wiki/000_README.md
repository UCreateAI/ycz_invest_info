---
title: AI 量化对冲基金知识库
part: 17_quant_wiki
order: 0
desc: 一个把「全球宏观 → 资产选择 → 策略/模型 → 组合/风控 → 评估/治理 → AI 组织 → 实盘复盘」
origin: ai_quant_fund_know/README.md
source: wiki
---
# AI 量化对冲基金知识库

> 一个把「全球宏观 → 资产选择 → 策略/模型 → 组合/风控 → 评估/治理 → AI 组织 → 实盘复盘」
> 串成闭环的通俗知识体系。所有例子尽量用本仓库真实回测数字，所有方法都给出可执行检查清单。
>
> 定位：**给想成为 AI 量化基金经理的人，一套能学、能跑、能答辩、能复盘的教材 + 操作手册。**
> 不构成投资建议；历史回测不代表未来收益。

---

## 0. 先读这一页（5 分钟）

如果你只有 5 分钟，记住这 8 句话：

1. **量化基金赚的不是“预测明天的涨跌”，而是“可重复的、扣费后仍为正的统计优势”。**
2. **先定资产，再定策略，再定模型；顺序反了，模型再强也会亏在错误的市场里。**
3. **收益 = 暴露 × 时机 × 选股 × 执行 − 成本。** 任何一环为负，整体就可能为负。
4. **回测高收益最常见的原因是偏差，不是能力**：前视、幸存者、成本漏算、多重检验。
5. **组合层的价值大于单模型**：低相关结构（如债券×股票 ρ≈−0.07）能把 Sharpe 从 0.6 抬到 2.0。
6. **风控必须是代码，不是提示词**；LLM 可以提议，但不能下单、不能改限额。
7. **AI 时代最稀缺的不是模型，而是“数据契约 + 评估纪律 + 组织闭环”。**
8. **一个策略从想法到实盘要过 12 道闸门；死掉的策略和活下来的一样有价值。**

---

## 1. 知识库全景

```text
                    ┌──────────────────────────────┐
                    │  00 学习地图 / 你的角色路径    │
                    └──────────────┬───────────────┘
                                   │
        ┌──────────────────────────┼──────────────────────────┐
        ▼                          ▼                          ▼
┌───────────────┐        ┌─────────────────┐        ┌─────────────────┐
│ 01 全景        │        │ 02 全球宏观/资产 │        │ 03 策略/模型     │
│ 基金是什么      │  ───▶  │ 四象限/利率/国家 │  ───▶  │ 多因子/CTA/套利  │
│ 资产/策略/模型  │        │ 行业/九类资产    │        │ 事件/期权/高频   │
│ 十二道闸门      │        │ 数据源/案例      │        │ ML/DL/RL/LLM    │
└───────────────┘        └─────────────────┘        └────────┬────────┘
                                                             │
        ┌──────────────────────────┬──────────────────────────┘
        ▼                          ▼
┌───────────────┐        ┌─────────────────┐        ┌─────────────────┐
│ 04 组合/风险   │  ───▶  │ 05 评估/治理     │  ───▶  │ 06 AI 基金组织   │
│ 配置/仓位/优化 │        │ 指标/偏差/DSR    │        │ 七层架构/Agent   │
│ 回撤/压力/成本 │        │ 稳健/准入/归因   │        │ 工厂/执行/合规   │
└───────────────┘        └─────────────────┘        └────────┬────────┘
                                                             │
        ┌──────────────────────────┬──────────────────────────┘
        ▼                          ▼
┌───────────────┐        ┌─────────────────┐        ┌─────────────────┐
│ 07 实战模拟    │        │ 08 项目资产地图  │        │ 09/10 论文/工具  │
│ 四周训练营     │        │ 数据/模型/策略   │        │ 文献/公式/清单   │
│ 一日运行/危机  │        │ 回测索引/运行    │        │ 面试/模板        │
└───────────────┘        └─────────────────┘        └─────────────────┘
```

**一条主线**：
`全球数据 → 宏观判断 → 资产选择 → 策略匹配 → 模型打分 → 组合构建 → 风控审批 → 交易执行 → 归因复盘 → 反馈进化`

> 另外三条详细路线：**11 自上而下**（宏观→资产→组合）、**12 自下而上**（数据/代码→模型→基金）、
> **14 自有资金闭环**（生存线→账户→执行→税→心理），分别对应“基金经理视角”“研究员/工程视角”
> 和“个人实盘视角”，可以单独走完。

---

## 2. 十种读法（按你的角色）

| 你的目标 | 推荐顺序 | 预计时间 |
|---|---|---|
| **零基础，想搞懂量化基金** | `00` → `01_map/00` → `01_map/01` → `03_strategy/00` → `04_portfolio_risk/00` → `07_simulation/00` | 1 周 |
| **研究员，想挖因子/训模型** | `01_map/02` → `03_strategy/00/01/02/05` → `05_evaluation/00/01/02` → `08_project/02/03` | 2–3 周 |
| **基金经理/组合经理** | `02_macro/00/01/02/03` → `04_portfolio_risk/00/01/02/03` → `05_evaluation/03` → `07_simulation/04` | 2 周 |
| **AI/工程，想做 Agent 系统** | `06_ai_org/00/01/02/03/04` → `06_ai_org/05/06` → `08_project/03` → `07_simulation/05` | 2 周 |
| **想快速模拟一遍全流程** | `07_simulation/00` → 01 → 02 → 03 → 04 → 05 → 06 | 4 周 |
| **想建立全球宏观视野（自上而下）** | `11_topdown/00` → 01 → 02 → 03 → 04 → 05 → 06 → 07 → 08 → 09 → 10 | 4–6 周 |
| **想动手写代码/跑回测（自下而上）** | `12_bottomup/00` → 01 → 02 → 03 → 04 → 05 → 06 → 07 → 08 → 09 → 10 → 11 | 4–6 周 |
| **想直接找“哪些策略/模型真的赚钱”** | `13_playbook/00` → 01 → 02 → 03 → 04 → 05 → 07 | 1–2 周 |
| **想用自己的钱实盘（自有资金）** | `14_own_capital/00` → 01 → 02 → 03 → 04 → 05 → 06 → 07 → 08 → 09 → 10 | 3–4 周 |
| **想先补知识体系缺口** | `14_own_capital/12` → 按其 P0/P1/P2 清单选读 | 按需 |

---

## 3. 目录索引

### 00 · 入口

- [00_learning_path.md](../17_quant_wiki/001_00_learning_path.md) — 学习地图、能力模型、每章产出物

### 01 · 全景地图

- [01_map/00_what_is_quant_hedge_fund.md](../17_quant_wiki/002_00_what_is_quant_hedge_fund.md) — 量化对冲基金到底是什么、钱从哪来
- [01_map/01_asset_and_strategy_map.md](../17_quant_wiki/003_01_asset_and_strategy_map.md) — 全球资产 × 策略家族一张图
- [01_map/02_model_family_map.md](../17_quant_wiki/004_02_model_family_map.md) — 从线性回归到 LLM Agent 的模型谱系
- [01_map/03_twelve_gates.md](../17_quant_wiki/005_03_twelve_gates.md) — 从想法到实盘的十二道闸门
- [01_map/04_knowledge_graph_and_glossary.md](../17_quant_wiki/006_04_knowledge_graph_and_glossary.md) — 知识图谱、因果链、术语表

### 02 · 全球宏观与资产

- [02_macro/00_macro_quadrants_rates.md](../17_quant_wiki/007_00_macro_quadrants_rates.md) — 增长/通胀四象限、美林时钟、利率与流动性
- [02_macro/01_country_industry_geopolitics.md](../17_quant_wiki/008_01_country_industry_geopolitics.md) — 国家分析、地缘政治、行业轮动与产业链
- [02_macro/02_nine_assets_handbook.md](../17_quant_wiki/009_02_nine_assets_handbook.md) — 股/债/商品/外汇/加密/REITs/期货/ETF/期权适用手册
- [02_macro/03_cross_asset_regime.md](../17_quant_wiki/010_03_cross_asset_regime.md) — 跨资产相关性、Regime 切换、危机传导
- [02_macro/04_global_data_map_cases.md](../17_quant_wiki/011_04_global_data_map_cases.md) — 全球数据源地图 + 宏观案例复盘

### 03 · 策略与模型

- [03_strategy/00_selection_tree_multifactor.md](../17_quant_wiki/012_00_selection_tree_multifactor.md) — 策略选择决策树 + 多因子选股
- [03_strategy/01_trend_cta.md](../17_quant_wiki/013_01_trend_cta.md) — 时序动量、趋势跟踪、CTA、海龟
- [03_strategy/02_stat_arb_pairs.md](../17_quant_wiki/014_02_stat_arb_pairs.md) — 配对、协整、OU、PCA 统计套利
- [03_strategy/03_event_text_options.md](../17_quant_wiki/015_03_event_text_options.md) — 事件驱动、文本信号、期权波动率与尾部
- [03_strategy/04_market_making_hft.md](../17_quant_wiki/016_04_market_making_hft.md) — 做市、高频、订单簿、延迟与毒性流
- [03_strategy/05_ml_dl_rl_llm.md](../17_quant_wiki/017_05_ml_dl_rl_llm.md) — 树模型/深度序列/图/强化学习/LLM Agent
- [03_strategy/06_applicability_negative.md](../17_quant_wiki/018_06_applicability_negative.md) — 策略适用性矩阵 + 负结果博物馆

### 04 · 组合与风险

- [04_portfolio_risk/00_allocation_and_sizing.md](../17_quant_wiki/019_00_allocation_and_sizing.md) — 资产配置第一性原理、仓位与凯利
- [04_portfolio_risk/01_portfolio_optimization_20.md](../17_quant_wiki/020_01_portfolio_optimization_20.md) — 20 种组合优化方法与本项目实测
- [04_portfolio_risk/02_risk_metrics_drawdown.md](../17_quant_wiki/021_02_risk_metrics_drawdown.md) — 17 种风险度量、回撤控制、熔断
- [04_portfolio_risk/03_stress_cost_capacity.md](../17_quant_wiki/022_03_stress_cost_capacity.md) — 压力测试、尾部、容量、交易成本、滑点
- [04_portfolio_risk/04_portfolio_cases.md](../17_quant_wiki/023_04_portfolio_cases.md) — 组合层真实案例：债券×股、四 pod、全球风险平价

### 05 · 评估与治理

- [05_evaluation/00_framework_and_metrics.md](../17_quant_wiki/024_00_framework_and_metrics.md) — 评估总纲 + 收益/风险指标
- [05_evaluation/01_backtest_bias_pit.md](../17_quant_wiki/025_01_backtest_bias_pit.md) — 回测偏差、PIT、前视、幸存者偏差
- [05_evaluation/02_dsr_pbo_multiple_testing.md](../17_quant_wiki/026_02_dsr_pbo_multiple_testing.md) — DSR、PBO、FDR、试验账本
- [05_evaluation/03_robustness_admission_attribution.md](../17_quant_wiki/027_03_robustness_admission_attribution.md) — 稳健性三件套、准入评级、晋级、归因
- [05_evaluation/04_negative_results_retirement.md](../17_quant_wiki/028_04_negative_results_retirement.md) — 负结果的价值、模型葬礼、退役流程

### 06 · AI 基金组织

- [06_ai_org/00_ai_native_fund.md](../17_quant_wiki/029_00_ai_native_fund.md) — AI 原生基金的组织、五闭环、权限
- [06_ai_org/01_seven_layers_contracts.md](../17_quant_wiki/030_01_seven_layers_contracts.md) — 七层架构、接口契约、失败关闭
- [06_ai_org/02_agent_roles_multiagent.md](../17_quant_wiki/031_02_agent_roles_multiagent.md) — Agent 角色手册与协作模式
- [06_ai_org/03_prompt_memory_tools_eval.md](../17_quant_wiki/032_03_prompt_memory_tools_eval.md) — Prompt、记忆、工具、评测、重放
- [06_ai_org/04_data_factor_model_factory.md](../17_quant_wiki/033_04_data_factor_model_factory.md) — 数据工程、特征商店、因子工厂、模型工厂
- [06_ai_org/05_execution_monitoring_compliance.md](../17_quant_wiki/034_05_execution_monitoring_compliance.md) — 执行 OMS、监控运维、合规审计
- [06_ai_org/06_ai_worker_and_90days.md](../17_quant_wiki/035_06_ai_worker_and_90days.md) — AI Worker 时代的人机分工 + 90 天落地路线

### 07 · 实战模拟

- [07_simulation/00_four_week_bootcamp.md](../17_quant_wiki/036_00_four_week_bootcamp.md) — 四周模拟营总览与评分标准
- [07_simulation/01_week1_understand_strategy.md](../17_quant_wiki/037_01_week1_understand_strategy.md) — 第 1 周：看懂一个策略
- [07_simulation/02_week2_run_backtest.md](../17_quant_wiki/038_02_week2_run_backtest.md) — 第 2 周：跑通一次可复现回测
- [07_simulation/03_week3_portfolio_risk.md](../17_quant_wiki/039_03_week3_portfolio_risk.md) — 第 3 周：组合构建与风控
- [07_simulation/04_week4_investment_committee.md](../17_quant_wiki/040_04_week4_investment_committee.md) — 第 4 周：投委会答辩
- [07_simulation/05_one_day_and_crisis.md](../17_quant_wiki/041_05_one_day_and_crisis.md) — 基金一日运行 + 危机周演习
- [07_simulation/06_capability_self_assessment.md](../17_quant_wiki/042_06_capability_self_assessment.md) — 能力自评表与下一步

### 08 · 本项目资产地图

- [08_project/00_project_landscape.md](../17_quant_wiki/043_00_project_landscape.md) — 项目全景：各子目录在基金里的位置
- [08_project/01_data_model_strategy_assets.md](../17_quant_wiki/044_01_data_model_strategy_assets.md) — 数据、模型、策略资产清单
- [08_project/02_backtest_index.md](../17_quant_wiki/045_02_backtest_index.md) — 关键回测结果索引与真实数字
- [08_project/03_runbook_and_pitfalls.md](../17_quant_wiki/046_03_runbook_and_pitfalls.md) — 运行命令、复现路径、已知坑与口径警告

### 09 · 论文与资源

- [09_papers/00_literature_map.md](../17_quant_wiki/047_00_literature_map.md) — 文献地图 + 30 篇必读
- [09_papers/01_arxiv_search_download.md](../17_quant_wiki/048_01_arxiv_search_download.md) — arXiv 检索、下载、精读模板
- [09_papers/02_books_courses_resources.md](../17_quant_wiki/049_02_books_courses_resources.md) — 经典书单、课程、数据源、博客

### 10 · 工具箱

- [10_toolbox/00_formulas_metrics.md](../17_quant_wiki/050_00_formulas_metrics.md) — 公式与指标速查
- [10_toolbox/01_checklists.md](../17_quant_wiki/051_01_checklists.md) — 数据/回测/风控/上线/复盘检查清单
- [10_toolbox/02_interview_templates.md](../17_quant_wiki/052_02_interview_templates.md) — 投委会面试题、策略卡/模型卡/复盘模板

### 11 · 自上而下（Top-Down）

- [11_topdown/00_topdown_framework.md](../17_quant_wiki/053_00_topdown_framework.md) — 从全球宏观到基金组合的总框架
- [11_topdown/01_global_growth_inflation.md](../17_quant_wiki/054_01_global_growth_inflation.md) — 增长/通胀 nowcast、surprise、regime 打分
- [11_topdown/02_rates_curve_liquidity.md](../17_quant_wiki/055_02_rates_curve_liquidity.md) — 利率/曲线/流动性
- [11_topdown/03_fx_capital_flows.md](../17_quant_wiki/056_03_fx_capital_flows.md) — 汇率/资本流动/美元周期
- [11_topdown/04_country_screening.md](../17_quant_wiki/057_04_country_screening.md) — 国家六张表/打分卡/可交易性
- [11_topdown/05_industry_rotation_supply_chain.md](../17_quant_wiki/058_05_industry_rotation_supply_chain.md) — 行业轮动/产业链/瓶颈
- [11_topdown/06_geopolitics_event_map.md](../17_quant_wiki/059_06_geopolitics_event_map.md) — 地缘事件图谱/传导/仓位
- [11_topdown/07_saa_taa_allocation.md](../17_quant_wiki/060_07_saa_taa_allocation.md) — SAA/TAA/风险预算/再平衡
- [11_topdown/08_regime_strategy_mapping.md](../17_quant_wiki/061_08_regime_strategy_mapping.md) — Regime 与策略匹配
- [11_topdown/09_topdown_portfolio_case.md](../17_quant_wiki/062_09_topdown_portfolio_case.md) — 从 2026 全球判断到 1000 万组合
- [11_topdown/10_topdown_checklists.md](../17_quant_wiki/063_10_topdown_checklists.md) — 逐层检查清单/数据字典/决策日志

### 12 · 自下而上（Bottom-Up）

- [12_bottomup/00_bottomup_framework.md](../17_quant_wiki/064_00_bottomup_framework.md) — 从数据/代码到基金的总框架
- [12_bottomup/01_data_pipeline_walkthrough.md](../17_quant_wiki/065_01_data_pipeline_walkthrough.md) — market.db/PIT/数据证书
- [12_bottomup/02_factor_research_walkthrough.md](../17_quant_wiki/066_02_factor_research_walkthrough.md) — 因子/IC/ICIR/相关性
- [12_bottomup/03_model_training_walkthrough.md](../17_quant_wiki/067_03_model_training_walkthrough.md) — LGBM/标签/走前验证/模型注册
- [12_bottomup/04_backtest_engine_walkthrough.md](../17_quant_wiki/068_04_backtest_engine_walkthrough.md) — 撮合/T+1/费用/对账
- [12_bottomup/05_portfolio_optimizer_walkthrough.md](../17_quant_wiki/069_05_portfolio_optimizer_walkthrough.md) — 信号→权重/约束/组合回测
- [12_bottomup/06_risk_engine_walkthrough.md](../17_quant_wiki/070_06_risk_engine_walkthrough.md) — 限额/预检/熔断/压力
- [12_bottomup/07_execution_oms_walkthrough.md](../17_quant_wiki/071_07_execution_oms_walkthrough.md) — 订单/切片/券商/对账
- [12_bottomup/08_agent_orchestration_walkthrough.md](../17_quant_wiki/072_08_agent_orchestration_walkthrough.md) — FundCycle/DAG/调度器/权限
- [12_bottomup/09_fund_simulation_walkthrough.md](../17_quant_wiki/073_09_fund_simulation_walkthrough.md) — 组织/多模型/资本分配/赛季
- [12_bottomup/10_bottomup_to_fund_case.md](../17_quant_wiki/074_10_bottomup_to_fund_case.md) — 一个模型从回测到配资的成人礼
- [12_bottomup/11_bottomup_checklists.md](../17_quant_wiki/075_11_bottomup_checklists.md) — 代码/复现/测试/发布检查清单

### 13 · 盈利策略与模型实战（Playbook）

- [13_playbook/00_index_and_top_picks.md](../17_quant_wiki/076_00_index_and_top_picks.md) — 盈利实战榜：资产×策略×模型 Top 榜、四套组合配方、证据分级
- [13_playbook/01_asset_best_picks.md](../17_quant_wiki/077_01_asset_best_picks.md) — 13 类资产逐一拆：赚什么钱、最佳策略、怎么用、风险
- [13_playbook/02_strategy_cards.md](../17_quant_wiki/078_02_strategy_cards.md) — 18 张策略卡：思想/目的/规则/盈利来源/实测/风险
- [13_playbook/03_model_cards.md](../17_quant_wiki/079_03_model_cards.md) — 14 张模型卡：LGBM/双引擎/MLP/面板/统计/RL/LLM
- [13_playbook/04_portfolio_recipes.md](../17_quant_wiki/080_04_portfolio_recipes.md) — 组合配方、相关性、资金规模、再平衡、熔断
- [13_playbook/05_risk_and_failure.md](../17_quant_wiki/081_05_risk_and_failure.md) — 风险矩阵、负结果、危险信号、停机规则
- [13_playbook/06_runbook_and_reproduction.md](../17_quant_wiki/082_06_runbook_and_reproduction.md) — 环境、数据、命令、复现、实盘检查清单
- [13_playbook/07_number_audit.md](../17_quant_wiki/083_07_number_audit.md) — 数字口径冲突、可信度审计、引用模板

### 14 · 自有资金闭环（Own Capital）

- [14_own_capital/README.md](../17_quant_wiki/084_README.md) — 自有资金 vs 基金：差异、六环、八条红线、最小闭环
- [14_own_capital/00_own_capital_closed_loop.md](../17_quant_wiki/085_00_own_capital_closed_loop.md) — 定义、六环、三个真相、七个常见错误
- [14_own_capital/01_capital_layers_survival.md](../17_quant_wiki/086_01_capital_layers_survival.md) — 资金分层 L0–L4、生存线、回撤恢复、凯利
- [14_own_capital/02_account_broker_stack.md](../17_quant_wiki/087_02_account_broker_stack.md) — 账户矩阵、权限门槛、券商选择、接口、费率、安全
- [14_own_capital/03_cash_liquidity_treasury.md](../17_quant_wiki/088_03_cash_liquidity_treasury.md) — 现金三层、逆回购/货基、资金日历、闲置收益
- [14_own_capital/04_leverage_financing_cost.md](../17_quant_wiki/089_04_leverage_financing_cost.md) — 两融、期货/期权保证金、爆仓线、波动拖累
- [14_own_capital/05_tax_accounting_records.md](../17_quant_wiki/090_05_tax_accounting_records.md) — 税种、成本基准、盈亏台账、年度结算
- [14_own_capital/06_performance_measurement.md](../17_quant_wiki/091_06_performance_measurement.md) — TWR/MWR、基准、机会成本、税后收益、归因
- [14_own_capital/07_personal_risk_psychology.md](../17_quant_wiki/092_07_personal_risk_psychology.md) — 八个行为偏差、决策日志、Kill switch
- [14_own_capital/08_execution_small_capital.md](../17_quant_wiki/093_08_execution_small_capital.md) — 小资金执行、时点、成本、冲击、故障预案
- [14_own_capital/09_legal_boundaries.md](../17_quant_wiki/094_09_legal_boundaries.md) — 自有 vs 代客、十条红线、家庭资金、账户实名
- [14_own_capital/10_runbook_and_review.md](../17_quant_wiki/095_10_runbook_and_review.md) — 日/周/月/季/年 runbook、备份、灾备
- [14_own_capital/11_from_own_capital_to_fund.md](../17_quant_wiki/096_11_from_own_capital_to_fund.md) — Track record、私募合规路径、成本、团队
- [14_own_capital/12_knowledge_gaps_roadmap.md](../17_quant_wiki/097_12_knowledge_gaps_roadmap.md) — 全库 20 领域缺口、P0/P1/P2、12 周补齐计划
- [14_own_capital/13_quick_reference.md](../17_quant_wiki/098_13_quick_reference.md) — 一页纸速查：生存线/成本/杠杆/熔断/绩效
- [14_own_capital/templates/README.md](../17_quant_wiki/099_README.md) — 台账、决策日志、月报模板（含 CSV/MD）

---

## 4. 本项目真实数据快照（写进脑子里的锚点）

> 数据区间多为 2022-10 ~ 2026-10（4 年 4 窗链式，A 股 100 万本金/窗，T-1 信号 T 开盘执行，含费用）。
> 这些数字用于教学和对照，**不是未来收益承诺**。

| 类别 | 代表 | 年化 | Sharpe | 最大回撤 | 关键教训 |
|---|---|---:|---:|---:|---|
| A 股多因子 | LightGBM 23 因子融合 | +13.3% | 0.87 | 14.0% | 8/10 模型跑赢沪深300 |
| A 股高收益 | LGBM TP8/SL8 Top5 满仓 | +36.9% | 1.18 | 30.6% | 收益高但回撤大，对成本敏感 |
| A 股风险调整 | sm_tsmom_l60 | +26.4% | 1.42 | 18.4% | 4/4 窗正、换手低，但参数高原 fail |
| 端到端 | BroadUniverse MLP/均值方差 Top50 | +13.8% | 1.03 | 12.6% | 3 个 seed 全 4/4 窗正 |
| 债券 | B2 门控 + 定尺 3% | +10.5% | 1.66 | 9.8% | 真实超额仅 +2.4pp/年 |
| 商品 CTA | regime ensemble | +9.0% | 0.69 | 17.2% | 收益中枢低，做分散件 |
| 股指期货 | E2 逆波动率组合 | +7.3% | 1.02 | 6.8% | 把方向信号做成风险平价 |
| 宏观 | M6 跨资产旗舰 | +9.0% | 1.14 | 5.2% | Calmar 1.74，压舱石 |
| 组合层 | 债券×股 50/50 | +9.5% | **2.04** | **2.7%** | ρ≈−0.07，分散是最强 alpha |
| 对冲 | 趋势择时对冲 H8 | +11.8% | 0.62 | 21.9% | 对冲降波动，不保证增收益 |
| 全球资产 | 实际利率→黄金 | +14.2% | 1.66 | 7.5% | 宏观传导比选股更稳 |
| 失败案例 | 日频 ML4T way1 | −12.3% | −0.35 | 54.7% | 换手 143–198×/年，税费吃光 |

**治理现状（诚实）**：在 104 个模型/配置的统一评分里，**A 级（可进实盘）为空**，B 级 6 个可进模拟盘/观察仓，C 级 11 个禁入。这不是失败，而是**纪律**：证据不够就不放行。

---

## 5. 怎么用这套知识库（和 AI Agent 一起）

1. **先读 `00_learning_path.md`**，选一条路径，不要从头到尾硬啃。
2. **想直接找“哪些策略/模型真的赚钱”，先读 `13_playbook/00_index_and_top_picks.md`**，
   再按资产/策略/模型卡深入；所有数字都要看 `13_playbook/07_number_audit.md` 的口径。
3. **每章至少产出一个文件**：策略卡、回测报告、风险报告、投委会纪要、复盘卡。
4. **用 `07_simulation` 做四次演练**：看懂 → 跑通 → 组合 → 答辩；每次都要有数字和检查清单。
5. **把 `10_toolbox/01_checklists.md` 打印出来**，每次回测/上线前逐项打勾。
6. **让 AI 做“研究员/批评者/记录员”，你做“资本配置者/最终签字人”**：
   - AI 可以读论文、写代码、跑回测、写解释；
   - AI **不可以**直接下单、改限额、改账本、删除审计。
7. **所有结论必须能追到**：数据版本 → 特征版本 → 模型版本 → 回测配置 → 交易记录。
8. **负结果不要删**：写进 `03_strategy/06_applicability_negative.md` 的“负结果博物馆”。

---

## 6. 关联的项目目录（读代码/跑实验）

| 你想做什么 | 去哪里 |
|---|---|
| 全球宏观/贸易/航运/天气/新闻数据 | `ai_invest/ai_data_miner/` |
| A 股 PIT 行情/成分/财务 + 模拟撮合 | `ai_invest/ai_trading_sim/` |
| 多因子选股 10 策略 + 4 年回测 | `ai_invest/ai_trading_factors/` |
| 33 个多因子策略工程 | `ai_invest/ai_trading_quant/` |
| 模型准入/组合分配/治理 | `ai_invest/ai_trading/portfolio/` |
| 全球 16 国 × 9 类资产 × 29 模型 | `ai_invest/ai_trading/ai_models_global/` |
| 宏观/债券/外汇/ETF/股指期货模型 | `ai_invest/ai_trading/{macro_models,Bond_models,FX_models,ETF_trading,stock_index_futures}/` |
| 20 种交易手法/组合优化 | `ai_invest/ai_trading/ai_model_trading_method/` |
| 历史基金思想 28 策略 | `ai_invest/ai_history_fund/` |
| AI Agent 五套交易系统设计 | `ai_invest/ai_trading_agents/design/` |
| 全 AI 量化私募系统设计 | `ai_invest/doc/design/quant_system/` |
| AI 量化组织/员工/赛季 | `ai_invest/ai_trading_sim/design/ai_quant_org/` |
| 算力舰队/MCP/任务调度 | `ai_invest/ai_trading/my_trading/fleet_system/` |
| 最新回测报告（真实数字） | `ai_invest/ai_trading/doc/backtest/` |

### 自有资金实操落点

| 你想做什么 | 去哪里 |
|---|---|
| 个人台账/税务/绩效 | `ai_invest/ai_trading_sim/engine/{account,report}.py` + `14_own_capital/05/06` |
| 个人风控/熔断 | `engine/risk.py`、`engine/kill_switch.py` + `14_own_capital/07` |
| 小资金执行/对账 | `live_trading_app/`、`ai_trading_ops/{oms,tca,reconcile}.py` |
| 现金/两融/保证金 | `engine/{multi_asset,fees,settlement}.py` + `14_own_capital/03/04` |
| 法律/合规自查 | `14_own_capital/09`（不构成法律意见） |

---

## 7. 阅读约定

- **“例子”**：虚构场景，只用于解释机制。
- **“本项目实测”**：来自上述回测报告，标注区间与口径。
- **“论文报告值”**：来自 arXiv/期刊，标注论文 ID。
- **“检查清单”**：可以直接拿去用，不依赖上下文。
- **所有收益数字默认扣费、T+1、含约束**；若不同，会单独注明。
- 发现口径冲突时，以 `ai_invest/ai_trading/doc/models_eval/08_模型排名总榜.md` 和单篇回测报告为准。

---

## 8. 免责声明

本知识库是研究与工程学习材料，**不构成任何投资建议、收益承诺或产品推介**。
量化交易有高风险，历史回测会过拟合，实盘会遇到滑点、流动性、政策和心理约束。
任何实盘决策请自行完成合规、适当性、风控与法律审查。

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
