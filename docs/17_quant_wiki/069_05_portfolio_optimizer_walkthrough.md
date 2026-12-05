---
title: 12-05 · 组合优化实战：从信号到权重与约束
part: 17_quant_wiki
order: 69
desc: 这一章从代码层讲：怎么把模型分数变成目标权重、怎么加约束、怎么回测组合。
origin: ai_quant_fund_know/12_bottomup/05_portfolio_optimizer_walkthrough.md
source: wiki
---
# 12-05 · 组合优化实战：从信号到权重与约束

> 这一章从代码层讲：**怎么把模型分数变成目标权重、怎么加约束、怎么回测组合。**
> 目标：你能独立跑一个“信号 → 权重 → 组合回测”的闭环。

---

## 1. 组合层模块

| 模块 | 文件 | 作用 |
|---|---|---|
| 组合策略 | `engine/portfolio_policy.py` | 目标权重/约束 |
| 再平衡 | `engine/rebalance.py` | 调仓/换手 |
| 组合分配 | `ai_trading/portfolio/allocator.py` | 跨策略权重 |
| 20 种手法 | `ai_trading/ai_model_trading_method/common/weights.py` | MVO/ MinVar/HRP/ERC |
| 多因子组合 | `ai_trading_factors/mf_common/backtest.py` | TopK/加权 |

---

## 2. 从分数到权重

### 2.1 常见方法

| 方法 | 规则 | 适合 |
|---|---|---|
| TopK 等权 | 选前 K，等权 | 简单 |
| 分数加权 | softmax/线性 | 强弱分明 |
| 最小方差 | min w'Σw | 低波 |
| 风险平价 | 风险贡献相等 | 稳健 |
| HRP | 聚类+递归二分 | 高维 |
| Black-Litterman | 均衡+观点 | 有观点 |

### 2.2 代码示例（等权 TopK）

```python
def topk_weights(scores: pd.Series, k: int = 30) -> pd.Series:
    top = scores.nlargest(k).index
    w = pd.Series(0.0, index=scores.index)
    w[top] = 1.0 / k
    return w
```

### 2.3 代码示例（风险平价）

```python
import numpy as np

def risk_parity_weights(cov: np.ndarray, iters: int = 500) -> np.ndarray:
    n = cov.shape[0]
    w = np.ones(n) / n
    for _ in range(iters):
        mrc = cov @ w
        rc = w * mrc
        target = rc.mean()
        w *= (target / rc) ** 0.05
        w /= w.sum()
    return w
```

---

## 3. 约束

| 约束 | 代码/规则 |
|---|---|
| 单票上限 | `w = min(w, cap)` 再归一 |
| 行业上限 | 分组求和 ≤ cap |
| 现金下限 | `sum(w) <= 1 - cash` |
| 换手上限 | `sum|w - w_prev| <= limit` |
| 流动性 | `w_i * AUM <= 10% ADV` |
| 杠杆 | `sum|w| <= leverage` |

**注意**：
- 约束会改变风险预算；
- 约束后要重新归一/检查；
- 不要让优化器“绕过”约束。

---

## 4. 组合回测

### 4.1 流程

```text
每月/周：
  1. 更新分数/协方差
  2. 算目标权重
  3. 约束
  4. 生成订单
  5. 费用/滑点
  6. 记录
```

### 4.2 代码（项目）

```powershell
cd ai_invest\ai_trading\ai_model_trading_method
python common\runner.py --methods all --timing none --tag base
python common\runner.py --methods all --timing ma --tag ma
python common\runner.py --report-only --tag ma
```

### 4.3 组合层（portfolio）

```powershell
cd ai_invest\ai_trading\portfolio
python build_model_cards.py
python allocator.py
python combo_backtest.py
```

---

## 5. 本项目实测

| 方法 | 4 年累计 | 年化 | Sharpe | MDD |
|---|---:|---:|---:|---:|
| MinVar + 分数倾斜 | +51.1% | +10.9% | 0.76 | 14.8% |
| MinVar Top30 月频 | +45.0% | +9.8% | 0.67 | 19.7% |
| ERC | +27.2% | +6.2% | 0.35 | 29.5% |
| HRP Top30 | +24.1% | +5.6% | 0.42 | 19.2% |
| MVO | −17.8% | −4.8% | −0.20 | 46.5% |

**结论**：
- 风险模型定权 > 收益模型定权；
- 弱信号别做 MVO；
- 降换手/分散是最稳的改进。

---

## 6. 组合层权重（跨策略）

```python
# 反波动率 + 封顶
vol = returns.rolling(252).std()
raw = 1 / vol
w = raw / raw.sum()
w = w.clip(upper=0.25)
w = w / w.sum()
```

**规则**：
- 每月重估；
- 截尾 252 日；
- 单模型封顶（A≤40%/B≤25%）；
- 波动率目标降杠杆；
- 熔断。

---

## 7. 常见坑

| 坑 | 现象 | 修正 |
|---|---|---|
| 用弱信号做 MVO | 权重极端 | 风险模型 |
| 约束后不归一 | 权重和≠1 | 再归一 |
| 忽略换手 | 成本 | 约束/缓冲 |
| 忽略流动性 | 容量 | ADV |
| 协方差不稳 | 权重跳 | 收缩/滚动 |
| 过度集中 | 回撤 | 上限 |

---

## 8. 检查清单

- [ ] 分数/协方差 PIT？
- [ ] 权重和方法？
- [ ] 约束（单票/行业/现金/换手/流动性）？
- [ ] 再平衡/成本？
- [ ] 组合回测含费用？
- [ ] 风险预算/相关性？
- [ ] 熔断/压力测试？
- [ ] 归因？

---

## 9. 下一步

- 风险引擎：去 [12_bottomup/06_risk_engine_walkthrough.md](../17_quant_wiki/070_06_risk_engine_walkthrough.md)
- 执行 OMS：去 [12_bottomup/07_execution_oms_walkthrough.md](../17_quant_wiki/071_07_execution_oms_walkthrough.md)
- 组合方法：去 [04_portfolio_risk/01_portfolio_optimization_20.md](../17_quant_wiki/020_01_portfolio_optimization_20.md)
- 组合案例：去 [04_portfolio_risk/04_portfolio_cases.md](../17_quant_wiki/023_04_portfolio_cases.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
