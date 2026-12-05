"""只读数据访问层。

- 所有连接以 SQLite URI `mode=ro` 打开，构建过程绝不写入源库。
- 提供三个原语：sql() / series() / prices()。
"""
from __future__ import annotations

import sqlite3
from functools import lru_cache
from typing import Iterable, Sequence

import numpy as np
import pandas as pd

from . import config

_DBS = {
    "eco": config.DB_ECO,
    "ashare": config.DB_ASHARE,
    "company": config.DB_COMPANY,
    "market": config.DB_MARKET,
    "negative": config.DB_NEGATIVE,
    "local": config.DB_LOCAL,
}

QUERY_LOG: list[tuple[str, str, int]] = []


@lru_cache(maxsize=8)
def _conn(name: str) -> sqlite3.Connection:
    path = _DBS[name]
    if not path.exists():
        raise FileNotFoundError(f"找不到数据源：{path}")
    con = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    con.execute("PRAGMA query_only = ON")
    return con


def sql(db: str, query: str, params: Sequence = ()) -> pd.DataFrame:
    """执行查询，返回 DataFrame。记录到 QUERY_LOG 供审计。"""
    df = pd.read_sql_query(query, _conn(db), params=tuple(params))
    QUERY_LOG.append((db, " ".join(query.split())[:200], len(df)))
    return df


# ---------------------------------------------------------------- 序列

def series(ids: Iterable[str], db: str = "eco") -> pd.DataFrame:
    """长表 → 宽表：返回 index=date, columns=series_id。

    缺失不补、不外推。
    """
    ids = list(ids)
    marks = ",".join("?" * len(ids))
    q = f"SELECT series_id, date, value FROM obs_series WHERE series_id IN ({marks})"
    df = sql(db, q, ids)
    if df.empty:
        return pd.DataFrame()
    wide = df.pivot_table(index="date", columns="series_id", values="value", aggfunc="last")
    wide.index = pd.to_datetime(wide.index)
    wide = wide.sort_index()
    wide.index.name = "date"
    return wide


def series_renamed(pairs: Sequence[tuple[str, str]], db: str = "eco") -> pd.DataFrame:
    """[(series_id, 列名)] → 宽表，列名按给定顺序。"""
    ids = [p[0] for p in pairs]
    wide = series(ids, db=db)
    if wide.empty:
        return wide
    out = pd.DataFrame(index=wide.index)
    for sid, name in pairs:
        if sid in wide.columns:
            out[name] = wide[sid]
    return out


# ---------------------------------------------------------------- 行情

def prices(ids: Iterable[str], field: str = "close", db: str = "eco") -> pd.DataFrame:
    """多标的行情 → 宽表。"""
    ids = list(ids)
    marks = ",".join("?" * len(ids))
    q = f"SELECT instrument_id, date, {field} AS v FROM obs_price WHERE instrument_id IN ({marks})"
    df = sql(db, q, ids)
    if df.empty:
        return pd.DataFrame()
    wide = df.pivot_table(index="date", columns="instrument_id", values="v", aggfunc="last")
    wide.index = pd.to_datetime(wide.index)
    wide = wide.sort_index()
    wide.index.name = "date"
    return wide


def split_adjust(df: pd.DataFrame, thresh_down: float = -0.35,
                 thresh_up: float = 0.80) -> pd.DataFrame:
    """按「单日异常跳变」近似修复未复权的拆股/并股。

    数据源未提供 adj_close，部分 ETF 在 2026 年发生 2:1 拆股，
    会造成一年收益被低估约一半。这里把跳变日之前的序列整体缩放，
    使其与跳变日之后连续。仅用于价格指数类的相对比较。
    """
    out = df.copy()
    for c in out.columns:
        s = pd.to_numeric(out[c], errors="coerce")
        r = s.pct_change(fill_method=None)
        jumps = r[(r < thresh_down) | (r > thresh_up)]
        if jumps.empty:
            continue
        factor = pd.Series(1.0, index=s.index)
        for dt, _ in jumps.items():
            i = s.index.get_loc(dt)
            if i == 0:
                continue
            ratio = s.iloc[i] / s.iloc[i - 1]
            if not np.isfinite(ratio) or ratio <= 0:
                continue
            factor.iloc[:i] *= ratio
        out[c] = s * factor
    return out


def ohlc(instrument_id: str, db: str = "eco") -> pd.DataFrame:
    q = (
        "SELECT date, open, high, low, close, volume, amount FROM obs_price "
        "WHERE instrument_id = ? ORDER BY date"
    )
    df = sql(db, q, [instrument_id])
    if df.empty:
        return df
    df["date"] = pd.to_datetime(df["date"])
    return df.set_index("date")


def table_cols(db: str, table: str) -> list[str]:
    return [r[1] for r in _conn(db).execute(f'PRAGMA table_info("{table}")')]


def has_table(db: str, table: str) -> bool:
    q = "SELECT 1 FROM sqlite_master WHERE type IN ('table','view') AND name = ?"
    return bool(_conn(db).execute(q, (table,)).fetchone())