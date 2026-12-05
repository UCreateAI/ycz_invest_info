"""图表注册表。

每张图 = 一个 key + 元信息（标题=结论句 / 单位 / 来源 / 图注 / 最小样本量）。
文档中用 ``{{chart:key}}`` 引用。

实现分散在同目录 ``part_*.py``，导入本包时自动注册。
"""
from __future__ import annotations

import traceback
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

from .. import chartlib as cl
from .. import config
from ..datasets import ds, meta
from ..stats import clean


@dataclass
class ChartSpec:
    key: str
    part: str
    title: str
    note: str = ""
    unit: str = ""
    source: str = ""
    min_obs: int = 20
    fn: Callable | None = None
    built: Path | None = None


CHARTS: dict[str, ChartSpec] = {}


def chart(key, part, title, note="", unit="", source="", min_obs=20):
    def deco(fn):
        CHARTS[key] = ChartSpec(key=key, part=part, title=title, note=note,
                                unit=unit, source=source, min_obs=min_obs, fn=fn)
        return fn
    return deco


def path_of(key: str) -> Path:
    return config.CHARTS_DIR / CHARTS[key].part / f"{key}.png"


TITLE_MISMATCH: list[str] = []


def build(key: str) -> tuple[ChartSpec, str | None]:
    """生成单张图，返回 (spec, error)。"""
    spec = CHARTS[key]
    if spec.fn is None:
        return spec, "未实现"
    p = path_of(key)
    recorded: list[str] = []
    orig = cl.finish

    def spy(fig, title, *a, **kw):
        recorded.append(title)
        return orig(fig, title, *a, **kw)

    cl.finish = spy
    try:
        spec.fn(p)
        spec.built = p
        if recorded and recorded[0] != spec.title:
            TITLE_MISMATCH.append(
                f"{key}: 装饰器标题与绘制标题不一致\n  装饰器：{spec.title}\n  绘制：  {recorded[0]}")
        return spec, None
    except Exception:
        return spec, traceback.format_exc(limit=3)
    finally:
        cl.finish = orig


def S(key: str, extra: str = "") -> str:
    """标准来源行。key 可为数据集 key，也可为自由文本（多数据集）。"""
    from ..datasets import DATASETS

    if key in DATASETS:
        m = meta(key)
        try:
            df = ds(key)
            asof = str(df.index.max())[:10] if len(df) else "-"
        except Exception:
            asof = "-"
        s = f"来源：{m.source}（{key}）· 截至 {asof}"
    else:
        s = f"来源：{key}"
    if extra:
        s += f" · {extra}"
    return s


def sub(unit: str = "", freq: str = "", extra: str = "") -> str:
    parts = []
    if unit:
        parts.append(f"单位：{unit}")
    if freq:
        parts.append(f"频率：{freq}")
    if extra:
        parts.append(extra)
    return "　".join(parts)


def cols(data) -> pd.DataFrame:
    """data 可为数据集 key 或 (key, [列]) 。"""
    if isinstance(data, tuple):
        key, cs = data
        df = ds(key)
        return df[[c for c in cs if c in df.columns]]
    return ds(data)


# ---------------------------------------------------------------- 由本包引入各分册
from . import part_00_04  # noqa: E402,F401
from . import part_05_09  # noqa: E402,F401
from . import part_10_15  # noqa: E402,F401
from . import part_25  # noqa: E402,F401