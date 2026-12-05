---
title: 05-02 · DSR、PBO 与多重检验：怎么判断“不是运气”
part: 17_quant_wiki
order: 26
desc: 一句话：你试得越多，最好的那个越可能是运气。
origin: ai_quant_fund_know/05_evaluation/02_dsr_pbo_multiple_testing.md
source: wiki
---
# 05-02 · DSR、PBO 与多重检验：怎么判断“不是运气”

> 一句话：**你试得越多，最好的那个越可能是运气。**
> 这一章给三个工具：**DSR（deflated Sharpe）、PBO（回测过拟合概率）、FDR（假阳性控制）**，以及本项目真实的试验账本。

---

## 1. 为什么 Sharpe 1.5 可能是假的

假设真实 Sharpe = 0，你试了 N 个独立策略，取最大的那个。
它的期望 Sharpe 会随 N 增大而上升。

```text
E[max SR] ≈ sqrt(Var(SR)) × [(1−γ)Z^{-1}(1−1/N) + γZ^{-1}(1−1/(Ne))]
γ ≈ 0.5772（欧拉常数）
```

- N=1 → 期望 0；
- N=100 → 期望约 2.5×σ_SR；
- N=1000 → 更高。

> 所以“我试了 1000 个因子，最好的 Sharpe 1.5”本身不说明任何问题。

---

## 2. PSR：单个策略的概率

```text
PSR(SR*) = Z[ (SR − SR*) × sqrt(T−1) / sqrt(1 − γ3×SR + (γ4−1)/4×SR²) ]
```

- SR：观测 Sharpe；
- SR*：门槛；
- T：样本长度；
- γ3：偏度；
- γ4：峰度。

**含义**：真实 Sharpe 大于门槛的概率。

**注意**：
- 样本越短，PSR 越低；
- 负偏/肥尾会降低 PSR；
- 它不考虑“你试了多少次”。

---

## 3. DSR：扣掉“试错”的 Sharpe

```text
DSR = PSR(SR0)
SR0 = sqrt(Var(SR_trials)) × [(1−γ)Z^{-1}(1−1/N) + γZ^{-1}(1−1/(Ne))]
```

- N：独立试验次数；
- Var(SR_trials)：所有试验 Sharpe 的方差；
- SR0：在“真实 Sharpe=0”下，N 次试验的最大期望 Sharpe。

**DSR 的含义**：扣掉多重检验后，这个 Sharpe 仍然显著的概率。

**实践**：
- DSR > 0.95 才算“统计上可信”；
- 0.9–0.95 观察；
- <0.9 不能宣称显著。

---

## 4. PBO：回测过拟合概率

### 4.1 直觉

把收益序列切成 S 段，组合成“训练/测试”对；
在训练段选最好的策略，看它在测试段的排名。
如果经常低于中位数，说明选择过程过拟合。

### 4.2 CSCV 步骤

```text
1. 构造 T×N 收益矩阵（N 个策略）
2. 切成 S 段
3. 取 S/2 段做训练，剩下做测试
4. 训练段选最优，记录测试段排名
5. 重复所有组合
6. PBO = 测试段排名低于中位数的比例
```

- PBO ≈ 0：选择过程稳健；
- PBO ≈ 1：严重过拟合；
- 常用门槛 ≤0.5（越严越好）。

### 4.3 注意

- PBO 不检查回测本身是否正确（前视/成本）；
- 需要完整的试验矩阵；
- 隐藏试验会低估 PBO。

---

## 5. FDR：假阳性控制

```text
FDR = E[假阳性 / 所有阳性]
```

- 试 100 个因子，10 个“显著”，其中 8 个是假的 → FDR 80%；
- 目标 FDR ≤10%；
- 用 Benjamini-Hochberg 等方法。

---

## 6. 试验账本（trial ledger）

每试一个配置，登记：
```json
{
  "trial_id": "m3_gru_hinge_w4",
  "config_sha256": "...",
  "window": "W4",
  "sharpe": 0.87,
  "mdd": -0.14,
  "turnover": 12.3,
  "status": "completed",
  "note": "negative result kept"
}
```

**规则**：
- 包括失败的试验；
- 包括调试/烟测（单独账本）；
- 不能删除；
- 跨窗合并算 DSR；
- 逐窗指标算 PBO。

---

## 7. 本项目真实结果

### 7.1 四轮 424 次试验

- 第一轮 204；
- 第二轮 28；
- 二轮复核 48；
- 第三轮 20；
- 三轮复核 40；
- 第四轮 20+40；
- `gru_band` 复核 24。

### 7.2 15 个账本 best-arm DSR

| 账本 | best-arm DSR |
|---|---:|
| m3_half | **0.72**（最高） |
| 其他 | 0.34–0.72 |
| 全部 | **<0.95** |

**结论**：
> 现有证据只能支持“值得进 G1 小资金验证”，不能支持“可实盘”。
> 这是统计现实，不是失败。

### 7.3 8 窗复核的反例

- `h21`：4/4 窗过 anytime，但 8 窗只有 4/8 → 撤回；
- `gru_band`：4/4 → 4/8 → 降级；
- `rg_mom_ema`：四门槛全过，但 8 窗 6/8、MDD +4.2pp → 最接近可部署，但仍需 G1。

**教训**：
> **4 窗 anytime-valid 通过 ≠ 稳健；8 窗/多协议复核才是真相。**

---

## 8. 一个“防自欺”的工作流

```text
1. 预注册假设/指标/门槛
2. 记录所有试验（含失败）
3. 样本内/验证/测试严格分段
4. 计算 PSR/DSR/PBO/FDR
5. 8 窗/多市场复核
6. 样本外/新数据验证
7. 只把 DSR>0.95 的送 G1
```

---

## 9. 常见误区

| 误区 | 真相 |
|---|---|
| “Sharpe 1.5 就是好” | 可能只是试得多 |
| “DSR 过了就能实盘” | 还要过 G6–G11 |
| “PBO 低就没过拟合” | 还要查前视/成本 |
| “试验越少越好” | 不是；要**记录**，不是隐藏 |
| “样本外一次就够” | 要多次/多市场/多 regime |

---

## 10. 检查清单

- [ ] 我登记了所有试验吗？
- [ ] 我算了 PSR/DSR 吗？
- [ ] 我算了 PBO 吗？
- [ ] 我控制了 FDR 吗？
- [ ] 我做了 8 窗/多市场复核吗？
- [ ] 我有样本外/新数据验证吗？
- [ ] 我没有删失败试验吗？
- [ ] 我没有用 DSR 当“调参目标”吗？

---

## 11. 下一步

- 想看稳健/准入：去 [05_evaluation/03_robustness_admission_attribution.md](../17_quant_wiki/027_03_robustness_admission_attribution.md)
- 想看负结果：去 [05_evaluation/04_negative_results_retirement.md](../17_quant_wiki/028_04_negative_results_retirement.md)
- 想看项目试验账本：去 `ai_invest/ai_trading_models_improve/output/`
- 想看论文：去 [09_papers/00_literature_map.md](../17_quant_wiki/047_00_literature_map.md)
