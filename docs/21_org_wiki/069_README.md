---
title: 数据目录 · orgmetrics2024.csv
part: 21_org_wiki
order: 69
desc: 这是 12dataappendix.md 的机器可读版本。
origin: financial_org/data/README.md
source: wiki
---
# 数据目录 · org_metrics_2024.csv

> 这是 [`12_data_appendix.md`](../21_org_wiki/013_12_data_appendix.md) 的机器可读版本。
> 所有数字为 **2024 财年（或最近完整财年）公开财报/公开报道的取整与量级**，不是审计数据；使用前请以最新 10-K/年报核对。

---

## 1. 文件

| 文件 | 内容 |
|---|---|
| `org_metrics_2024.csv` | 机构级指标：营收、净利润、AUM、员工、置信度、来源 |
| `org_trends_2020_2024.csv` | 2020–2024 趋势：七家上市机构的营收/净利润/AUM |
| `README.md` | 字段说明、口径、更新方法 |

---

## 2. 字段

| 字段 | 含义 | 单位/格式 |
|---|---|---|
| `org` | 机构名（中文/英文） | 字符串 |
| `type` | 类型 | `asset_manager` / `alternatives` / `investment_bank` / `universal_bank` / `hedge_fund` / `market_maker` / `quant_private_fund` / `ai_fintech` / `fintech_data` / `insurance_holding` |
| `country` | 总部国家/地区 | ISO 2 字母 |
| `fiscal_year` | 财年 | 整数 |
| `currency` | 货币 | USD/EUR/GBP/CNY |
| `revenue_bn` | 营收（十亿） | 数值；空=未披露 |
| `net_income_bn` | 净利润（十亿） | 数值；空=未披露 |
| `aum_bn` | 管理资产（十亿） | 数值；空=不适用/未披露 |
| `employees` | 员工数 | 整数；空=未披露 |
| `confidence` | 置信度 | `high` / `medium` / `low` |
| `source` | 来源 | 10-K/年报/公开报道/招股书 |
| `notes` | 备注 | 口径/一次性项目/特殊说明 |

---

## 3. 置信度规则

| 置信度 | 含义 | 典型来源 |
|---|---|---|
| `high` | 公开财报明确、可复核 | 10-K、20-F、年报 |
| `medium` | 公开报道/分部估算，量级可信 | 业绩公告、行业报告 |
| `low` | 私有公司/口径差异大 | 媒体转述、行业估算 |

---

## 4. 三条使用规则

1. **不要跨币种直接比**：欧元/美元/英镑先统一汇率，并标注汇率日期。
2. **不要跨口径直接比**：AUM、收入、净利润、市值是四个数；银行净利润含净息差，资管不含。
3. **不要忽略一次性项目**：出售资产、诉讼、重组、股权激励、无形资产摊销都会扭曲单年利润。

---

## 5. 更新方法

```text
① 从公司 IR/ SEC EDGAR 下载最新 10-K/年报
② 找营收、净利润、AUM、员工（分部/合并口径）
③ 统一货币与单位（十亿）
④ 标注置信度、来源、一次性项目
⑤ 写入 CSV，校验列数/空值
⑥ 与上一年对比，检查异常（±30% 以上要写备注）
```

---

## 6. 快速计算

```text
净利率 = net_income_bn / revenue_bn
平均费率 ≈ revenue_bn / aum_bn（仅资管；另类含 carry，不是纯费率）
AUM/员工 = aum_bn / employees（注意单位）
```

---

> **免责声明**：本目录数据仅用于研究商业模式，不构成投资建议；数字可能随时间/口径变化，请以公司最新披露为准。

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
