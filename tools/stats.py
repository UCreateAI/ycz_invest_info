"""统计量计算：把数据集压缩成文档可内联引用的单值。

输出 ``data/stats.json``，每条记录包含 value / fmt / n_obs / as_of / dataset / formula，
从而支持「数字可溯源」。
"""
from __future__ import annotations

import json
import math
from typing import Callable

import numpy as np
import pandas as pd

from . import config
from .datasets import DATASETS, ds

# ---------------------------------------------------------------- 基础指标


def _ann_factor(idx: pd.DatetimeIndex) -> float:
    """根据中位间隔推断年化因子。"""
    if len(idx) < 3:
        return 1.0
    days = np.median(np.diff(idx.values).astype("timedelta64[D]").astype(float))
    if days <= 3:
        return 252.0
    if days <= 9:
        return 52.0
    if days <= 45:
        return 12.0
    if days <= 120:
        return 4.0
    return 1.0


def clean(s: pd.Series) -> pd.Series:
    s = pd.to_numeric(s, errors="coerce")
    return s.replace([np.inf, -np.inf], np.nan).dropna()


def total_return(s: pd.Series) -> float:
    s = clean(s)
    if len(s) < 2 or s.iloc[0] == 0:
        return np.nan
    return (s.iloc[-1] / s.iloc[0] - 1) * 100


def cagr(s: pd.Series) -> float:
    s = clean(s)
    if len(s) < 2 or s.iloc[0] <= 0 or s.iloc[-1] <= 0:
        return np.nan
    yrs = (s.index[-1] - s.index[0]).days / 365.25
    if yrs <= 0.25:
        return np.nan
    return ((s.iloc[-1] / s.iloc[0]) ** (1 / yrs) - 1) * 100


def ann_vol(s: pd.Series) -> float:
    s = clean(s)
    if len(s) < 20:
        return np.nan
    r = s.pct_change().dropna()
    if r.empty:
        return np.nan
    return float(r.std() * math.sqrt(_ann_factor(s.index)) * 100)


def ann_vol_diff(s: pd.Series) -> float:
    """对已是收益率/差值序列（非价格）的年化波动。"""
    s = clean(s)
    if len(s) < 20:
        return np.nan
    return float(s.std() * math.sqrt(_ann_factor(s.index)))


def max_dd(s: pd.Series) -> float:
    s = clean(s)
    if len(s) < 3:
        return np.nan
    peak = s.cummax()
    dd = s / peak - 1
    return float(dd.min() * 100)


def underwater(s: pd.Series) -> pd.Series:
    s = clean(s)
    return (s / s.cummax() - 1) * 100


def pct_rank(s: pd.Series) -> float:
    s = clean(s)
    if len(s) < 5:
        return np.nan
    return float((s < s.iloc[-1]).mean() * 100)


def yoy(s: pd.Series, periods: int = 12) -> float:
    s = clean(s)
    if len(s) <= periods:
        return np.nan
    return float((s.iloc[-1] / s.iloc[-1 - periods] - 1) * 100)


def diff_periods(s: pd.Series, periods: int = 12) -> float:
    s = clean(s)
    if len(s) <= periods:
        return np.nan
    return float(s.iloc[-1] - s.iloc[-1 - periods])


def sharpe(s: pd.Series, rf_col: pd.Series | None = None) -> float:
    s = clean(s)
    if len(s) < 30:
        return np.nan
    r = s.pct_change().dropna()
    if r.std() == 0:
        return np.nan
    return float(r.mean() / r.std() * math.sqrt(_ann_factor(s.index)))


def corr(a: pd.Series, b: pd.Series, min_obs: int = 60) -> float:
    df = pd.concat([clean(a), clean(b)], axis=1, join="inner").dropna()
    if len(df) < min_obs:
        return np.nan
    return float(df.iloc[:, 0].corr(df.iloc[:, 1]))


def rolling_corr(a: pd.Series, b: pd.Series, window: int) -> pd.Series:
    ra = clean(a).pct_change()
    rb = clean(b).pct_change()
    df = pd.concat([ra, rb], axis=1, join="inner").dropna()
    if len(df) < window:
        return pd.Series(dtype=float)
    return df.iloc[:, 0].rolling(window).corr(df.iloc[:, 1]).dropna()


# ---------------------------------------------------------------- 自动统计

FMT_PLAIN = ",.2f"
FMT_PCT = ",.1f"
FMT_INT = ",.0f"


def _rec(value, fmt, dataset, formula, n_obs, as_of):
    if isinstance(value, (np.floating, np.integer)):
        value = float(value)
    if isinstance(value, float) and (math.isnan(value) or math.isinf(value)):
        value = None
    return {
        "value": value,
        "fmt": fmt,
        "dataset": dataset,
        "formula": formula,
        "n_obs": int(n_obs),
        "as_of": as_of,
    }


