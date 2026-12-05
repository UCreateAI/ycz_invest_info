---
title: 09-01 · arXiv 检索、下载与精读模板
part: 17_quant_wiki
order: 48
desc: 这一章是“怎么找论文、怎么下载、怎么读、怎么变成策略”。
origin: ai_quant_fund_know/09_papers/01_arxiv_search_download.md
source: wiki
---
# 09-01 · arXiv 检索、下载与精读模板

> 这一章是“怎么找论文、怎么下载、怎么读、怎么变成策略”。
> 目标：**你可以在 30 分钟内找到 10 篇相关论文，并判断哪 2 篇值得精读。**

---

## 1. arXiv 分类

| 分类 | 内容 |
|---|---|
| `q-fin.PM` | 组合管理 |
| `q-fin.TR` | 交易与市场微观结构 |
| `q-fin.ST` | 统计金融 |
| `q-fin.GN` | 一般金融 |
| `q-fin.RM` | 风险管理 |
| `q-fin.CP` | 计算金融 |
| `cs.LG` | 机器学习 |
| `cs.CL` | 自然语言处理 |
| `cs.AI` | 人工智能 |
| `econ.EM` | 计量经济 |
| `stat.ML` | 统计机器学习 |

---

## 2. 检索式

### 2.1 arXiv API

```text
http://export.arxiv.org/api/query?search_query=...&start=0&max_results=50
```

示例：
```text
search_query=cat:q-fin.PM+AND+abs:"portfolio"
search_query=cat:q-fin.TR+AND+abs:"market+making"
search_query=all:"large+language+model"+AND+cat:q-fin.*
search_query=all:"alpha"+AND+cat:q-fin.ST
```

### 2.2 关键词组合

| 主题 | 关键词 |
|---|---|
| 因子 | alpha, factor, cross-section, anomaly |
| 组合 | portfolio, allocation, risk parity, HRP |
| 执行 | execution, slippage, market impact, no-trade |
| 微观 | limit order book, market making, toxic flow |
| LLM | LLM, agent, multi-agent, RAG, sentiment |
| RL | reinforcement learning, PPO, DDPG |
| 宏观 | macro, regime, inflation, rates |
| 尾部 | tail, crash, VIX, jump, Hawkes |
| 评估 | overfitting, deflated Sharpe, PBO, leakage |

### 2.3 筛选

- 近 3 年优先（但经典可老）；
- 有代码/数据/实验优先；
- 有扣费/分窗/统计优先；
- 警惕“只报好结果”；
- 警惕“未来 arXiv ID”（本仓库有些 ID 是未来/虚构，引用前核对）。

---

## 3. 下载

### 3.1 本项目脚本

```powershell
cd ai_invest\ai_trading_agents\design\papers
python fetch_papers.py            # 增量下载 PDF + 抽取全文 + 刷新 INDEX.md
python fetch_papers.py --meta-only
```

- `pdf/`：38 篇 PDF；
- `txt/`：PyMuPDF 抽取全文；
- `papers.json`：标题/作者/日期/摘要；
- `INDEX.md`：分类索引。

### 3.2 通用下载

```python
import arxiv
client = arxiv.Client()
search = arxiv.Search(query='cat:q-fin.PM AND abs:"portfolio"', max_results=20)
for r in client.results(search):
    r.download_pdf(dirpath='papers')
```

或用：
```bash
curl -L https://arxiv.org/pdf/1601.00991.pdf -o 101_alphas.pdf
```

---

## 4. 精读模板

```markdown
# 论文：<标题>
- arXiv：
- 作者/年份：
- 分类：
- 代码/数据：

## 1. 问题
## 2. 数据
- 市场/区间/频率：
- PIT/幸存者：
- 成本：

## 3. 方法
- 核心公式/架构：
- 参数：
- 训练/验证：

## 4. 结果
- 收益/Sharpe/MDD：
- 分窗/分市场：
- 统计显著：
- 扣费后：

## 5. 可复现
- 代码：
- 数据：
- 坑：

## 6. 对本项目的启发
- 可用：
- 不可用：
- 下一步实验：
```

---

## 5. 从论文到实验（G0–G4）

```text
G0：写 IdeaCard（来源/机制/数据/去重）
G1：写 HypothesisCard（为什么赚钱/怎么证伪）
G2：数据契约（PIT/覆盖/许可）
G3：实现（沙盒/审计）
G4：单因子体检（IC/ICIR/相关/换手）
```

**只读不做 = 没读。** 每篇精读至少产出一个实验/一个检查项。

---

## 6. 论文的五个坑

| 坑 | 例子 | 处理 |
|---|---|---|
| 未来数据 | 用修订后财报 | PIT |
| 幸存者 | 今天成分股 | PIT 池 |
| 成本漏算 | 高换手 | 0/10/20bps |
| 多重检验 | 试很多 | DSR/PBO |
| 不可复现 | 无代码/数据 | 降权 |

---

## 7. 推荐工作流

```text
周一：检索 20 篇 → 筛 5 篇
周二：读摘要/图表 → 选 2 篇精读
周三：精读 1 篇 → 写模板
周四：复现/小实验
周五：写结论/负结果
周末：入库/记忆
```

---

## 8. 下一步

- 想看 30 篇必读：去 [09_papers/00_literature_map.md](../17_quant_wiki/047_00_literature_map.md)
- 想看书籍/课程：去 [09_papers/02_books_courses_resources.md](../17_quant_wiki/049_02_books_courses_resources.md)
- 想看项目论文包：去 `ai_invest/ai_trading_agents/design/papers/INDEX.md`
- 想回到总目录：去 [README.md](../17_quant_wiki/000_README.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
