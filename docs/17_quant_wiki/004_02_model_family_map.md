---
title: 01-02 · 模型家族地图：从线性回归到 LLM Agent
part: 17_quant_wiki
order: 4
desc: 这一章解决：面对一个预测问题，我该用哪一类模型？为什么？什么时候深度模型反而更差？
origin: ai_quant_fund_know/01_map/02_model_family_map.md
source: wiki
---
# 01-02 · 模型家族地图：从线性回归到 LLM Agent

> 这一章解决：**面对一个预测问题，我该用哪一类模型？为什么？什么时候深度模型反而更差？**
> 先给“模型选择第一性原理”，再给本项目 20+ 模型族的实测排序与教训。

---

## 1. 模型选择第一性原理

### 1.1 先问四个问题

1. **样本量多大？** 截面几万条 × 几百天，还是只有几百条？
2. **信噪比多高？** 日频收益的 R² 通常 < 1%，别指望模型“学出真相”。
3. **特征之间什么关系？** 线性、交互、时序、图、文本？
4. **你要输出什么？** 收益、排序、概率、权重、订单、解释？

### 1.2 偏差-方差-数据质量三角

```text
        高偏差（欠拟合）
             ▲
            / \
           /   \
          /     \
  数据质量 ───── 方差（过拟合）
```

- **线性模型**：高偏差、低方差，适合小样本、强先验、可解释。
- **树模型**：中偏差、中方差，适合表格特征、非线性、缺失值。
- **深度模型**：低偏差、高方差，适合大样本、序列/图/文本/图像。
- **LLM**：强先验、强语义，适合文本/推理/流程，不适合精确数值预测。
- **数据质量**：如果标签有前视，任何模型都会“看起来很好”。

> **本项目的核心教训**：在 A 股日频截面这个“小样本、低信噪比、强噪声”的问题上，
> **LightGBM + 好因子 + 严格 PIT** 往往打败复杂深度模型。
> `panel_master`（深度面板）年化 −10.5%、MDD 54.5%；`HybridSeq_vlstm` 年化 −10.3%、MDD 52.7%。

---

## 2. 模型家族谱系

### 2.1 线性/统计模型

| 模型 | 适合 | 优点 | 缺点 | 本项目落点 |
|---|---|---|---|---|
| OLS/ Ridge/Lasso/ElasticNet | 小样本、强先验 | 稳定、可解释、快 | 非线性弱 | `sota_ridge_*`、`panel_ridge_*`、`ml_ridge_alpha` |
| Logistic | 二分类 | 概率校准好 | 线性边界 | 事件/涨跌分类 |
| ARIMA/GARCH | 单序列波动/均值 | 统计基础扎实 | 多资产扩展难 | `statistical_model/06_garch_vol` |
| Kalman | 趋势/状态估计 | 在线更新、可解释 | 假设线性高斯 | `statistical_model/04_kalman_trend` |
| HMM | Regime 识别 | 状态可解释 | 状态数/稳定性 | `statistical_model/03_hmm_regime` |
| OU/协整 | 配对/均值回归 | 有明确半衰期 | 相关性破裂 | `statistical_model/01/02` |

**本项目的反例**：
- `sm_garchvol_score` 年化 −16.7%、MDD 69.0%：**波动率预测 ≠ 收益信号**。
- `sm_hmm_regime` 年化 −8.7%、MDD 56.9%：**状态识别对了，也不一定赚钱**。
- `sm_kalman_trend` 年化 +8.2%，但 MDD 58.0%：理论优雅，风险失控。

### 2.2 树模型（本项目的主力）

| 模型 | 适合 | 优点 | 缺点 | 本项目落点 |
|---|---|---|---|---|
| LightGBM | 表格/截面 | 快、准、支持缺失/类别 | 需要调参、易过拟合 | `my_trading`、`ai_trading_factors`、`ai_models_global` |
| XGBoost | 表格 | 稳健、生态好 | 比 LGBM 慢 | `xgb_quantile`、`statistical_model` |
| CatBoost | 表格/类别 | 类别特征强、少调参 | 训练慢 | `catboost_rank` |
| Random Forest | 表格 | 稳、抗噪 | 外推弱 | `ai_models_global` |
| 分位数 GBM | 尾部/区间 | 给分布而非点 | 样本要求高 | `xgb_quantile` |

