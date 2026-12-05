---
title: 10-02 · 面试题、模板与演练
part: 17_quant_wiki
order: 52
desc: 这一章是“输出工具箱”：面试/投委会/策略卡/模型卡/复盘卡/Agent 卡。
origin: ai_quant_fund_know/10_toolbox/02_interview_templates.md
source: wiki
---
# 10-02 · 面试题、模板与演练

> 这一章是“输出工具箱”：**面试/投委会/策略卡/模型卡/复盘卡/Agent 卡。**
> 目标：让你能把知识变成“可交付物”。

---

## 1. 量化面试 30 题（附答题要点）

### 基础

1. **Sharpe 和 Sortino 的区别？**
   - Sharpe 用总波动；Sortino 只用下行波动；后者更贴近“亏损风险”。

2. **MDD 50% 需要多少收益回本？**
   - 100%。

3. **为什么债券 Sharpe 高？**
   - 波动低；不能和股票直接比；要看杠杆/久期/信用。

4. **VaR 和 CVaR？**
   - VaR 是分位损失；CVaR 是超过 VaR 的平均损失；CVaR 更尾部。

5. **什么是 PIT？**
   - 只用决策时点真实可得的数据；四时间戳。

### 因子/模型

6. **IC 和 RankIC？**
   - Pearson vs Spearman；RankIC 更稳健。

7. **ICIR 有什么用？**
   - IC 的稳定性；mean/std。

8. **因子相关 0.9 怎么办？**
   - 冗余；正交化/合并/二选一。

9. **为什么 LightGBM 常打败深度模型？**
   - 表格/小样本/低信噪比；树模型更稳。

10. **什么时候用深度模型？**
    - 大样本/序列/图/文本；有明确结构。

11. **如何防过拟合？**
    - 时间切分/purge/embargo/多 seed/参数高原/DSR/PBO。

12. **标签 horizon 怎么选？**
    - 与持有期/交易规则匹配；不要用测试集选。

### 回测/统计

13. **前视偏差有哪些？**
    - 价格/财报/成分/统计/文本/LLM。

14. **幸存者偏差怎么处理？**
    - PIT 成分/含退市/调出强卖。

15. **为什么回测收益高实盘低？**
    - 前视/成本/撮合/容量/过拟合。

16. **DSR 是什么？**
    - 扣多重检验的 Sharpe；>0.95 才可信。

17. **PBO 是什么？**
    - 回测过拟合概率；CSCV。

18. **试了 1000 个因子，怎么判断？**
    - trials_n/DSR/FDR/样本外。

### 组合/风险

19. **为什么最小方差比均值方差稳？**
    - 不需要 μ；对估计误差更稳健。

20. **风险平价 vs 等权？**
    - 风险贡献均衡 vs 资金均衡。

21. **HRP 解决什么？**
    - 协方差求逆不稳定；层次聚类+递归二分。

22. **凯利怎么用？**
    - 上限；半凯利/1/4 凯利；p/b 估计误差。

23. **回撤怎么控制？**
    - 事前限额/事中监控/熔断/归因。

24. **相关性在危机中？**
    - 趋 1；分散失效；压力测试。

### 执行/微观

25. **T+1 怎么影响策略？**
    - 信号 T-1 出，T 开盘执行；不能当日卖。

26. **涨跌停/停牌怎么处理？**
    - 买不进/卖不出；顺延/放弃/fwd-fill。

27. **滑点怎么估？**
    - k×√(量/ADV)×σ；成本 ×1.5/×2。

### AI/治理

28. **LLM 在基金里能做什么？**
    - 研究/文本/代码/解释/复盘；不能下单/改限额。

29. **怎么防 Agent 自欺？**
    - 独立复算/PIT/沙盒/门禁/试验账本。

30. **A 级为空说明什么？**
    - 证据不足；纪律；不是失败。

---

## 2. 策略卡模板

