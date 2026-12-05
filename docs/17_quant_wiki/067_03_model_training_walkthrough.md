---
title: 12-03 · 模型训练实战：LightGBM、标签、走前验证与模型注册
part: 17_quant_wiki
order: 67
desc: 这一章从代码层讲：一个 A 股选股模型怎么训、怎么验证、怎么注册、怎么避免过拟合。
origin: ai_quant_fund_know/12_bottomup/03_model_training_walkthrough.md
source: wiki
---
# 12-03 · 模型训练实战：LightGBM、标签、走前验证与模型注册

> 这一章从代码层讲：**一个 A 股选股模型怎么训、怎么验证、怎么注册、怎么避免过拟合。**
> 以本项目最常用的 LightGBM 为例，方法可迁移到 XGBoost/CatBoost/GRU。

---

## 1. 训练流程

```text
数据 → 特征（rank/zscore） → 标签（未来收益）
  → 训练/验证/测试切分（walk-forward + purge/embargo）
  → 模型（LGBM）
  → 早停（验证集 RankIC）
  → 预测/打分
  → 模型卡/注册
```

---

## 2. 代码位置

| 功能 | 文件 |
|---|---|
| LGBM 生产预测 | `ai_invest/ai_trading/my_trading/predict/predict_lgbm_w4_pit_csi300.py` |
| 双引擎 | `predict_dual_w4b_pit.py` |
| AFT | `predict_aft_w4_pit.py` |
| GRU | `predict_gru_w4_pit.py` |
| 多因子 LGBM | `ai_invest/ai_trading_factors/models/registry.py` |
| 模型注册 | `ai_invest/ai_trading_sim/engine/model_registry.py` |
| 模型卡 | `model_card.py` |
| 推理 | `predictor.py` / `inference.py` |
| 训练 | `training.py` |

---

## 3. 标签

### 3.1 常见标签

| 标签 | 定义 | 适合 |
|---|---|---|
| 未来 5 日收益 | `close.shift(-5)/close - 1` | 短线 |
| 未来 10 日收益 | `shift(-10)` | 中线 |
| 超额收益 | 减基准 | 选股 α |
| 截面 rank | 排序 | 稳健 |
| 三重障碍 | TP/SL/时间 | 交易 |

### 3.2 标签注意

- 与持有期匹配；
- 用 PIT 价格；
- 不要用未来财务；
- 标签变换（zscore/winsor/rank）会影响模型；
- 本项目 M2 实验：`trimmed` 等变体未必更好。

---

## 4. 特征

### 4.1 特征类型

- 量价（动量/反转/波动/流动性/量价）；
- 基本面（价值/质量/成长）；
- 行业/市值中性化；
- 事件/文本（如系统 B）。

### 4.2 特征处理

```python
# 截面 rank（本项目常用）
X = features.rank(axis=1, pct=True)
# 或 zscore
X = (features - features.mean()) / features.std()
```

**注意**：
- 只用训练窗统计量；
- 预测时用同一变换；
- 树模型可处理缺失。

---

## 5. 切分

```text
|---- train 5y ----|-- valid 1y --|-- test 1y --|
```

- walk-forward：滚动前移；
- purge/embargo：挖掉标签重叠；
- 不能随机打乱；
- 不能测试集调参。

---

## 6. LightGBM 训练示例

```python
import lightgbm as lgb

params = dict(
    objective='regression',
    metric='None',          # 用自定义 RankIC
    learning_rate=0.03,
    num_leaves=31,
    feature_fraction=0.8,
    bagging_fraction=0.8,
    bagging_freq=1,
    min_data_in_leaf=200,
    verbose=-1,
)

def rank_ic(preds, dataset):
    y = dataset.get_label()
    # 按日期分组算 RankIC，返回均值
    ...

dtrain = lgb.Dataset(X_train, y_train)
dvalid = lgb.Dataset(X_valid, y_valid, reference=dtrain)
model = lgb.train(
    params, dtrain, num_boost_round=2000,
    valid_sets=[dvalid], feval=rank_ic,
    callbacks=[lgb.early_stopping(100)],
)
```

**本项目踩过的坑**：
- 标签 zscore + 特征 rank 下，l2 早停会在第 1 棵树停机（预测全 0）；
- 改用自定义 `feval=RankIC`，W4 实测 iter 1→37、IC +0.043→+0.051。

---

## 7. 模型评估

| 层 | 指标 |
|---|---|
| 预测 | RankIC/ICIR/命中率 |
| 回测 | 年化/Sharpe/MDD/换手 |
| 稳健 | 分窗/参数/滑点/seed |
| 统计 | trials/DSR/PBO |
| 治理 | A/B/C |

---

## 8. 模型注册/模型卡

### 8.1 注册

```python
from engine.model_registry import ModelRegistry, scan_model_dir
artifact = scan_model_dir("path/to/model")
registry = ModelRegistry("models.db")
registry.register(artifact)
```

### 8.2 模型卡

```yaml
model_id: mdl_lgbm_a158_v3
version: 3.1.0
family: lightgbm
features: alpha158
train_window: 2016-2024
valid_window: 2024-2025
test_window: 2025-2026
metrics: {rank_ic: 0.041, icir: 0.52, sharpe: 1.42, mdd: -0.118}
capacity: 300000000
status: candidate
```

---

## 9. 训练命令（示例）

```powershell
cd ai_invest\ai_trading\my_trading\predict
python predict_lgbm_w4_pit_csi300.py
python predict_dual_w4b_pit.py
python verify_predict_prices.py
```

产物：
- 预测分数；
- 回测结果；
- 模型文件；
- 报告。

---

## 10. 常见坑

| 坑 | 现象 | 修正 |
|---|---|---|
| 早停 l2 | iter=1 | RankIC |
| 特征泄漏 | IC 高 | PIT |
| 标签 horizon 不一致 | 比较错 | 统一 h5/h10 |
| 单 seed | 运气 | 多 seed |
| 测试集调参 | 过拟合 | 预注册 |
| 不记录 trials | DSR 失真 | 账本 |

---

## 11. 检查清单

- [ ] 标签/持有期匹配？
- [ ] 特征 PIT？
- [ ] 切分/purge/embargo？
- [ ] 早停 RankIC？
- [ ] 多 seed？
- [ ] 分窗/参数/滑点？
- [ ] 模型卡/注册？
- [ ] trials/DSR/PBO？

---

## 12. 下一步

- 回测引擎：去 [12_bottomup/04_backtest_engine_walkthrough.md](../17_quant_wiki/068_04_backtest_engine_walkthrough.md)
- 组合优化：去 [12_bottomup/05_portfolio_optimizer_walkthrough.md](../17_quant_wiki/069_05_portfolio_optimizer_walkthrough.md)
- 模型评估：去 [05_evaluation/00_framework_and_metrics.md](../17_quant_wiki/024_00_framework_and_metrics.md)
- 项目模型：去 [08_project/01_data_model_strategy_assets.md](../17_quant_wiki/044_01_data_model_strategy_assets.md)

---

> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。