**本项目实测**：
- LightGBM 23 因子融合：年化 +13.3%、Sharpe 0.87、MDD 14.0%。
- LGBM TP8/SL8 Top5 满仓：年化 +36.9%、Sharpe 1.18、MDD 30.6%。
- `catboost_rank`、`enet` 等新模型在 4 年 12 模型组合里提供增量，但没有碾压 LGBM。

### 2.3 深度序列模型

| 模型 | 适合 | 优点 | 缺点 | 本项目落点 |
|---|---|---|---|---|
| MLP | 截面/非线性 | 简单、快 | 无时序结构 | `panel_mlp_*`、`mlp_e2e` |
| GRU/LSTM | 时序 | 捕捉序列依赖 | 易过拟合、训练不稳 | `GRU`、`my_trading` HybridDual |
| TCN | 时序 | 并行、长感受野 | 仍需大样本 | `tcn_attn` |
| Transformer/AFT | 长序列/多资产 | 表达强 | 数据饥渴、显存大 | `AFT_Transformer`、`HybridSeq` |
| PatchTST/TFT | 多变量时序 | 可解释注意力 | 工程复杂 | `doc/design/hybrid_seq` |
| Mamba/SSM | 长序列 | 线性复杂度 | 生态不成熟 | `ai_train/mamba` |

**本项目实测**：
- `AFT_Transformer`：年化 +8.1%、Sharpe 0.47、MDD 20.6%。
- `GRU`：年化 +7.2%、Sharpe 0.38、MDD 33.6%。
- `HybridSeq_vlstm`：年化 −10.3%、MDD 52.7%。
- 结论：**深度模型不是不行，而是需要更大的数据、更好的标签、更严的正则化**。

### 2.4 图模型

| 模型 | 适合 | 优点 | 缺点 | 本项目落点 |
|---|---|---|---|---|
| GNN/GAT | 股票关系图 | 捕捉溢出/供应链 | 图构建难、易噪声 | `GNN_v1/v2`、`GNN_ListNet` |
| 动态图 | 时变关系 | 更真实 | 计算贵 | `TemporalGAT` 论文 |
| 超图 | 高阶关系 | 行业/概念 | 数据要求高 | `MINGLE` 论文 |

**本项目实测**：
- `GNN_v1`：年化 +10.1%、Sharpe 0.57，但 W3 踏空、窗口间不稳定。
- `GNN_v2_单擎`：年化 −5.6%。
- `GNN_ListNet`：年化 +1.2%、Sharpe 0.07。
- 结论：**图结构有信息，但“图怎么建”比“用什么 GNN”更重要**。

### 2.5 面板/关系模型

| 模型 | 适合 | 优点 | 缺点 | 本项目落点 |
|---|---|---|---|---|
| MASTER | 股票面板 | 市场引导+时序 | 实现复杂 | `panel_master` |
| StockMixer | 股票排序 | MLP-Mixer 结构 | 样本敏感 | `panel_stockmixer` |
| HierarchyE2E | 指数→行业→个股 | 关系门控、可解释 | 训练难 | `hier_b35m_resmlp` |
| IPCA/PanelGP | 因子载荷交互 | 统计严谨 | 线性假设 | `models_improve` M6 |

**本项目实测**：
- `hier_b35m_resmlp`：年化 +15.6%、Sharpe 0.97、MDD 14.0%、4/4 窗正。
- 核心证据：有关系门控 Sharpe 0.90 vs 无关系基线 0.37。
- `panel_master`：年化 −10.5%、MDD 54.5%——**多 seed 集成也救不了错误的结构**。

### 2.6 强化学习

| 模型 | 适合 | 优点 | 缺点 | 本项目落点 |
|---|---|---|---|---|
| PPO/A2C/DDPG | 执行/仓位 | 直接优化目标 | 样本效率低、不稳 | `sota_drl_bridge`、`drl_portfolio` |
| RL 因子挖掘 | 因子生成 | 自动搜索 | 易过拟合、衰减 | `alphagen_rl` |
| RL 做市 | 库存管理 | 动态适应 | 模拟器偏差 | `ai_high frequency/07` |

