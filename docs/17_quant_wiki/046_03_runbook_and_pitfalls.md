---
title: 08-03 · 运行手册、复现路径与已知坑
part: 17_quant_wiki
order: 46
desc: 这一章是“施工手册”：怎么跑、怎么复现、哪些坑已经踩过。
origin: ai_quant_fund_know/08_project/03_runbook_and_pitfalls.md
source: wiki
---
# 08-03 · 运行手册、复现路径与已知坑

> 这一章是“施工手册”：**怎么跑、怎么复现、哪些坑已经踩过。**
> 目标：让你在 30 分钟内跑起来，不重复踩坑。

---

## 1. 环境准备

```powershell
cd F:\ProjectsAI\projects\ycz_ai_platform
$env:PYTHONIOENCODING='utf-8'
python --version   # 3.10+
pip install pandas numpy pyarrow lightgbm xgboost scikit-learn
```

**中文路径/编码**：
- Windows 控制台可能 GBK；
- 设 `PYTHONIOENCODING=utf-8`；
- 读文件用 `encoding='utf-8'`；
- 报告文件名含中文时，PowerShell 用 UTF-8 输出。

---

## 2. 快速跑通

### 2.1 全球数据

```powershell
cd ai_invest\ai_data_miner
python -m miner.cli list
python -m miner.cli status
python -m miner.cli summary
python -m miner.cli quality
python -m miner.cli export --all --qlib
```

> 在 `ai_invest/ai_data_miner` 下运行可省略包前缀；否则用 `python -m ai_invest.ai_data_miner.miner.cli`。

### 2.2 A 股多因子

```powershell
cd ai_invest\ai_trading_factors
python run_all.py --windows W4 --models low_vol multifactor_ml
python run_all.py --slippage-bps 10 --tag slip10
```

### 2.3 33 策略

```powershell
cd ai_invest\ai_trading_quant
python run_quant_strategies.py --only-ids
python run_quant_strategies.py --family B多因子 --windows W4
python factor_ic.py
python build_reports.py
```

### 2.4 历史基金 28 策略

```powershell
cd ai_invest\ai_history_fund
python run_all.py --list
python run_all.py --only dennis_turtles,antonacci_gem,thorp_pairs
python run_all.py --latest
python -m pytest tests -q
```

### 2.5 20 种组合方法

```powershell
cd ai_invest\ai_trading\ai_model_trading_method
python common\runner.py --methods all --timing none --tag base
python common\runner.py --methods all --timing ma --tag ma
python common\runner.py --report-only --tag ma
```

### 2.6 模型准入/组合

```powershell
cd ai_invest\ai_trading\portfolio
python build_model_cards.py
python verify_cards.py
python s6_plateau.py
python dashboard.py
python allocator.py
python combo_backtest.py
python audit_pack.py
```

### 2.7 全球资产

```powershell
cd ai_invest\ai_trading\ai_models_global
python run_global.py run --policy elite2 --workers 6
python run_global.py report
python tools\global_rank.py
python tools\deflated.py
python tools\export_doc.py
```

### 2.8 模拟基金

```powershell
cd ai_invest\ai_trading_sim
# 具体见 README/design/13_实现状态与运行命令
python -m engine.cli --help
```

### 2.9 算力舰队

```powershell
cd F:\ProjectsAI\projects\ycz_ai_platform
python ai_invest\ai_trading\my_trading\fleet_system\cli.py server
python ai_invest\ai_trading\my_trading\fleet_system\cli.py agent
python ai_invest\ai_trading\my_trading\fleet_system\cli.py submit echo_smoke --param message=hello
python ai_invest\ai_trading\my_trading\fleet_system\cli.py status
```

---

## 3. 复现一个结果

```text
1. 找到报告（doc/backtest/...）
2. 找报告里的“复现”章节/命令
3. 确认数据路径/窗口/成本/池
4. 跑脚本
5. 对比报告数字
6. 记录差异（数据更新/随机种子/环境）
```

**原则**：
- 同数据/同配置/同 seed；
- 记录环境/版本；
- 差异 >1% 要查。

---

## 4. 已知坑（数据）

