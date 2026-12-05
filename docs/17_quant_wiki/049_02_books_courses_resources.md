---
title: 09-02 · 经典书单、课程、数据源与工具
part: 17_quant_wiki
order: 49
desc: 这一章是“长期学习”的资源清单。书打基础，课程补系统，数据源练手，工具提效。
origin: ai_quant_fund_know/09_papers/02_books_courses_resources.md
source: wiki
---
# 09-02 · 经典书单、课程、数据源与工具

> 这一章是“长期学习”的资源清单。**书打基础，课程补系统，数据源练手，工具提效。**
> 不追求读完，追求“用得上”。

---

## 1. 书单（按阶段）

### 1.1 入门/全景

| 书 | 作者 | 为什么读 |
|---|---|---|
| 《主动投资组合管理》 | Grinold & Kahn | 组合/α/风险/信息比率 |
| 《预期收益》 | Antti Ilmanen | 各类资产/风格/风险溢价 |
| 《聪明的投资者》 | Graham | 价值/安全边际（理念） |
| 《漫步华尔街》 | Malkiel | 有效市场/指数（反面教材） |
| 《对冲基金奇才》 | Schwager | 基金/策略/人物 |

### 1.2 量化/ML

| 书 | 作者 | 为什么读 |
|---|---|---|
| 《Advances in Financial Machine Learning》 | López de Prado | 标签/交叉验证/回测/多重检验 |
| 《Machine Learning for Asset Managers》 | López de Prado | 金融 ML 实践 |
| 《Machine Learning for Factor Investing》 | Coqueret & Guida | 因子 + ML |
| 《Systematic Trading》 | Rob Carver | 系统化交易/仓位/组合 |
| 《Algorithmic Trading》 | Ernest Chan | 均值回归/动量/执行 |
| 《Trading and Exchanges》 | Larry Harris | 市场微观结构 |
| 《Options, Futures, and Other Derivatives》 | Hull | 衍生品基础 |
| 《The Volatility Surface》 | Gatheral | 波动率曲面 |

### 1.3 宏观/周期/风险

| 书 | 作者 | 为什么读 |
|---|---|---|
| 《Big Debt Crises》 | Ray Dalio | 债务周期/去杠杆 |
| 《Principles》 | Ray Dalio | 原则/系统 |
| 《Mastering the Market Cycle》 | Howard Marks | 周期/风险 |
| 《The Most Important Thing》 | Howard Marks | 风险/第二层思维 |
| 《Adaptive Markets》 | Andrew Lo | 适应性市场 |
| 《Misbehaving》 | Richard Thaler | 行为金融 |
| 《Thinking, Fast and Slow》 | Kahneman | 认知偏差 |

### 1.4 AI/Agent

| 书/论文 | 为什么读 |
|---|---|
| 《Artificial Intelligence: A Modern Approach》 | AI 基础 |
| 《Reinforcement Learning: An Introduction》 | RL 基础 |
| 《Deep Learning》 | DL 基础 |
| 《Designing Machine Learning Systems》 | ML 工程 |
| 《Building LLM Apps》/官方文档 | LLM 工程 |
| Agentic Quant Survey（arXiv:2608.31041） | Agent 量化全景 |

---

## 2. 课程

| 课程 | 平台 | 适合 |
|---|---|---|
| Machine Learning for Trading | Georgia Tech/Udacity | 入门 |
| Computational Investing | Georgia Tech | 组合/回测 |
| Financial Engineering and Risk Management | Columbia/Coursera | 衍生品/风险 |
| Investment Management with Python | EDHEC/Coursera | 组合 |
| Quantitative Finance | MIT OCW | 数学基础 |
| Deep Learning Specialization | DeepLearning.AI | DL |
| Reinforcement Learning Specialization | Alberta/Coursera | RL |
| NLP with Transformers | Hugging Face | LLM |

---

## 3. 数据源

### 3.1 免费/公开

| 数据 | 来源 | 备注 |
|---|---|---|
| 宏观 | World Bank、IMF、OECD、BIS、FRED | 免 Key/部分 Key |
| 美国国债 | US Treasury | 免 |
| 中国宏观 | NBS/PBoC/海关（akshare） | 免 |
| 全球指数/ETF | 新浪/东财/akshare | 免 |
| 加密 | Binance Vision | 免 |
| 贸易 | UN Comtrade、IMF DOTS | 配额 |
| 航运 | PortWatch、BDI | 限流 |
| 能源 | EIA | DEMO_KEY |
| 持仓 | CFTC COT | 免 |
| 基本面 | SEC XBRL | 免 |
| 新闻 | GDELT | 限流 |
| 论文 | arXiv | 免 |

### 3.2 付费/专业

| 数据 | 来源 | 用途 |
|---|---|---|
| 高频/tick | Databento、Polygon、Refinitiv | 高频/执行 |
| 基本面 | Compustat、Wind、Choice | 财务 |
| 一致预期 | IBES、Wind | 预期差 |
| 另类 | 卫星、航运、信用卡、招聘 | 另类 |
| 因子 | AQR、MSCI、Barra | 风险模型 |

> **许可**：数据用于研究/商用要看清许可；不要抓取/再分发受版权保护的内容。

---

## 4. 博客/研究

| 来源 | 内容 |
|---|---|
| AQR Research | 因子/风格/组合 |
| Bridgewater Research | 宏观/全天候 |
| BlackRock Research | 宏观/配置 |
| MSCI Research | 因子/风险模型 |
| Two Sigma Insights | 量化/数据 |
| Man Group | 量化/宏观 |
| Quantpedia | 策略/因子 |
| SSRN | 论文 |
| arXiv q-fin | 最新论文 |
| Robot Wealth / QuantStart | 实践 |
| Hudson & Thames | ML 金融 |

---

## 5. 工具

| 工具 | 用途 |
|---|---|
| Python/pandas/numpy | 数据/计算 |
| qlib | 量化平台/数据/模型 |
| backtrader/vectorbt | 回测 |
| nautilus_trader | 高性能交易 |
| vnpy | 交易平台 |
| QuantConnect/Lean | 回测/实盘 |
| pyportfolioopt | 组合优化 |
| alphalens | 因子分析 |
| quantstats | 绩效报告 |
| scikit-learn/lightgbm/xgboost | ML |
| PyTorch | DL |
| Optuna | 调参 |
| MLflow | 实验管理 |
| DuckDB/SQLite/Parquet | 数据 |
| Prefect/Airflow/APScheduler | 调度 |
| FastAPI | 服务 |
| Grafana/Prometheus | 监控 |

---

## 6. 学习建议

1. **一本书 + 一个项目**：不要只读不练；
2. **先复现，再改进**：复现论文/项目，再谈创新；
3. **每篇论文一个实验**：否则等于没读；
4. **记录负结果**：比正结果更有价值；
5. **用 AI 做助手，不做裁判**：数字自己复算。

---

## 7. 下一步

- 想看 30 篇必读：去 [09_papers/00_literature_map.md](../17_quant_wiki/047_00_literature_map.md)
- 想看检索/下载：去 [09_papers/01_arxiv_search_download.md](../17_quant_wiki/048_01_arxiv_search_download.md)
- 想看公式/清单：去 [10_toolbox/00_formulas_metrics.md](../17_quant_wiki/050_00_formulas_metrics.md)
- 想回到总目录：去 [README.md](../17_quant_wiki/000_README.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