**本项目实测**：
- `sota_drl_bridge`：年化 +14.0%、Sharpe 0.87、MDD 16.1%；但 PPO 排序实测为负贡献 −10.49pp。
- `sota_alphagen`：年化 +8.5%、Sharpe 0.45；2024 年 +30.9%，2026 年 −16.2%。
- 结论：**RL 更适合执行/仓位，不适合直接选股**。

### 2.7 LLM / Agent

| 模型 | 适合 | 优点 | 缺点 | 本项目落点 |
|---|---|---|---|---|
| LLM 文本分析 | 新闻/公告/财报 | 语义强、可解释 | 幻觉、PIT 泄漏、成本 | `ai_trading_agents` 系统 B |
| LLM 因子挖掘 | 假设/代码生成 | 创意快 | 需沙盒/审计 | 系统 C、`RD-Agent` |
| 多智能体投研 | 研究/辩论/复核 | 多视角 | 聚合偏差、成本 | `TradingAgents`、`FinCon` |
| LLM 复盘 | 归因/解释 | 自然语言 | 不能替代数字 | `06_ai_org` |

**本项目实测**：
- `sota_agents_mock`（LLM 用规则 mock）：4 年 +78.1%、年化 +15.6%、Sharpe 1.01、MDD 14.9%、4 窗全正；但这是**管线验证**，不是真实 LLM 策略。
- 结论：**LLM 是研究员/分析师/记录员，不是交易员**。

---

## 3. 模型选择决策树

```text
你要预测什么？
│
├─ 截面收益排序（选股）
│   ├─ 样本 < 10 万 → Ridge/ElasticNet + 因子
│   ├─ 样本 10 万~1000 万 → LightGBM/XGBoost/CatBoost
│   ├─ 样本 > 1000 万 + 序列/图 → GRU/Transformer/GNN（谨慎）
│   └─ 有强关系结构 → HierarchyE2E/MASTER/StockMixer
│
├─ 时序方向/趋势
│   ├─ 单资产 → TSMOM/MA/突破（规则优先）
│   ├─ 多资产 → 时序动量 + 波动率定仓
│   └─ 非线性/状态 → HMM/GARCH/Kalman（辅助，不单独交易）
│
├─ 事件/文本
│   ├─ 结构化事件 → 规则 + 统计检验
│   ├─ 非结构化文本 → LLM 抽取 + 规则校验 + PIT
│   └─ 多源叙事 → 多 Agent + 证据链
│
├─ 执行/仓位
│   ├─ 简单 → 规则/波动率目标
│   ├─ 复杂 → RL/MPC
│   └─ 高频 → 订单簿模型 + 低延迟
│
└─ 组合权重
    ├─ 稳健 → 风险平价/最小方差/HRP
    ├─ 有观点 → Black-Litterman
    └─ 尾部 → CVaR/鲁棒优化
```

---

## 4. 模型评估的五个层级

| 层级 | 看什么 | 工具 | 本项目落点 |
|---|---|---|---|
| 1 预测层 | IC、ICIR、RankIC、命中率 | 因子 IC 分析 | `factor_ic.py`、`ai_trading_quant/design/02` |
| 2 回测层 | 年化、Sharpe、MDD、换手、成本 | walk-forward | `ai_trading_quant/run_quant_strategies.py` |
| 3 稳健层 | 分窗、参数高原、滑点、种子 | S2/S4/S6 | `portfolio/s6_plateau.py` |
| 4 统计层 | DSR、PBO、FDR、试验账本 | 多重检验 | `models_improve/common/promotion.py` |
| 5 治理层 | A/B/C、晋级、熔断、归因 | 模型卡 | `portfolio/admission.py` |

> **只做第 1–2 层，就是“回测玩家”；做到第 3–5 层，才是“基金经理”。**

---

## 5. 本项目 104 个模型的真实排名（节选）

> 来源：`ai_invest/ai_trading/doc/models_eval/08_模型排名总榜.md`
> 综合分 = 40×min(Sharpe/2,1) + 25×clamp((0.35−|MDD|)/0.30) + 20×正窗比例 + 15×min(年化/30%,1)

