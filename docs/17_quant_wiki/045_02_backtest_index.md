---
title: 08-02 · 关键回测结果索引（真实数字）
part: 17_quant_wiki
order: 45
desc: 这一章是“查数”的地方：哪个报告有什么数字、什么口径、能怎么用。
origin: ai_quant_fund_know/08_project/02_backtest_index.md
source: wiki
---
# 08-02 · 关键回测结果索引（真实数字）

> 这一章是“查数”的地方：**哪个报告有什么数字、什么口径、能怎么用。**
> 所有数字来自本项目报告，默认扣费/T+1/含约束；不同系列不可直接横比。

---

## 1. 模型总排名

**文件**：`ai_invest/ai_trading/doc/models_eval/08_模型排名总榜.md`

- 104 个模型/配置；
- 综合分 = 40×min(Sharpe/2,1) + 25×clamp((0.35−|MDD|)/0.30) + 20×正窗 + 15×min(年化/30%,1)；
- 治理：A=0、B=6、C=11。

### Top 10（节选）

| 模型 | 年化 | Sharpe | MDD | 综合分 | 准入 |
|---|---:|---:|---:|---:|---|
| 债券×股 50/50 | +9.4% | 2.04 | 2.7% | 89.7 | 未建卡 |
| 债券 B3 定尺 3% | +6.0% | 1.65 | 3.7% | 76.0 | 未建卡 |
| sm_tsmom_l60 | +26.4% | 1.42 | 18.4% | 75.5 | B |
| 债券 B2 定尺 3% | +10.5% | 1.66 | 9.8% | 74.4 | 未建卡 |
| 债券 B2 曲线轮动 | +7.2% | 1.40 | 6.4% | 70.4 | 未建卡 |
| BroadUniverse MLP/MV T50 | +13.8% | 1.03 | 12.6% | 66.1 | 未建卡 |
| mt_lgbm_a158_cd5 | +39.6% | 1.29 | 29.6% | 65.3 | C |
| BroadUniverse MLP/RP T5 | +15.9% | 1.02 | 15.4% | 64.8 | 未建卡 |
| hier_b35m_resmlp | +15.6% | 0.97 | 14.0% | 64.8 | B |
| 债券 B2E3 固定杠杆 | +20.0% | 1.29 | 20.0% | 63.3 | 未建卡 |

---

## 2. A 股多因子

**文件**：`ai_invest/ai_trading/doc/backtest/2026-11-17_多因子选股13_全指标总表.md`

| 模型 | 累计 | 年化 | Sharpe | MDD | 月度胜率 |
|---|---:|---:|---:|---:|---:|
| LightGBM 多因子融合 | +64.6% | +13.3% | 0.87 | 14.0% | 55.1% |
| 低波/低振幅 | +47.2% | +10.2% | 0.77 | 14.1% | 53.1% |
| 价值+质量 | +34.6% | +7.8% | 0.52 | 15.6% | 51.0% |
| 沪深300 | +6.7% | +1.7% | 0.10 | 24.8% | — |

---

## 3. 33 策略工程

**目录**：`ai_invest/ai_trading/doc/backtest/2026-11-17_多因子选股*.md`

- 53 个因子；
- 33 策略；
- 4 窗 walk-forward；
- 统一 T+1/费用/涨跌停/停牌/ADV。

---

## 4. 历史基金 28 策略

**文件**：`ai_invest/ai_trading/doc/backtest/2026-11-17_历史基金思想_全球资产_4年回测_总表.md`

### 最佳

| 策略 | 年化 | Sharpe | MDD | 结论 |
|---|---:|---:|---:|---|
| thorp_pairs | +15.2% | 1.52 | 7.4% | 配对有效 |
| taleb_barbell | +6.3% | 1.40 | 3.8% | 尾部保护 |
| browne_permanent | +12.8% | 1.38 | 8.6% | 永久组合 |
| moreira_muir_vol | +16.5% | 1.33 | 13.7% | 波动率管理 |
| bridgewater_risk_parity | +12.0% | 1.30 | 8.0% | 风险平价 |
| antonacci_gem | +18.9% | 1.29 | 19.1% | 双动量 |
| dalio_all_weather | +9.1% | 0.93 | 11.7% | 全天候 |

