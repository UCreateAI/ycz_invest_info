---
title: 12-00 · 自下而上总框架：从数据/代码到基金
part: 17_quant_wiki
order: 64
desc: 这一章是“自下而上”路线的总纲：先看数据/代码能做什么，再拼因子/模型/策略，最后组合成基金。
origin: ai_quant_fund_know/12_bottomup/00_bottomup_framework.md
source: wiki
---
# 12-00 · 自下而上总框架：从数据/代码到基金

> 这一章是“自下而上”路线的总纲：**先看数据/代码能做什么，再拼因子/模型/策略，最后组合成基金。**
> 与 `11_topdown` 的区别：这里从**可执行零件**出发，回答“我手上有什么、能拼出什么、怎么验证”。

---

## 1. 自下而上的五层

```text
L0 数据：能不能拿到、PIT、质量、许可
  ↓
L1 特征/因子：能不能算、有没有信息、稳不稳
  ↓
L2 模型/信号：能不能训、能不能泛化
  ↓
L3 策略/回测：扣费后能不能赚、容量多大
  ↓
L4 组合/基金：相关性、风险预算、治理、实盘
```

---

## 2. 本项目代码地图（按层）

| 层 | 目录/模块 | 作用 |
|---|---|---|
| L0 数据 | `ai_data_miner/` | 全球宏观/市场/另类 |
| L0 数据 | `ai_trading_sim/data/market.db` | A 股 PIT |
| L0 数据 | `ai_trading_sim/engine/{market_db,pit,data_audit,data_certificate}.py` | PIT/质量/证书 |
| L1 因子 | `ai_trading/ai_factors/` | alpha101/gtja191/style/ta |
| L1 因子 | `ai_trading_quant/common/factor_lib.py` | 因子库 |
| L1 因子 | `ai_trading_factors/mf_common/factors.py` | 多因子帧/IC |
| L2 模型 | `ai_trading/my_trading/predict/` | LGBM/AFT/GRU 生产 |
| L2 模型 | `ai_trading/ai_model_family/` | 面板/深度/图 |
| L2 模型 | `ai_trading_sim/engine/{model_registry,model_card,predictor}.py` | 注册/卡/推理 |
| L3 回测 | `ai_trading_sim/engine/{simulator,matching,fees,orders,execution}.py` | 撮合/费用/订单 |
| L3 回测 | `ai_trading_sim/engine/{account,reconcile,metrics}.py` | 账户/对账/指标 |
| L3 回测 | `ai_trading_factors/mf_common/backtest.py` | 多因子回测 |
| L3 回测 | `ai_trading_quant/common/runner.py` | 33 策略 |
| L4 组合 | `ai_trading/portfolio/` | 准入/分配/组合回测 |
| L4 组合 | `ai_trading_sim/engine/{portfolio_policy,rebalance,risk,pre_trade_risk}.py` | 组合/风控 |
| L4 组合 | `ai_trading_sim/engine/{org,org_sim,employee,league,capital_alloc}.py` | AI 组织/赛季 |
| L4 组合 | `ai_trading_sim/engine/{agent_cycle,cycle_dag,agent_scheduler}.py` | Agent 编排 |

---

## 3. 自下而上的六个问题

1. **数据**：有没有？PIT 吗？覆盖/质量/许可？
2. **因子**：有没有信息？IC/ICIR？相关？
3. **模型**：能不能训？泛化？多 seed？
4. **策略**：扣费后能赚？容量？换手？
5. **组合**：相关性？风险预算？熔断？
6. **治理**：A/B/C？模拟/小资金？

---

## 4. 一个可执行的探索流程

```text
1. 选一个市场/资产（有数据、可交易）
2. 选一个策略家族（因子/趋势/套利/事件）
3. 算因子/信号 → IC/ICIR
4. 训模型/规则 → 回测
5. 扣费/分窗/参数/滑点
6. 统计审计（trials/DSR/PBO）
7. 组合/风险/容量
8. 准入/模拟/小资金
```

---

## 5. 代码阅读顺序（建议）

```text
第一遍：README/design（知道有什么）
第二遍：engine/*.py 的 class/def（知道接口）
第三遍：跑一个最小例子（知道怎么用）
第四遍：读一个完整策略（知道怎么拼）
第五遍：改一个参数/加一个因子（知道怎么扩展）
```

---

## 6. 复现一个数字的路径

```text
报告数字
  → 找到报告里的命令/配置
  → 找到脚本
  → 找到数据
  → 跑
  → 对比
  → 记录差异
```

**原则**：同数据/同配置/同 seed；差异 >1% 要查。

---

## 7. 自下而上的五个坑

| 坑 | 例子 | 修正 |
|---|---|---|
| 数据前视 | 用未来财报 | PIT |
| 因子过拟合 | 试 1000 个 | DSR/PBO |
| 回测幻觉 | 无成本/无约束 | 0/10/20bps |
| 组合假分散 | 同因子多标的 | 相关性 |
| 治理缺失 | 回测高就上 | A/B/C |

---

## 8. 检查清单

- [ ] 数据 PIT/覆盖/许可？
- [ ] 因子 IC/ICIR/相关？
- [ ] 模型多 seed/消融？
- [ ] 回测成本/约束？
- [ ] 分窗/参数/滑点？
- [ ] trials/DSR/PBO？
- [ ] 组合相关性/风险？
- [ ] 准入/模拟？

---

## 9. 下一步

- 数据管线：去 [12_bottomup/01_data_pipeline_walkthrough.md](../17_quant_wiki/065_01_data_pipeline_walkthrough.md)
- 因子研究：去 [12_bottomup/02_factor_research_walkthrough.md](../17_quant_wiki/066_02_factor_research_walkthrough.md)
- 模型训练：去 [12_bottomup/03_model_training_walkthrough.md](../17_quant_wiki/067_03_model_training_walkthrough.md)
- 回测引擎：去 [12_bottomup/04_backtest_engine_walkthrough.md](../17_quant_wiki/068_04_backtest_engine_walkthrough.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