| 坑 | 现象 | 处理 |
|---|---|---|
| Yahoo Finance 403 | 下载失败 | 用 Sina/Eastmoney/Binance/FRED |
| Comtrade 配额 | 500 行/次 | 按年/国/流向分片 |
| PortWatch 限流 | 失败 | 默认关闭日度海峡 |
| 宏观期末 vs 发布日 | PIT 偏差 | 用 `pit_lag_days` |
| 财报修订 | 前视 | 用 `available_at` |
| 复权 | 价格断裂 | 清洗/截断 ±30% |
| 中文编码 | 乱码 | UTF-8/`PYTHONIOENCODING` |

---

## 5. 已知坑（回测）

| 坑 | 现象 | 处理 |
|---|---|---|
| 用当日收盘成交 | 收益虚高 | T-1 信号 T 开盘 |
| 用今天成分股 | 幸存者 | `csi300_pit` |
| 全样本标准化 | 泄漏 | 只用训练窗 |
| 漏印花税 | 高换手虚高 | 加 5bp |
| 忽略涨跌停/停牌 | 无法成交 | 引擎约束 |
| 单窗/单 seed | 运气 | 多窗/多 seed |
| 反复调参 | 过拟合 | 预注册/DSR |
| 跨系列比 Sharpe | 误导 | 同口径 |

---

## 6. 已知坑（模型改进）

| 坑 | 现象 | 处理 |
|---|---|---|
| 标签 horizon 不一致 | 跨包比较错 | 统一 h5/h10 |
| 特征已 rank | raw vs rank 消融无效 | 在目标层做 |
| 弃权冻结持仓 | 回测 `continue` | 弃权率上限 |
| 小波非因果 | 用未来样本 | 只用于训练图 |
| 早停 l2 | best_iter=1 | 用 RankIC |
| GRU 形状 (1,) | 全截面同分 | 修 `h[-1]` |
| 烟测假结论 | `--max-codes 60` | 只验证管线 |
| trials 不记录 | DSR 失真 | 全量登记 |

---

## 7. 已知坑（组合/治理）

| 坑 | 现象 | 处理 |
|---|---|---|
| 用弱信号做 MVO | 权重极端/亏损 | 风险模型定权 |
| 同因子多标的 | 假分散 | 看因子暴露 |
| 相关性突变 | 危机双杀 | 压力测试 |
| 杠杆叠加 | 爆仓 | 总杠杆上限 |
| 熔断太近/太远 | 频繁/太晚 | 回测校准 |
| A 级为空 | 以为失败 | 诚实状态 |
| 综合分=准入 | 误判 | 两套口径 |

---

## 8. 文件/路径约定

- 报告：`ai_invest/ai_trading/doc/backtest/YYYY-MM-DD_*.md`；
- 产物：`output/`、`summary/`、`runs/`；
- 模型：`models/`、`runs/`；
- 数据：`data/`、`db/`、`raw/`、`export/`；
- 论文：`papers/pdf`、`papers/txt`、`papers.json`、`INDEX.md`。

**不要**：
- 把大文件（PDF/数据）提交到 git（看 `.gitignore`）；
- 覆盖旧结果（用 `--tag`）；
- 删除失败结果。

---

## 9. 故障排查

| 症状 | 可能原因 | 处理 |
|---|---|---|
| `ModuleNotFoundError` | PYTHONPATH/环境 | 设 PYTHONPATH/装依赖 |
| 中文乱码 | 编码 | UTF-8 |
| 数据为空 | 路径/日期 | 查路径/区间 |
| 回测全 0 | 信号/成交 | 查信号/价格 |
| 结果与报告不符 | 数据更新/seed | 记录差异 |
| 内存爆 | 全市场/大模型 | 分块/降采样 |
| 训练慢 | CPU/数据 | 用 fleet/GPU |
| LLM 超时 | API/配额 | 重试/降级 |

---

## 10. 复现检查清单

- [ ] 环境/版本记录？
- [ ] 数据版本/路径？
- [ ] 窗口/池/成本？
- [ ] seed？
- [ ] 输出目录？
- [ ] 与报告差异？
- [ ] 差异原因？
- [ ] 试验登记？

---

## 11. 下一步

- 想看论文：去 [09_papers/00_literature_map.md](../17_quant_wiki/047_00_literature_map.md)
- 想看公式/清单：去 [10_toolbox/00_formulas_metrics.md](../17_quant_wiki/050_00_formulas_metrics.md)
- 想看项目全景：去 [08_project/00_project_landscape.md](../17_quant_wiki/043_00_project_landscape.md)
- 想回到总目录：去 [README.md](../17_quant_wiki/000_README.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