### 最差

| 策略 | 年化 | Sharpe | MDD | 教训 |
|---|---:|---:|---:|---|
| oneil_canslim | −4.7% | −0.17 | 34.4% | 美股规则不能照搬 |
| minervini_sepa | −8.3% | −0.20 | 47.4% | 周频突破成本高 |
| residual_momentum | −5.0% | −0.32 | 30.3% | A 股失效 |

---

## 5. 全球资产 Type-1（25 策略）

**文件**：`ai_invest/ai_trading/doc/backtest/2026-11-17_全球资产Type1_07_全策略总表_4年回测.md`

| 策略 | 年化 | Sharpe | MDD |
|---|---:|---:|---:|
| real_yield_gold | +14.2% | 1.66 | 7.5% |
| dollar_em_transmission | +13.6% | 1.26 | 11.3% |
| inflation_commodity | +9.9% | 1.20 | 14.3% |
| curve_steepener_banks | +9.6% | 1.10 | 12.1% |
| credit_risk_appetite | +9.7% | 1.07 | 14.8% |
| pmi_industry_rotation | +9.0% | 0.81 | 14.4% |
| copper_gold_cycle | +11.5% | 1.04 | 14.9% |
| dual_momentum_global | +17.8% | 1.34 | 11.0% |
| barbell_tail | +8.3% | 1.38 | 4.6% |
| vol_target_spy | +12.7% | 1.18 | 11.6% |
| crypto_tsmom | +16.5% | 0.63 | 25.4% |
| lgbm_macro_panel | +11.5% | 1.03 | 11.4% |

**负结果**：`china_credit_impulse` −1.9%、Sharpe −0.24。

---

## 6. 全球 16 国 × 9 资产

**文件**：`ai_invest/ai_trading/doc/backtest/2026-11-16_全球资产排名与模型改进_v2.md`

- 46 节点、29 模型、1449 次运行；
- 国家稳健 Sharpe：TW 0.92、US 0.67、CH 0.54、SG 0.52、JP 0.49、KR 0.47、CN 0.24；
- 资产稳健 Sharpe：商品 0.74、股票 0.57、股票 ETF 0.36、股指 0.36、债券 0.29、加密 −0.05、REITs −0.08、外汇 −0.22、期货 −0.22；
- DSR ≥0.95 只有 3/46；
- 组合 Sharpe ~2.0。

---

## 7. 债券

**文件**：`ai_invest/ai_trading/doc/backtest/2026-11-12_债券系列_4年回测_100万本金示例.md`

| 策略 | 年化 | Sharpe | MDD |
|---|---:|---:|---:|
| B2 门控 + 定尺 3% | +10.5% | 1.66 | 9.8% |
| B3 门控 + 定尺 3% | +6.0% | 1.65 | 3.7% |
| B2E3 固定杠杆 | +20.0% | 1.29 | 20.0% |
| B1 LGBM | +1.1% | 0.32 | 7.5% |

---

## 8. 股指期货

**文件**：`ai_invest/ai_trading/stock_index_futures/out/final_summary.md`

| 策略 | 年化 | Sharpe | MDD |
|---|---:|---:|---:|
| E2 逆波动率 | +7.3% | 1.02 | 6.8% |
| sif_final_carryw | +7.3% | 0.66 | 9.5% |
| 趋势 LGBM | +7.0% | 0.53 | 20.9% |
| 杠杆 3× | — | 0.61 | — |

---

## 9. 外汇

**文件**：`ai_invest/ai_trading/FX_models/`

| 策略 | 年化 | Sharpe | MDD |
|---|---:|---:|---:|
| xsmomcarry | +5.9% | 0.47 | 11.0% |
| carry 逐对 | +1.1% | 0.23 | 5.3% |
| momentum 逐对 | −3.5% | −0.69 | 10.3% |

---

## 10. 宏观

**文件**：`ai_invest/ai_trading/macro_models/`

| 策略 | 年化 | Sharpe | MDD |
|---|---:|---:|---:|
| M6 跨资产旗舰 | +9.0% | 1.14 | 5.2% |
| M5 对冲层 | +7.1% | 0.56 | 13.4% |
| M1 链式 | +0.9% | 0.05 | 27.6% |