| 模型 | 年化 | Sharpe | MDD | 综合分 | 准入 | 一句话 |
|---|---:|---:|---:|---:|---|---|
| 债券×股 50/50 | +9.4% | 2.04 | 2.7% | 89.7 | 未建卡 | 低相关是王道 |
| 债券 B3 定尺 3% | +6.0% | 1.65 | 3.7% | 76.0 | 未建卡 | 最低回撤正收益 |
| sm_tsmom_l60 | +26.4% | 1.42 | 18.4% | 75.5 | B | 风险调整最佳，但参数针尖 |
| 债券 B2 定尺 3% | +10.5% | 1.66 | 9.8% | 74.4 | 未建卡 | 真实超额 +2.4pp |
| BroadUniverse MLP/MV T50 | +13.8% | 1.03 | 12.6% | 66.1 | 未建卡 | 3 seed 全 4/4 窗正 |
| mt_lgbm_a158_cd5 | +39.6% | 1.29 | 29.6% | 65.3 | C | 收益王，但事后选参 |
| hier_b35m_resmlp | +15.6% | 0.97 | 14.0% | 64.8 | B | 关系门控有效 |
| 宏观 M6 | +9.0% | 1.14 | 5.2% | 62.1 | 未建卡 | 压舱石 |
| ML4T_way1_日频 | −12.3% | −0.35 | 54.7% | 0.0 | 未建卡 | 换手吃光 alpha |
| panel_master | −10.5% | −0.36 | 54.5% | 10.0 | 未建卡 | 深度面板失败 |

**30 秒结论**：
- **绝对收益冠军**：LGBM TP10/SL5 + cd5（+39.8%），但 cd5 是事后选参，只能当上界。
- **可复现收益冠军**：LGBM TP8/SL8 Top5 满仓（+36.9%），大样本、规则简单。
- **风险调整冠军**：sm_tsmom_l60（Sharpe 1.42），但参数高原 fail。
- **组合冠军**：债券×股 50/50（Sharpe 2.04）。
- **治理现状**：A 级为空，B 级 6 个，C 级 11 个。

---

## 6. 模型失败的五种典型死法

| 死法 | 症状 | 本项目案例 | 教训 |
|---|---|---|---|
| **结构错配** | 训练集好、测试集崩 | panel_master、HybridSeq_vlstm | 复杂结构 ≠ alpha |
| **标签泄漏** | IC 高得离谱、实盘崩 | 多处“前视”修复 | 先查 PIT，再调模型 |
| **过拟合** | 参数一动就崩 | LGBM cd5、7 年训练 | 参数高原/DSR |
| **成本吃掉** | 毛收益正、净收益负 | ML4T way1、日频反转 | 换手是第一成本 |
| **目标错位** | 预测准但不赚钱 | GARCH 波动、HMM regime | 预测 ≠ 收益 |

---

## 7. 模型选型的“三问一票”

### 三问

1. **它比简单基线强多少？** 先跑 Ridge/规则/等权，再上复杂模型。
2. **它的增量来自哪里？** 做消融：去掉新特征/新结构，看是否还成立。
3. **它在最差窗口表现如何？** 看 W4 熊窗、2022 年、2024-01 这类压力段。

### 一票否决

- 无法通过 PIT 审计；
- 无法在 20bps 成本下存活；
- 单笔利润占比 > 50%；
- 参数邻档崩塌；
- 多 seed 方差过大；
- 逻辑无法用一句话解释（除非有强统计证据）。

---

## 8. 下一步

- 想看十二道闸门：去 [01_map/03_twelve_gates.md](../17_quant_wiki/005_03_twelve_gates.md)
- 想看策略细节：去 [03_strategy/05_ml_dl_rl_llm.md](../17_quant_wiki/017_05_ml_dl_rl_llm.md)
- 想看评估方法：去 [05_evaluation/00_framework_and_metrics.md](../17_quant_wiki/024_00_framework_and_metrics.md)
- 想看项目模型清单：去 [08_project/01_data_model_strategy_assets.md](../17_quant_wiki/044_01_data_model_strategy_assets.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
