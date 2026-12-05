---
title: 12-10 · 从模型到基金：一个模型的“成人礼”
part: 17_quant_wiki
order: 74
desc: 这一章把“自下而上”走完：一个模型从代码/回测，到进组合、拿配资、上模拟盘，要过哪些关。
origin: ai_quant_fund_know/12_bottomup/10_bottomup_to_fund_case.md
source: wiki
---
# 12-10 · 从模型到基金：一个模型的“成人礼”

> 这一章把“自下而上”走完：**一个模型从代码/回测，到进组合、拿配资、上模拟盘，要过哪些关。**
> 用本项目一个 B 级模型做示例（教学，不构成投资建议）。

---

## 1. 起点：一个模型产物

假设你有一个 LightGBM 模型：

```text
model_id: mdl_lgbm_a158_v3
train: 2019-2024
valid: 2024-2025
test: 2025-2026
rank_ic: 0.041
icir: 0.52
sharpe: 0.87
mdd: -0.14
turnover: 12x
```

---

## 2. 第一步：模型卡

```yaml
model_id: mdl_lgbm_a158_v3
version: 3.1.0
family: lightgbm
features: alpha158
train_window: 2019-2024
valid_window: 2024-2025
test_window: 2025-2026
metrics:
  rank_ic: 0.041
  icir: 0.52
  sharpe: 0.87
  mdd: -0.14
  turnover: 12
capacity: 300000000
owner: research
status: candidate
```

**检查**：
- 数据/PIT；
- 标签/切分；
- 多 seed；
- 消融；
- 分窗。

---

## 3. 第二步：回测

```text
4 窗 walk-forward
T-1 信号 → T 开盘
费用 0/10/20bps
涨跌停/停牌/ADV
分窗/分年
```

**输出**：
- 年化/Sharpe/MDD；
- 换手/费用；
- 单笔占比；
- 分窗。

**示例**：年化 13.3%、Sharpe 0.87、MDD 14.0%、8/10 模型跑赢基准。

---

## 4. 第三步：稳健性

| 检查 | 结果 |
|---|---|
| S2 分窗 | 4/4 正 |
| S4 滑点 | 20bps 保持 ≥60% |
| S6 参数高原 | ≥0.5 |
| 多 seed | Sharpe 方差小 |
| 消融 | 有增量 |

**不通过**：
- 参数针尖；
- 单 seed；
- 成本吃掉；
- 分窗不稳。

---

## 5. 第四步：统计审计

```text
trials_n: 47
DSR: 0.31
PBO: 0.22
FDR: 0.08
```

**注意**：
- DSR <0.95 → 不能宣称显著；
- 只能进 G1 小资金验证；
- 不是“可实盘”。

---

## 6. 第五步：组合

```text
与现有策略相关性？
容量？
风险预算？
单策略上限？
```

**示例**：
- 与趋势相关 0.2；
- 与债券 −0.1；
- 容量 3 亿；
- 配 20%。

---

## 7. 第六步：准入评级

| 门禁 | 结果 |
|---|---|
| G1 正收益正 Sharpe | pass |
| G2 MDD ≤25% | pass |
| G3 单笔 ≤50% | pass |
| G4 PIT 审计 | pass |
| S1 ≥50 笔 | pass |
| S2 ≥3/4 窗 | pass |
| S3 熊窗超额 | pass |
| S4 滑点 | pass |
| S5 逻辑 | pass |
| S6 参数高原 | pass |

**评级**：B（Sharpe 0.87 <1.0，或 DSR 不足）。

---

## 8. 第七步：模拟盘

```text
≥3 个月
≥30 笔
跟踪误差 <5pp/月
执行偏差可解释
无 P1 事故
```

**通过** → 小资金。

---

## 9. 第八步：小资金

```text
≤20% 总资金
2–3 个月
实际 Sharpe ≥ 模拟×0.7
滑点偏差 <30%
无事故
```

**通过** → 正式配资。

---

## 10. 第九步：正式配资

```text
单策略上限
风险预算
熔断
归因
季度复核
```

---

## 11. 退役

| 触发 | 动作 |
|---|---|
| IC 衰减 >30% | watch |
| 回撤超限 | 降权 |
| 拥挤 | 降权 |
| 容量 | 缩小 |
| 替代 | 退役 |

**葬礼**：归因/教训/归档/记忆。

---

## 12. 一页纸流程

```text
模型卡 → 回测 → 稳健性 → 统计 → 组合 → 准入
  → 模拟 → 小资金 → 正式 → 监控 → 退役
```

---

## 13. 常见失败

| 失败 | 原因 | 修正 |
|---|---|---|
| 回测好实盘差 | 前视/成本 | PIT/成本 |
| 组合不增 | 相关性高 | 分散 |
| 容量不足 | 小盘 | 缩小 |
| 模拟≠实盘 | 执行 | 对账/切片 |
| 退役不及时 | 舍不得 | 规则 |

---

## 14. 检查清单

- [ ] 模型卡？
- [ ] 回测 4 窗/成本？
- [ ] S2/S4/S6？
- [ ] trials/DSR/PBO？
- [ ] 组合相关性/容量？
- [ ] A/B/C？
- [ ] 模拟/小资金？
- [ ] 监控/退役？

---

## 15. 下一步

- 检查清单：去 [12_bottomup/11_bottomup_checklists.md](../17_quant_wiki/075_11_bottomup_checklists.md)
- 自上而下：去 [11_topdown/00_topdown_framework.md](../17_quant_wiki/053_00_topdown_framework.md)
- 治理：去 [05_evaluation/03_robustness_admission_attribution.md](../17_quant_wiki/027_03_robustness_admission_attribution.md)
- 项目模型：去 [08_project/01_data_model_strategy_assets.md](../17_quant_wiki/044_01_data_model_strategy_assets.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