---

## 11. 对冲策略

**文件**：`ai_invest/ai_trading/doc/backtest/2026-11-17_对冲策略_4年回测_总表.md`

| 策略 | 年化 | Sharpe | MDD | 费用/本金 |
|---|---:|---:|---:|---:|
| H8 趋势择时对冲 | +11.8% | 0.62 | 21.9% | 8.95% |
| H0 多头 | +11.1% | 0.58 | 21.9% | 6.03% |
| H1 β 对冲 | +8.6% | 0.48 | 19.5% | 5.94% |
| H2 波动目标 | +5.2% | 0.48 | 15.8% | 5.13% |
| H7 CPPI | +2.7% | 0.38 | 9.2% | 3.35% |
| H4 市场中性 | −2.8% | −0.26 | 22.6% | 17.67% |
| H5 配对 | −0.9% | −0.12 | 17.7% | 24.78% |

---

## 12. 20 种组合方法

**文件**：`ai_invest/ai_trading/doc/backtest/2026-11-16_交易手法库改进_20手法4年回测全指标.md`

| 排名 | 方法 | 累计 | 年化 | Sharpe | MDD |
|---|---|---|---:|---:|---:|---:|
| 1 | MinVar + 分数倾斜 | +51.1% | +10.9% | 0.76 | 14.8% |
| 2 | MinVar Top30 月频 | +45.0% | +9.8% | 0.67 | 19.7% |
| 3 | ERC | +27.2% | +6.2% | 0.35 | 29.5% |
| 4 | MinVar | +24.6% | +5.7% | 0.35 | 22.4% |
| 5 | HRP Top30 | +24.1% | +5.6% | 0.42 | 19.2% |

---

## 13. 模型改进（424 试验）

**文件**：`ai_invest/ai_trading_models_improve/output/RESULTS.md`

- rg_mom_ema：四门槛全过，8 窗 6/8，MDD +4.2pp；
- gru_hinge：风险/成本改善，链式 +52.7%；
- ema_deup10：4 窗过，8 窗 6/8，10bps 下 −11.3%；
- 15 账本 DSR 0.34–0.72，全部 <0.95。

---

## 14. 风险/盈利/评估文档

| 主题 | 文件 |
|---|---|
| 风险 17 式 | `doc/model_risk/01_风险度量方法大全_通俗详解.md` |
| 风险排序 91 模型 | `doc/model_risk/02_全模型风险排序总表.md` |
| 极端风险/杠杆 | `doc/model_risk/04_极端风险与压力测试_通俗详解.md` |
| 盈利 19 式 | `doc/models_profitability/01_盈利能力度量方法大全.md` |
| 盈利排名 88 模型 | `doc/models_profitability/02_全模型盈利排名与参数总榜.md` |
| 平稳性 | `doc/models_profitability/03_平稳性与稳健性专题详解.md` |
| 评估/准入 | `doc/models_eval/README.md`、`08_模型排名总榜.md` |

---

## 15. 读表注意

1. 不同系列费率/资产/窗口不同，**不可直接比大小**；
2. 年化统一为 4 窗链式 CAGR；
3. 滑点多为 0bps，高换手策略需打折；
4. cd5/7 年/Top3 等最优格点有“幸运格”嫌疑；
5. DRL/robust 单 seed；
6. SOTA agents 的 LLM 是规则 mock；
7. 配对依赖融券可行性；
8. 债券/FX/CTA 的 Sharpe 分母口径不同；
9. 4 年样本 Sharpe 标准误约 ±0.3；
10. 研究排序，不构成投资建议。

---

## 16. 下一步

- 想看运行/坑：去 [08_project/03_runbook_and_pitfalls.md](../17_quant_wiki/046_03_runbook_and_pitfalls.md)
- 想看资产清单：去 [08_project/01_data_model_strategy_assets.md](../17_quant_wiki/044_01_data_model_strategy_assets.md)
- 想看评估：去 [05_evaluation/00_framework_and_metrics.md](../17_quant_wiki/024_00_framework_and_metrics.md)
- 想回到总目录：去 [README.md](../17_quant_wiki/000_README.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
