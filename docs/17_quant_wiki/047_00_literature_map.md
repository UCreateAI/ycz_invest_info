---
title: 09-00 · 文献地图与 30 篇必读
part: 17_quant_wiki
order: 47
desc: 这一章是“读什么”的路线图：按主题分组，每篇给“为什么读/拿走什么/坑”。
origin: ai_quant_fund_know/09_papers/00_literature_map.md
source: wiki
---
# 09-00 · 文献地图与 30 篇必读

> 这一章是“读什么”的路线图：**按主题分组，每篇给“为什么读/拿走什么/坑”。**
> 论文 ID 来自本项目 `ai_trading_agents/design/papers/` 与 `doc/research/`；引用前请核对原文。

---

## 1. 文献地图

```text
量化基础
├─ 因子/Alpha：101 Alphas、4000 Alphas、GTJA191、Alpha158
├─ 组合：均值方差、风险平价、HRP、Black-Litterman、NCO
├─ 执行：no-trade zone、最优执行、RL 执行
└─ 统计：DSR、PBO、多重检验、HAC

机器学习
├─ 树模型/面板：MASTER、StockMixer、HierarchyE2E
├─ 序列：GRU/LSTM/Transformer/AFT/PatchTST/TFT/Mamba
├─ 图：GNN/GAT/动态图/超图
└─ RL：DRL 组合、AlphaGen、RL 执行

LLM/Agent
├─ 多智能体投研：TradingAgents、FinCon、FinMem、HedgeAgents、Steward
├─ 文本/事件：LLMFactor、MarketSenseAI、ChronoBERT、PIT-RAG
├─ 因子挖掘：AlphaAgent、AlphaR1、FactorMiner、Hypotheses→Factors
├─ 评估/治理：MintEval、Agentic Quant Survey
└─ 交易：ContestTrade、KTD-FIN、QuantCode

市场微观结构/高频
├─ 订单簿：DeepLOB、OBI、多 horizon
├─ 做市：Avellaneda-Stoikov、Guéant、库存/毒性流
├─ 延迟：延迟套利、最优执行
└─ 市场设计

宏观/资产
├─ 全天候/风险平价
├─ 因子跨资产：AQR
├─ 危机/尾部：VIX、Hawkes、Omori
└─ 国家/行业/产业链
```

---

## 2. 30 篇必读（按主题）

### A. 因子/Alpha（5 篇）

| # | 论文 | 为什么读 | 拿走什么 | 坑 |
|---|---|---|---|---|
| 1 | **101 Formulaic Alphas**（arXiv:1601.00991） | 经典价量因子库 | 公式/实现/换手 | 很多在 A 股失效 |
| 2 | **4000 Alphas**（arXiv:1509.08110） | 因子数量与换手/收益关系 | 换手-收益权衡 | 数据挖掘 |
| 3 | **AlphaAgent**（arXiv:2502.16789） | LLM 挖因子 + 抗衰减 | 假设/代码/衰减 | 需验证 |
| 4 | **AlphaR1**（arXiv:2512.23515） | LLM 推理筛选 | 可解释筛选 | 样本 |
| 5 | **FactorMiner**（arXiv:2602.14670） | 自进化因子 agent | 自动化/治理 | 工程 |

### B. 组合/执行（5 篇）

| # | 论文 | 为什么读 | 拿走什么 | 坑 |
|---|---|---|---|---|
| 6 | **No-Trade Zone**（arXiv:2411.07949） | 交易成本下的最优组合 | 不交易区间 | 参数 |
| 7 | **Alpha Decay & Costs**（arXiv:2502.04284） | 衰减/成本/多期优化 | 持有期/换手 | 数据 |
| 8 | **Optimal Rebalancing**（arXiv:1510.05097） | 再平衡频率 | 多维再平衡 | 假设 |
| 9 | **Conformal Kelly**（arXiv:2608.01494） | 不确定性下的仓位 | 共形预测/凯利 | 实现 |
| 10 | **Collision-Aware**（arXiv:2611.03453） | 订单碰撞/执行 | 执行优化 | 微观结构 |

### C. 机器学习/面板（5 篇）

| # | 论文 | 为什么读 | 拿走什么 | 坑 |
|---|---|---|---|---|
| 11 | **MASTER**（arXiv:2312.15235） | 市场引导+时序面板 | 架构/特征 | 实现 |
| 12 | **StockMixer**（AAAI24） | MLP-Mixer 排序 | 轻量结构 | 样本 |
| 13 | **HierarchyE2E**（本项目报告） | 指数→行业→个股 | 关系门控 | 训练 |
| 14 | **Kronos**（arXiv:2508.02739） | 金融 K 线基础模型 | 预训练/迁移 | 数据 |
| 15 | **Dynamic Stock Rec**（arXiv:2511.12129） | 动态推荐 | 时序偏好 | 评估 |

### D. LLM/Agent（8 篇）

| # | 论文 | 为什么读 | 拿走什么 | 坑 |
|---|---|---|---|---|
| 16 | **TradingAgents**（arXiv:2412.20138） | 多角色投研 | 角色/辩论/记忆 | 回测短 |
| 17 | **FinCon**（arXiv:2407.06567） | 概念化组织 | 层级沟通 | 复杂 |
| 18 | **FinMem**（arXiv:2311.13743） | 分层记忆 | 记忆设计 | 检索 |
| 19 | **HedgeAgents**（arXiv:2502.13165） | 多 Agent 对冲 | 风控/协作 | 模拟 |
| 20 | **Steward**（arXiv:2610.30557） | 监督/治理 | 元层治理 | 证据 |
| 21 | **LLMFactor**（arXiv:2406.10811） | LLM 因子 | 文本→因子 | 前视 |
| 22 | **PIT-RAG**（arXiv:2605.31201） | 时序 RAG | PIT/检索 | 工程 |
| 23 | **Agentic Quant Survey**（arXiv:2608.31041） | 全景综述 | 分类/评估 | 快速变化 |

