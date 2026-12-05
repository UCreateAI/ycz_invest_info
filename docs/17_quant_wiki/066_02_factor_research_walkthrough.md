---
title: 12-02 · 因子研究实战：从表达式到 IC 报告
part: 17_quant_wiki
order: 66
desc: 这一章从代码层讲：一个因子怎么算、怎么验、怎么判断能不能用。
origin: ai_quant_fund_know/12_bottomup/02_factor_research_walkthrough.md
source: wiki
---
# 12-02 · 因子研究实战：从表达式到 IC 报告

> 这一章从代码层讲：**一个因子怎么算、怎么验、怎么判断能不能用。**
> 目标：你能独立写一个因子、算 IC/ICIR、做分年/相关性/换手检查。

---

## 1. 因子研究的五步

```text
1. 写表达式/代码
2. 算因子值（PIT）
3. 算 IC/RankIC
4. 分年/分 regime/相关性/换手
5. 决定：入库/观察/淘汰
```

---

## 2. 代码位置

| 功能 | 文件 |
|---|---|
| 因子库 | `ai_invest/ai_trading_quant/common/factor_lib.py` |
| 因子帧/IC | `ai_invest/ai_trading_factors/mf_common/factors.py` |
| 因子 IC 脚本 | `ai_invest/ai_trading_quant/factor_ic.py` |
| 因子库文档 | `ai_invest/ai_trading_quant/design/02_因子库.md` |
| 多因子模型 | `ai_invest/ai_trading_factors/models/registry.py` |
| alpha101/gtja191 | `ai_invest/ai_trading/ai_factors/` |

---

## 3. 一个因子示例：20 日动量

```python
import pandas as pd
# df: index=date, columns=code, values=close
mom20 = df / df.shift(20) - 1
# 截面 rank
rank = mom20.rank(axis=1, pct=True)
# 未来 5 日收益
fwd5 = df.shift(-5) / df - 1
# RankIC 序列
ic = rank.corrwith(fwd5, axis=1, method='spearman')
print('RankIC mean', ic.mean(), 'ICIR', ic.mean()/ic.std())
```

**注意**：
- `shift(-5)` 只在研究时用；实盘特征不能用未来；
- 要按交易日/停牌对齐；
- 要按 PIT 成分过滤。

---

## 4. 因子预处理

| 步骤 | 目的 | 代码 |
|---|---|---|
| 去极值 | 防异常 | `clip(quantile(0.01), quantile(0.99))` |
| 标准化 | 可比 | `(x - mean)/std` 或 `rank(pct=True)` |
| 中性化 | 剥离行业/市值 | 回归残差 |
| 缺失 | 保留信息 | 树模型可处理 |
| 对齐 | 交易日/停牌 | reindex |

**坑**：
- 用全样本均值/方差 → 泄漏；
- 用未来行业/成分 → 泄漏；
- 用未来价格 → 前视。

---

## 5. IC/ICIR 报告

### 5.1 指标

```text
IC = corr(factor_t, fwd_ret_t)
RankIC = corr(rank(factor_t), rank(fwd_ret_t))
ICIR = mean(IC) / std(IC)
```

### 5.2 分年/分 regime

| 年 | RankIC | ICIR | 覆盖 |
|---|---:|---:|---:|
| 2022 | 0.03 | 0.4 | 95% |
| 2023 | 0.02 | 0.3 | 96% |
| 2024 | 0.05 | 0.6 | 97% |
| 2025 | 0.01 | 0.1 | 95% |
| 2026 | 0.04 | 0.5 | 96% |

**判断**：
- 4/5 年同号；
- 最差年不能为负太多；
- 覆盖 ≥80%；
- 与现有因子 ≤0.7。

### 5.3 换手

```python
turnover = rank.diff().abs().mean()  # 粗略
```

- 换手高 → 成本高；
- 用持有期/缓冲区降换手。

---

## 6. 因子相关性

```python
corr = factor_df.corr(method='spearman')
# 与库内因子最大相关
max_corr = corr.drop(columns=[new_factor]).max().max()
```

- >0.7 → 冗余；
- 正交化/合并/二选一；
- 但正交化可能损失经济含义。

---

## 7. 一个因子体检模板

```markdown
# 因子体检：<name>

## 1. 定义
- 公式：
- 数据：
- 方向：

## 2. 覆盖
- 全样本：
- 分年：

## 3. IC
- RankIC：
- ICIR：
- 分年：

## 4. 相关性
- 最大相关：
- 与谁：

## 5. 换手/成本
- 换手：
- 成本：

## 6. 结论
- 入库/观察/淘汰：
- 理由：
```

---

## 8. 本项目真实因子结果

| 因子/库 | 结果 | 教训 |
|---|---|---|
| Alpha158 | 通用宽库，后段 regime 专家 | 不是万能 |
| 35 因子（b35m） | HierarchyE2E 上优于 alpha158 | 精选 > 堆量 |
| GTJA191 | 185 条只有 14 条过三关 | 大部分无效 |
| 低波 | 4 年 +47.2% | 有效 |
| 价值+质量 | +34.6% | 有效但慢 |
| 12-1 动量 | 负 | A 股不稳 |
| 短期反转 | 负 | 成本吃掉 |

---

## 9. 常见坑

| 坑 | 现象 | 修正 |
|---|---|---|
| 未来函数 | IC 高 | 审计 |
| 全样本标准化 | 泄漏 | 训练窗 |
| 幸存者 | 高估 | PIT |
| 多重检验 | 假显著 | DSR |
| 换手高 | 成本 | 降频 |
| 相关高 | 冗余 | 正交/合并 |

---

## 10. 检查清单

- [ ] 公式/方向/数据？
- [ ] PIT？
- [ ] 覆盖 ≥80%？
- [ ] RankIC ≥0.02、ICIR ≥0.3？
- [ ] 分年同号？
- [ ] 相关 ≤0.7？
- [ ] 换手/成本？
- [ ] 结论/记录？

---

## 11. 下一步

- 模型训练：去 [12_bottomup/03_model_training_walkthrough.md](../17_quant_wiki/067_03_model_training_walkthrough.md)
- 回测引擎：去 [12_bottomup/04_backtest_engine_walkthrough.md](../17_quant_wiki/068_04_backtest_engine_walkthrough.md)
- 因子库：去 [03_strategy/00_selection_tree_multifactor.md](../17_quant_wiki/012_00_selection_tree_multifactor.md)
- 项目报告：去 [08_project/02_backtest_index.md](../17_quant_wiki/045_02_backtest_index.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