def compute_all() -> dict:
    out: dict[str, dict] = {}
    for key, d in DATASETS.items():
        try:
            df = ds(key)
        except Exception:
            continue
        if df is None or len(df) == 0:
            continue
        if not isinstance(df.index, pd.DatetimeIndex):
            # 截面数据（行业/公司名单）没有时间序列统计，跳过
            continue
        as_of = str(df.index.max())[:10]
        out[f"{key}.n"] = _rec(len(df), FMT_INT, key, "len(df)", len(df), as_of)
        out[f"{key}.as_of"] = _rec(as_of, "s", key, "max(index)", len(df), as_of)
        out[f"{key}.first"] = _rec(str(df.index.min())[:10], "s", key, "min(index)", len(df), as_of)

        for col in df.columns:
            s = df[col]
            if not pd.api.types.is_numeric_dtype(s):
                continue
            v = clean(s)
            if len(v) < 2:
                continue
            c = str(col).replace(" ", "_")
            base = f"{key}.{c}"
            items = {
                "last": (v.iloc[-1], FMT_PLAIN),
                "first": (v.iloc[0], FMT_PLAIN),
                "min": (v.min(), FMT_PLAIN),
                "max": (v.max(), FMT_PLAIN),
                "mean": (v.mean(), FMT_PLAIN),
                "median": (v.median(), FMT_PLAIN),
                "std": (v.std(), FMT_PLAIN),
                "p5": (v.quantile(0.05), FMT_PLAIN),
                "p95": (v.quantile(0.95), FMT_PLAIN),
                "pct": (total_return(v), FMT_PCT),
                "cagr": (cagr(v), FMT_PCT),
                "vol": (ann_vol(v), FMT_PCT),
                "maxdd": (max_dd(v), FMT_PCT),
                "pctile": (pct_rank(v), FMT_INT),
                "chg": (v.iloc[-1] - v.iloc[0], FMT_PLAIN),
                "yoy": (yoy(v), FMT_PCT),
                "sharpe": (sharpe(v), FMT_PLAIN),
                "start": (str(v.index.min())[:10], "s"),
                "end": (str(v.index.max())[:10], "s"),
            }
            for field, (val, fmt) in items.items():
                out[f"{base}.{field}"] = _rec(val, fmt, key, f"{field}({col})", len(v), as_of)

    out.update(_extras())
    return out


# ---------------------------------------------------------------- 补充统计


def _pair(a, b):
    return concat_pair(a, b)


def concat_pair(a: pd.Series, b: pd.Series) -> pd.DataFrame:
    return pd.concat([clean(a), clean(b)], axis=1, join="inner").dropna()


def _extras() -> dict:
    out = {}

    def put(name, value, fmt, dataset, formula, n, as_of):
        out[name] = _rec(value, fmt, dataset, formula, n, as_of)

    # 股债相关性（日收益，全样本）
    try:
        eq = ds("us_style")["SPY"]
        bd = ds("bond_etf")["tlt"]
        p = concat_pair(eq, bd)
        r = p.pct_change().dropna()
        rc = r.iloc[:, 0].rolling(63).corr(r.iloc[:, 1]).dropna()
        put("corr.spy_tlt", float(r.iloc[:, 0].corr(r.iloc[:, 1])), ",.2f", "us_style+bond_etf",
            "corr(daily returns SPY, TLT)", len(r), str(p.index.max())[:10])
        put("corr.spy_tlt.63d_last", float(rc.iloc[-1]), ",.2f", "us_style+bond_etf",
            "63d rolling corr, last", len(rc), str(p.index.max())[:10])
        put("corr.spy_tlt.63d_min", float(rc.min()), ",.2f", "us_style+bond_etf",
            "min of 63d rolling corr", len(rc), str(p.index.max())[:10])
        put("corr.spy_tlt.63d_max", float(rc.max()), ",.2f", "us_style+bond_etf",
            "max of 63d rolling corr", len(rc), str(p.index.max())[:10])
    except Exception:
        pass

    # A 股与黄金、A 股与美债
    try:
        csi = ds("cn_index")["CSI300"]
        gold = ds("cn_etf")["GoldETF"]
        put("corr.csi_gold", corr(csi, gold, 200), ",.2f", "cn_index+cn_etf",
            "corr(daily returns CSI300, GoldETF)", 1000, str(csi.index.max())[:10])
    except Exception:
        pass

    # 全 A 估值分位
    try:
        v = ds("cn_valuation")
        for col in ("pe_median", "pb_median", "roe_median"):
            s = clean(v[col])
            if len(s):
                put(f"cn_valuation.{col}.pctile", pct_rank(s), FMT_INT, "cn_valuation",
                    f"percentile rank of last {col}", len(s), str(v.index.max())[:10])
    except Exception:
        pass

    # 负面事件：各组超额收益
    try:
        ne = ds("neg_events")
        for et, g in ne.groupby("event_type"):
            if len(g) < 50:
                continue
            put(f"neg.{et}.e20", float(g["excess_20d"].mean() * 100 if abs(g["excess_20d"].mean()) < 1 else g["excess_20d"].mean()),
                ",.2f", "neg_events", f"mean(excess_20d) of {et}", len(g),
                str(ne.index.max())[:10])
    except Exception:
        pass

    # 因子 IC（A 股）
    try:
        for name, val in factor_ic().items():
            put(f"ic.{name}", val["ic_mean"], ",.3f", "cn_factors",
                f"mean rank-IC of {name}", val["n_months"], val["as_of"])
            put(f"ic.{name}.ir", val["ic_ir"], ",.2f", "cn_factors",
                f"ICIR of {name}", val["n_months"], val["as_of"])
            put(f"ic.{name}.t", val["t_stat"], ",.2f", "cn_factors",
                f"t-stat of mean IC of {name}", val["n_months"], val["as_of"])
            put(f"ic.{name}.pos", val["pos_rate"], ",.0f", "cn_factors",
                f"share of months with positive IC, {name}", val["n_months"], val["as_of"])
    except Exception:
        pass

    # 尾部风险度量（沪深300）
    try:
        px = clean(ds("cn_index")["CSI300"])
        r = px.pct_change().dropna() * 100
        var95 = float(r.quantile(0.05))
        es95 = float(r[r <= var95].mean())
        put("risk.csi300.var95", var95, ",.2f", "cn_index",
            "5% quantile of daily returns (%)", len(r), str(px.index.max())[:10])
        put("risk.csi300.es95", es95, ",.2f", "cn_index",
            "mean of returns below VaR (%)", len(r), str(px.index.max())[:10])
        put("risk.csi300.vol", ann_vol(px), ",.1f", "cn_index",
            "annualized vol (%)", len(r), str(px.index.max())[:10])
    except Exception:
        pass

    # 债券久期风险
    try:
        tlt = clean(ds("bond_etf")["tlt"])
        put("risk.tlt.maxdd", max_dd(tlt), ",.1f", "bond_etf",
            "max drawdown of TLT price (%)", len(tlt), str(tlt.index.max())[:10])
        put("risk.tlt.pct", total_return(tlt), ",.1f", "bond_etf",
            "total price change since 2014 (%)", len(tlt), str(tlt.index.max())[:10])
    except Exception:
        pass

    return out