### E. 高频/微观结构（4 篇）

| # | 论文 | 为什么读 | 拿走什么 | 坑 |
|---|---|---|---|---|
| 24 | **DeepLOB**（arXiv:1808.03668） | 订单簿深度学习 | CNN+LSTM | 数据/延迟 |
| 25 | **OBI**（arXiv:2006.08682） | 订单簿失衡 | 低延迟信号 | 竞争 |
| 26 | **Toxic Flow**（arXiv:2312.05827） | 毒性流 | 风控/撤单 | 标签 |
| 27 | **Latency Optimal Execution**（arXiv:2504.00846） | 延迟与执行 | 执行优化 | 基础设施 |

### F. 统计/评估/治理（3 篇）

| # | 论文 | 为什么读 | 拿走什么 | 坑 |
|---|---|---|---|---|
| 28 | **Deflated Sharpe Ratio**（Bailey & López de Prado, 2014） | 多重检验 | DSR/PSR | 需 trials |
| 29 | **PBO / CSCV**（Bailey et al., 2015） | 回测过拟合 | PBO | 需矩阵 |
| 30 | **MintEval**（arXiv:2610.03080） | LLM 代码行为等价 | 评估 | 实现 |

---

## 3. 按问题找论文

| 你遇到的问题 | 读哪篇 |
|---|---|
| 因子在 A 股失效 | 101 Alphas、GTJA191、A 股 ML 实证 |
| 回测过拟合 | DSR、PBO、MintEval |
| 换手太高 | Alpha Decay、No-Trade Zone、Optimal Rebalancing |
| 组合权重极端 | HRP、NCO、Black-Litterman、Conformal Kelly |
| 执行滑点 | Collision-Aware、Latency Optimal Execution、RL Execution |
| LLM 怎么用 | TradingAgents、FinCon、FinMem、HedgeAgents、Steward |
| 因子怎么挖 | AlphaAgent、AlphaR1、FactorMiner、Hypotheses→Factors |
| 文本 PIT | LLMFactor、PIT-RAG、ChronoBERT、LookAheadBench |
| 高频/做市 | DeepLOB、OBI、Toxic Flow、Avellaneda-Stoikov |
| 危机/尾部 | VIX regime、Hawkes、Omori、杠铃 |

---

## 4. 读论文的五个问题

1. **问题**：它解决什么现实问题？
2. **数据**：用什么数据/市场/区间？PIT 吗？
3. **方法**：核心公式/架构是什么？
4. **结果**：扣费后？分窗？统计显著？
5. **可复现**：代码/数据/参数？有什么坑？

---

## 5. 从论文到策略的“翻译”

```text
论文
  → 提取机制（谁在亏钱/为什么持续）
  → 找数据（PIT/覆盖/许可）
  → 写规则/代码（沙盒）
  → 单因子体检（IC/ICIR/相关）
  → 回测（T+1/成本/约束）
  → 稳健性（分窗/参数/滑点/seed）
  → 统计（trials/DSR/PBO）
  → 治理（A/B/C）
```

**注意**：
- 论文报告值 ≠ 你的市场；
- 论文常忽略成本/容量/交易规则；
- 论文的“显著”可能是多重检验；
- 论文的 LLM 可能知道未来。

---

## 6. 网络/论文来源（编写时参考）

> 以下来源用于框架与证据核对；具体数字以本项目回测报告为准。

- **Bridgewater Research & Insights**：宏观范式、全天候/风险平价思想（bridgewater.com/research-and-insights）。
- **BlackRock：Global macro matters / smarter macro hedge fund allocations**：宏观基金的低相关、正偏、分散价值（blackrock.com）。
- **AQR：Fact, Fiction, and Factor Investing / Alternative Risk Premia / Understanding Style Premia**：value/momentum/carry/defensive 跨资产证据（aqr.com）。
- **Bailey & López de Prado：The Deflated Sharpe Ratio**（2014）；**PBO / CSCV**（Bailey et al., 2015）：多重检验与回测过拟合。
- **arXiv q-fin / cs.LG / cs.CL**：TradingAgents（2412.20138）、FinCon（2407.06567）、FinMem（2311.13743）、HedgeAgents（2502.13165）、AlphaAgent（2502.16789）、FactorMiner（2602.14670）、DeepLOB（1808.03668）、OBI（2006.08682）等。
- **Agentic Quantitative Trading Survey**（arXiv:2608.31041）、**Agentic Trading**（arXiv:2605.19337）、**LLM for Stock Forecasting**（arXiv:2605.05211）：Agent 量化的架构/评估/坑。

---

## 7. 下一步

- 想看检索/下载：去 [09_papers/01_arxiv_search_download.md](../17_quant_wiki/048_01_arxiv_search_download.md)
- 想看书籍/课程：去 [09_papers/02_books_courses_resources.md](../17_quant_wiki/049_02_books_courses_resources.md)
- 想看项目论文包：去 `ai_invest/ai_trading_agents/design/papers/INDEX.md`
- 想回到总目录：去 [README.md](../17_quant_wiki/000_README.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
