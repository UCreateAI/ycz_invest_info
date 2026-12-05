---
title: 11-10 · 自上而下检查清单、数据字典与决策日志
part: 17_quant_wiki
order: 63
desc: 这一章把“自上而下”变成可执行动作：每层检查什么、数据在哪、决策怎么留痕。
origin: ai_quant_fund_know/11_topdown/10_topdown_checklists.md
source: wiki
---
# 11-10 · 自上而下检查清单、数据字典与决策日志

> 这一章把“自上而下”变成可执行动作：**每层检查什么、数据在哪、决策怎么留痕。**
> 建议打印/复制到你的投研模板里。

---

## 1. 逐层检查清单

### 1.1 宏观层

- [ ] 增长：PMI/工业/零售/就业/信贷？
- [ ] 通胀：CPI/PPI/核心/工资/预期？
- [ ] 政策：利率/QE/财政？
- [ ] 流动性：央行/ M2/美元/信用/VIX？
- [ ] 地缘：贸易/军事/制裁/资源？
- [ ] 市场定价：ERP/收益率/信用利差/商品曲线？
- [ ] regime + 概率？
- [ ] 情景/触发/失效？

### 1.2 国家层

- [ ] 六张表（增长/通胀/政策/外部/结构/市场）？
- [ ] 打分/边际变化？
- [ ] 估值/动量？
- [ ] 可交易工具？
- [ ] 汇率/对冲？
- [ ] 容量/流动性？
- [ ] 制裁/管制/税务？
- [ ] 结论（超配/低配/回避）？

### 1.3 资产层

- [ ] 股/债/商品/黄金/现金/海外？
- [ ] 收益来源/风险？
- [ ] 估值/赔率？
- [ ] 相关性？
- [ ] 容量/成本？
- [ ] SAA/TAA？
- [ ] 风险预算？
- [ ] 压力测试？

### 1.4 行业层

- [ ] 景气/价格/库存？
- [ ] 宏观驱动？
- [ ] 产业链瓶颈/利润？
- [ ] 估值/盈利修正？
- [ ] 资金/动量？
- [ ] 工具/容量？
- [ ] 集中度/政策？
- [ ] 失效？

### 1.5 策略层

- [ ] regime 匹配？
- [ ] 历史表现/分窗？
- [ ] 成本/容量？
- [ ] 相关性？
- [ ] 参数/稳健性？
- [ ] 准入评级？
- [ ] 仓位/熔断？
- [ ] 失效？

### 1.6 组合层

- [ ] 目标波动/MDD？
- [ ] 风险预算/风险贡献？
- [ ] 单资产/单策略/单票上限？
- [ ] 相关性（滚动/尾部）？
- [ ] 再平衡/成本？
- [ ] 压力测试？
- [ ] 熔断/现金？
- [ ] 归因？

---

## 2. 数据字典（常用宏观序列）

> 本项目 `ai_data_miner` 的 `dim_series.series_id` 示例；具体以 `cli list` 为准。

| 主题 | series_id 示例 | 频率 |
|---|---|---|
| 中国 CPI | `akshare:china_macro:cpi_yoy` | 月 |
| 中国 PPI | `akshare:china_macro:ppi_yoy` | 月 |
| 中国 PMI | `akshare:china_macro:pmi` | 月 |
| 中国 M2 | `akshare:china_macro:m2_yoy` | 月 |
| 中国社融 | `akshare:china_macro:tsf` | 月 |
| 美国 10Y | `fred:macro:DGS10` | 日 |
| 美国 2Y | `fred:macro:DGS2` | 日 |
| 美国 CPI | `fred:macro:CPIAUCSL` | 月 |
| 布伦特 | `fred:macro:DCOILBRENTEU` | 日 |
| 美元指数 | `fred:macro:DTWEXBGS` | 日 |
| 信用利差 | `fred:macro:BAMLH0A0HYM2` | 日 |
| VIX | `fred:macro:VIXCLS` | 日 |
| 中国 10Y | `akshare:cn_yield:10y` | 日 |
| 美国 10Y（akshare） | `akshare:cn_yield:us10y` | 日 |

**查询示例**：

```sql
SELECT s.name, o.date, o.value
FROM obs_series o JOIN dim_series s USING(series_id)
WHERE s.series_id IN ('akshare:china_macro:cpi_yoy','fred:macro:DGS10')
  AND o.date >= '2015-01-01'
ORDER BY o.date;
```

---

## 3. 决策日志（Decision Log）模板

```yaml
decision_id: dec_20261117_001
as_of: 2026-11-17
owner: pm
type: regime|country|asset|sector|strategy|portfolio|risk
inputs:
  data_version: eco_miner_20261117
  indicators: [pmi, cpi, dgs10, vix]
  market_pricing: {erp: 0.05, credit_spread: 0.04}
view:
  regime: range
  probability: 0.5
  assets: {equity: neutral, bond: overweight, gold: overweight}
actions:
  - {asset: bond, from: 0.35, to: 0.40}
  - {asset: commodity, from: 0.10, to: 0.05}
constraints:
  max_single: 0.50
  max_deviation: 0.20
  min_cash: 0.05
triggers:
  add: "CPI < 2% and PMI < 50"
  cut: "CPI > 3% or credit spread > 5%"
invalidation: "inflation re-accelerates or liquidity crisis"
evidence:
  - {source: fred, series: DGS10, date: 2026-11-14, value: 4.1}
  - {source: akshare, series: cpi_yoy, date: 2026-10-31, value: 1.8}
status: proposed|approved|rejected|executed
approver: investment_committee
```

---

## 4. 输出模板清单

| 输出 | 频率 | 负责人 |
|---|---|---|
| Regime Card | 月 | 宏观 |
| Country Scorecard | 月/季 | 研究 |
| Asset Map | 月 | PM |
| Sector Map | 月 | 行业 |
| Strategy Matrix | 月/季 | 研究/组合 |
| Target Portfolio | 月 | 组合 |
| Risk Plan | 月 | 风控 |
| Decision Log | 每次 | PM |
| Attribution | 月 | 归因 |
| Postmortem | 事件后 | PM/风控 |

---

## 5. 复盘节奏

| 周期 | 看什么 |
|---|---|
| 每日 | 净值/仓位/交易/风险事件 |
| 每周 | 宏观/市场/相关性/模型 IC |
| 每月 | 归因/策略/配置/再平衡 |
| 每季 | regime/国家/行业/策略赛马 |
| 每年 | SAA/架构/数据源/合规 |

---

## 6. 常见“形式主义”检查

- 你的 Regime Card 有概率吗？
- 你的观点有“市场定价”吗？
- 你的 TAA 有约束吗？
- 你的策略和 regime 匹配吗？
- 你的风险预算有数字吗？
- 你的失效条件可执行吗？
- 你的决策日志能重放吗？

---

## 7. 下一步

- 自下而上：去 [12_bottomup/00_bottomup_framework.md](../17_quant_wiki/064_00_bottomup_framework.md)
- 总目录：去 [README.md](../17_quant_wiki/000_README.md)
- 学习路径：去 [00_learning_path.md](../17_quant_wiki/001_00_learning_path.md)
- 检查清单：去 [10_toolbox/01_checklists.md](../17_quant_wiki/051_01_checklists.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