```markdown
# 策略卡：<名称>
## 1. 一句话
## 2. 收益来源（beta/风格/α/执行）
## 3. 谁在亏钱/为什么持续
## 4. 数据与 PIT
## 5. 规则（信号/入场/出场/仓位）
## 6. 成本/容量
## 7. 失效条件（≥3）
## 8. 证据（本项目/论文）
## 9. 风险/熔断
## 10. 结论
```

---

## 3. 模型卡模板

```yaml
model_id: mdl_xxx
version: 1.0.0
family: lightgbm
features: alpha158 + event_v1
train_window: 2016-2024
valid_window: 2024-2025
test_window: 2025-2026
metrics:
  rank_ic: 0.041
  icir: 0.52
  sharpe: 1.42
  mdd: -0.118
  turnover: 4.2
  trades: 186
capacity: 300000000
gates:
  G1: pass
  G2: pass
  G3: pass
  G4: pending
  S2: pass
  S4: pass
  S6: pass
stats:
  trials_n: 47
  dsr: 0.31
  pbo: 0.22
verdict: B
owner: research
```

---

## 4. 投委会材料模板

```markdown
# 投委会：<基金/策略>
## 0. 结论（A/B/C + 条件 + 配资）
## 1. 一句话
## 2. 收益来源
## 3. 数据/PIT
## 4. 回测（4 窗/成本）
## 5. 稳健性（S2/S4/S6）
## 6. 统计（trials/DSR/PBO）
## 7. 组合（相关性/容量/风险）
## 8. 失败/熔断
## 9. 晋级计划
## 10. 反方观点
## 11. 答辩记录
## 12. 签字
```

---

## 5. 日/周/月报模板

### 日报

```markdown
# 日报 YYYY-MM-DD
## 1. 净值/收益/基准
## 2. 仓位/行业/集中度
## 3. 交易/费用/滑点
## 4. 风险事件/告警
## 5. 归因（市场/行业/风格/选股/执行）
## 6. 明日计划
```

### 周报

```markdown
# 周报 YYYY-WW
## 1. 收益/风险
## 2. 模型 IC/衰减
## 3. 相关性/拥挤
## 4. paper vs backtest
## 5. 改进项
```

### 月报

```markdown
# 月报 YYYY-MM
## 1. 收益/风险/回撤
## 2. 归因
## 3. 模型贡献
## 4. 配资/再平衡
## 5. 赛马/退役
## 6. 下月计划
```

---

## 6. 复盘卡模板

```markdown
# 复盘卡：<事件/策略>
## 1. 发生了什么
## 2. 预期 vs 实际
## 3. 归因
## 4. 根因
## 5. 教训
## 6. 改进项/负责人/截止
## 7. 记忆条目
```

---

## 7. Agent 角色卡模板

```yaml
agent_id: agt_research_01
role: research
goal: 提出可证伪假设
inputs: [papers, failures, data_capability]
outputs: [Hypothesis]
tools: [read, search, sim_query]
permissions: [observe, propose]
forbidden: [submit_order, update_ledger, set_allocation]
budget: {tokens: 100000, rounds: 30}
memory: [episodic, semantic]
eval: [schema_pass, evidence_trace, human_accept]
```

---

## 8. 数据契约模板

```yaml
dataset: csi300_pit
version: 1.2
fields: [code, date, weight, industry]
frequency: daily
time_semantics:
  event: close
  knowledge: close
  available: T+1 09:00
  valid: forever
source: local
license: internal
quality: {coverage: 0.99, missing: 0.01}
owner: data
```

---

## 9. 面试/答辩技巧

- 先结论，后证据；
- 数字优先；
- 主动说失效条件；
- 承认不知道；
- 不用“AI 说的”当证据；
- 敢给 C。

---

## 10. 下一步

- 想看公式：去 [10_toolbox/00_formulas_metrics.md](../17_quant_wiki/050_00_formulas_metrics.md)
- 想看清单：去 [10_toolbox/01_checklists.md](../17_quant_wiki/051_01_checklists.md)
- 想看模拟：去 [07_simulation/00_four_week_bootcamp.md](../17_quant_wiki/036_00_four_week_bootcamp.md)
- 想回到总目录：去 [README.md](../17_quant_wiki/000_README.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
