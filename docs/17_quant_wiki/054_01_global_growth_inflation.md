---
title: 11-01 · 全球增长与通胀：nowcast、surprise 与 regime 打分
part: 17_quant_wiki
order: 54
desc: 这一章解决：怎么用高频数据判断“增长/通胀现在是什么状态、未来 3–6 个月往哪走、市场定价了多少”。
origin: ai_quant_fund_know/11_topdown/01_global_growth_inflation.md
source: wiki
---
# 11-01 · 全球增长与通胀：nowcast、surprise 与 regime 打分

> 这一章解决：**怎么用高频数据判断“增长/通胀现在是什么状态、未来 3–6 个月往哪走、市场定价了多少”。**
> 不做“精确预测”，做**概率化 nowcast + 情景 + 赔率**。

---

## 1. 增长：看什么、怎么算

### 1.1 指标分层

| 层 | 指标 | 频率 | 领先性 |
|---|---|---|---|
| 领先 | PMI 新订单、消费者预期、信贷脉冲、收益率曲线 | 月/周 | 3–9 月 |
| 同步 | 工业产出、零售、就业、GDP | 月/季 | 0 |
| 滞后 | 失业率、CPI 服务、企业利润 | 月/季 | − |

### 1.2 一个简单的增长 nowcast

```text
GrowthScore = z(PMI_new_orders) + z(industrial_production)
            + z(retail_sales) + z(credit_impulse)
            − z(unemployment_change)
```

- z = 滚动标准化（只用历史，不用未来）；
- 权重可等权/回归/ PCA；
- 输出 −3~+3，>0 扩张，<0 收缩。

### 1.3 增长 surprise

```text
Surprise = 实际值 − 市场预期（或模型预测）
```

- 预期可用分析师一致预期/纽约联储 nowcast/自己模型；
- surprise 比“水平”更能驱动短期资产价格；
- 但要注意“预期已被定价”。

---

## 2. 通胀：看什么、怎么算

### 2.1 三层通胀

| 层 | 指标 | 含义 |
|---|---|---|
| 整体 | CPI/PPI |  headline |
| 核心 | core CPI/PCE | 剔除食品能源 |
| 服务/工资 | 房租、工资、超级核心 | 粘性 |

### 2.2 通胀 nowcast

```text
InflationScore = w1×CPI_yoy + w2×PPI_yoy + w3×wage_growth
               + w4×inflation_expectation + w5×commodity_mom
```

- 商品/运费/汇率是领先；
- 房租/工资是滞后但粘性；
- 通胀预期（breakeven/调查）重要。

### 2.3 通胀 regime

| Regime | 特征 | 资产 |
|---|---|---|
| 低通胀（<2%） | 需求弱/生产率高 | 股/债 |
| 温和（2–3%） | 正常 | 股/债/信用 |
| 高通胀（3–5%） | 需求强/供给紧 | 商品/通胀债/价值 |
| 滞胀（>5% + 增长弱） | 供给冲击 | 黄金/商品/短债 |

---

## 3. 增长 × 通胀四象限打分

```text
GrowthScore > 0, InflationScore < 0 → 复苏
GrowthScore > 0, InflationScore > 0 → 过热
GrowthScore < 0, InflationScore > 0 → 滞胀
GrowthScore < 0, InflationScore < 0 → 衰退
```

**注意**：
- 分数是连续的，不要硬切；
- 用概率（如 60% 复苏/30% 过热）；
- 每月更新，不用单月数据下结论。

---

## 4. 市场定价：别只看数据

| 资产 | 看什么 | 含义 |
|---|---|---|
| 股票 | ERP、PE、盈利预期 | 增长/通胀定价 |
| 债券 | 收益率、breakeven、term premium | 通胀/政策定价 |
| 商品 | 期限结构、库存 | 供需 |
| 黄金 | 实际利率、ETF 流向 | 机会成本/避险 |
| 美元 | 利差、避险 | 全球流动性 |
| 信用 | 信用利差 | 风险偏好 |

**规则**：
- 数据好 + 定价更满 → 不追；
- 数据差 + 定价更差 → 可能有反转；
- 看“边际变化”而不是“绝对水平”。

---

## 5. 一个可执行的月度流程

```text
1. 收集：PMI/CPI/PPI/就业/零售/工业/信贷/利率/信用/美元
2. 标准化：滚动 z-score（只用历史）
3. 打分：GrowthScore/InflationScore
4. 定 regime：四象限 + 概率
5. 看定价：ERP/收益率/信用利差/商品曲线
6. 定资产：超配/低配/对冲
7. 设触发：数据/价格/政策
8. 写 Regime Card
```

---

## 6. Regime Card 模板

```markdown
# Regime Card YYYY-MM

## 1. 增长
- PMI：
- 工业/零售：
- 信贷：
- 结论：↑/→/↓

## 2. 通胀
- CPI/PPI：
- 核心/工资：
- 预期：
- 结论：↑/→/↓

## 3. 政策/流动性
- 利率：
- QE/QT：
- 信用：
- 美元：

## 4. Regime
- 当前：复苏/过热/滞胀/衰退
- 概率：__%
- 依据：

## 5. 市场定价
- 股/债/商品/黄金/美元：

## 6. 资产偏好
- 超配：
- 低配：
- 对冲：

## 7. 触发/失效
- 如果____，则____。
```

---

## 7. 本项目可复用的数据/策略

| 数据/策略 | 路径 | 用途 |
|---|---|---|
| PMI/CPI/PPI/社融 | `ai_data_miner` akshare 中国宏观 | 中国 regime |
| FRED/OECD/BIS | `ai_data_miner` | 美国/全球 |
| `pmi_industry_rotation` | Type1 | 景气→行业 |
| `inflation_commodity` | Type1 | 通胀→商品 |
| `macro_quadrant_budget` | Type1 | 四象限配置 |
| `lgbm_macro_panel` | Type1 | 宏观面板 ML |

---

## 8. 常见错误

| 错误 | 修正 |
|---|---|
| 用单月数据定 regime | 3–6 月趋势 |
| 用修订后数据 | vintage/PIT |
| 忽略 surprise | 预期差 |
| 忽略定价 | 看 ERP/收益率 |
| 把“增长”当“股市” | 看盈利/估值/流动性 |
| 把“通胀”当“商品” | 看供需/库存/美元 |

---

## 9. 检查清单

- [ ] 增长/通胀指标齐吗？
- [ ] 滚动标准化？
- [ ] 算了 surprise？
- [ ] 定了 regime/概率？
- [ ] 看了市场定价？
- [ ] 定了资产偏好？
- [ ] 设了触发/失效？
- [ ] 写了 Regime Card？

---

## 10. 下一步

- 利率/流动性：去 [11_topdown/02_rates_curve_liquidity.md](../17_quant_wiki/055_02_rates_curve_liquidity.md)
- 汇率：去 [11_topdown/03_fx_capital_flows.md](../17_quant_wiki/056_03_fx_capital_flows.md)
- 国家：去 [11_topdown/04_country_screening.md](../17_quant_wiki/057_04_country_screening.md)
- 策略匹配：去 [11_topdown/08_regime_strategy_mapping.md](../17_quant_wiki/061_08_regime_strategy_mapping.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