# ---------------------------------------------------------------- 因子 IC

_IC_CACHE: dict | None = None

IC_FACTORS = {
    "earnings_yield": "盈利收益率",
    "pb": "市净率",
    "ps_ttm": "市销率",
    "fcf_yield": "自由现金流收益率",
    "ret20": "20日动量",
    "ret120": "120日动量",
    "vol20": "20日波动",
    "turn_z20": "换手率z",
    "amt_ratio20": "成交额比",
    "illiq20": "非流动性",
    "max5_20": "极端收益",
    "skew60": "偏度",
}


def factor_ic() -> dict:
    """逐月计算因子与下月收益的 Spearman 秩相关。"""
    global _IC_CACHE
    if _IC_CACHE is not None:
        return _IC_CACHE
    res = {}
    df = ds("cn_factors").reset_index()
    if df is None or df.empty:
        _IC_CACHE = res
        return res
    df["fwd_ret"] = df.groupby("symbol")["ret1"].shift(-1)
    df = df.dropna(subset=["fwd_ret"])
    months = sorted(df["month"].unique())
    close_months = set(months[-1:])

    for f, label in IC_FACTORS.items():
        if f not in df.columns:
            continue
        ics = []
        for m, g in df.groupby("month"):
            if m in close_months:
                continue
            gg = g[[f, "fwd_ret"]].dropna()
            if len(gg) < 100:
                continue
            ic = gg[f].corr(gg["fwd_ret"], method="spearman")
            if pd.notna(ic):
                ics.append(ic)
        if len(ics) < 6:
            continue
        s = pd.Series(ics)
        mean = float(s.mean())
        std = float(s.std())
        res[f] = {
            "label": label,
            "ic_mean": mean,
            "ic_std": std,
            "ic_ir": float(mean / std) if std else np.nan,
            "t_stat": float(mean / std * math.sqrt(len(s))) if std else np.nan,
            "pos_rate": float((s > 0).mean() * 100),
            "n_months": int(len(s)),
            "as_of": str(pd.Timestamp(months[-1]))[:10],
            "series": s,
        }
    _IC_CACHE = res
    return res


def factor_ic_table() -> pd.DataFrame:
    ic = factor_ic()
    rows = []
    for f, v in ic.items():
        rows.append({
            "因子": v["label"],
            "字段": f,
            "平均IC": v["ic_mean"],
            "IC标准差": v["ic_std"],
            "ICIR": v["ic_ir"],
            "t值": v["t_stat"],
            "正IC占比(%)": v["pos_rate"],
            "月数": v["n_months"],
        })
    df = pd.DataFrame(rows).sort_values("平均IC", key=lambda s: s.abs(), ascending=False)
    return df.reset_index(drop=True)


def save(stats: dict) -> None:
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    p = config.DATA_DIR / "stats.json"
    slim = {k: {kk: vv for kk, vv in v.items() if kk != "series"} for k, v in stats.items()}
    p.write_text(json.dumps(slim, ensure_ascii=False, indent=1), encoding="utf-8")


def load() -> dict:
    p = config.DATA_DIR / "stats.json"
    if not p.exists():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))