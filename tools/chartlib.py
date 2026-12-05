"""图表工厂：统一主题、常用图型、标题/来源排版。

所有图都是静态 PNG，白底，供离线阅读与打印。
"""
from __future__ import annotations

import math
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from matplotlib.ticker import FuncFormatter, MaxNLocator

from . import config
from .stats import ann_vol, clean, max_dd, underwater

_FONT: str | None = None


def font() -> str:
    global _FONT
    if _FONT:
        return _FONT
    have = {f.name for f in font_manager.fontManager.ttflist}
    for cand in config.FONT_CANDIDATES:
        if cand in have:
            _FONT = cand
            break
    else:
        _FONT = "DejaVu Sans"
    return _FONT


def setup() -> None:
    f = font()
    plt.rcParams.update({
        "font.family": "sans-serif",
        "font.sans-serif": [f, "DejaVu Sans"],
        "font.size": 9,
        "axes.titlesize": 11,
        "axes.labelsize": 9,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.fontsize": 8,
        "axes.unicode_minus": False,
        "figure.facecolor": "white",
        "axes.facecolor": "white",
        "savefig.facecolor": "white",
        "axes.edgecolor": config.SPINE_COLOR,
        "axes.linewidth": 0.8,
        "axes.grid": False,
        "grid.color": config.GRID_COLOR,
        "grid.linewidth": 0.8,
        "lines.linewidth": 1.5,
        "figure.autolayout": False,
    })


# ---------------------------------------------------------------- 画布

def new(w=7.2, h=3.8, nrows=1, ncols=1, sharex=False, heights=None, wspace=0.12,
        hspace=0.28):
    setup()
    fig, axes = plt.subplots(
        nrows, ncols, figsize=(w, h), sharex=sharex,
        gridspec_kw={"height_ratios": heights} if heights else None,
        squeeze=False,
    )
    fig.subplots_adjust(left=0.085, right=0.975, top=0.76, bottom=0.19,
                        wspace=wspace, hspace=hspace)
    return fig, axes.ravel() if nrows * ncols > 1 else axes[0, 0]


def clean_ax(ax, grid_axis="y"):
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(config.SPINE_COLOR)
    if grid_axis:
        ax.grid(True, axis=grid_axis, color=config.GRID_COLOR, lw=0.8, zorder=0)
        ax.set_axisbelow(True)
    ax.tick_params(colors=config.MUTED_COLOR, length=3, width=0.7)


# ---------------------------------------------------------------- 数据整形

def indexed(df: pd.DataFrame, base: float = 100.0) -> pd.DataFrame:
    """按每列首个有效值归一化。"""
    out = df.copy()
    for c in out.columns:
        s = clean(out[c])
        if len(s):
            out[c] = out[c] / s.iloc[0] * base
    return out


def resample_month_end(df: pd.DataFrame) -> pd.DataFrame:
    return df.resample("ME").last()


def rolling(s: pd.Series, win: int, how: str = "mean") -> pd.Series:
    return getattr(clean(s).rolling(win, min_periods=max(3, win // 3)), how)()


# ---------------------------------------------------------------- 图型

def plot_lines(ax, df, labels=None, colors=None, lw=1.5, dashes=None, alpha=1.0,
               zorder=3, smooth_ma=0):
    cols = list(df.columns)
    labels = labels or {c: str(c) for c in cols}
    colors = colors or {}
    for i, c in enumerate(cols):
        s = df[c]
        if smooth_ma:
            s = rolling(s, smooth_ma)
        kw = {}
        if dashes and c in dashes:
            kw["dashes"] = dashes[c]
        ax.plot(s.index, s.values, lw=kw.pop("lw", lw), label=labels.get(c, c),
                color=colors.get(c, config.PALETTE[i % len(config.PALETTE)]),
                alpha=alpha, zorder=zorder, **kw)
    return ax


def zero_line(ax, color="#9aa5b1", lw=0.8):
    ax.axhline(0, color=color, lw=lw, zorder=1)


def shade(ax, start, end, color="#f1f5f9", alpha=1.0):
    ax.axvspan(pd.Timestamp(start), pd.Timestamp(end), color=color, alpha=alpha, zorder=0)


def annotate(ax, xy, text, xytext=None, color=None, fontsize=8, arrow=True, ha="left"):
    kw = dict(fontsize=fontsize, color=color or config.TEXT_COLOR, ha=ha,
              va="center", zorder=5)
    if arrow:
        kw["arrowprops"] = dict(arrowstyle="-", color=color or config.MUTED_COLOR,
                                lw=0.7, shrinkA=0, shrinkB=2)
    ax.annotate(text, xy=xy, xytext=xytext, **kw)


def date_axis(ax, years_only=True, rot=0):
    lo, hi = ax.get_xlim()
    span = float(hi - lo)  # 天数（matplotlib date numbers）
    if span <= 0:
        return
    if span < 120:
        loc, fmt = mdates.DayLocator(interval=15), "%m-%d"
    elif span < 500:
        loc, fmt = mdates.MonthLocator(interval=2), "%Y-%m"
    elif span < 1200:
        loc, fmt = mdates.MonthLocator(interval=4), "%Y-%m"
    elif span < 3000:
        loc, fmt = mdates.YearLocator(), "%Y"
    else:
        loc, fmt = mdates.YearLocator(2), "%Y"
    ax.xaxis.set_major_locator(loc)
    ax.xaxis.set_major_formatter(mdates.DateFormatter(fmt))
    ax.tick_params(axis="x", labelrotation=rot)


def pct_fmt(ax, decimals=0):
    ax.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v:.{decimals}f}%"))


def legend(ax, ncol=4, loc="lower left", outside=True, frame=False):
    kw = dict(ncol=ncol, loc=loc, frameon=frame, fontsize=8,
              handlelength=1.8, columnspacing=1.2, handletextpad=0.5)
    if outside:
        kw.update(bbox_to_anchor=(0, 1.0), loc="lower left")
    ax.legend(**kw)


# ---------------------------------------------------------------- 标题与保存

def finish(fig, title, subtitle="", source="", note="", ylab=None, ax=None):
    """统一标题/副标题/来源行。

    title 写在图上方左侧（结论句），subtitle 为口径与单位。
    """
    fig.text(0.085, 0.965, title, fontsize=11.5, fontweight="bold",
             color=config.TEXT_COLOR, ha="left", va="top")
    sub = subtitle
    if note:
        sub = f"{sub}　{note}" if sub else note
    if sub:
        fig.text(0.085, 0.905, sub, fontsize=8, color=config.MUTED_COLOR,
                 ha="left", va="top")
    if ylab and ax is not None:
        ax.set_ylabel(ylab, color=config.MUTED_COLOR, fontsize=8.5)
    if source:
        fig.text(0.975, 0.018, source, fontsize=6.5, color="#9aa5b1",
                 ha="right", va="bottom")
    return fig


def save(fig, path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path, dpi=config.DPI, bbox_inches="tight", pad_inches=0.12,
                facecolor="white")
    plt.close(fig)
    return path


# ---------------------------------------------------------------- 常用图表模板

def chart_line(df, title, subtitle, source, path, labels=None, colors=None,
               indexed_=False, zero=False, logy=False, ylab=None, ncol=4,
               smooth_ma=0, note="", h=None, shade_ranges=(), annots=(),
               ylim=None, legend_loc="upper left"):
    setup()
    fig, ax = new(h=h or config.FIGSIZE[1])
    d = indexed(df) if indexed_ else df
    plot_lines(ax, d, labels=labels, colors=colors, smooth_ma=smooth_ma)
    if zero:
        zero_line(ax)
    for rng in shade_ranges:
        shade(ax, rng[0], rng[1])
    for a in annots:
        annotate(ax, a[0], a[1], a[2] if len(a) > 2 else None)
    if logy:
        ax.set_yscale("log")
    if ylim:
        ax.set_ylim(*ylim)
    clean_ax(ax)
    date_axis(ax)
    if ncol:
        legend(ax, ncol=ncol, loc=legend_loc)
    finish(fig, title, subtitle, source, note=note, ylab=ylab, ax=ax)
    return save(fig, path)


def chart_panel(df, title, subtitle, source, path, panels, labels=None,
                colors=None, h=None, note=""):
    """多面板：panels = [(column, ylab, zero)]，共用 x 轴。"""
    setup()
    n = len(panels)
    fig, axes = new(h=h or (1.9 * n + 0.9), nrows=n, sharex=True,
                    heights=[1] * n)
    axes = np.atleast_1d(axes)
    for ax, (col, ylab, zero) in zip(axes, panels):
        dd = df[[col]] if isinstance(col, str) else df[col]
        plot_lines(ax, dd, labels=labels, colors=colors, lw=1.3)
        if zero:
            zero_line(ax)
        clean_ax(ax)
        ax.set_ylabel(ylab, color=config.MUTED_COLOR, fontsize=8)
    date_axis(axes[-1])
    finish(fig, title, subtitle, source, note=note)
    return save(fig, path)


def chart_bars(series, title, subtitle, source, path, ylab="", h=3.8,
               colors=None, fmt="{:.0f}", horizontal=False, note="",
               value_labels=True, sort=True):
    setup()
    fig, ax = new(h=h)
    s = pd.Series(series).dropna()
    if sort:
        s = s.sort_values()
    cols = colors or [config.UP_COLOR if v >= 0 else config.DOWN_COLOR for v in s.values]
    if horizontal:
        bars = ax.barh(s.index.astype(str), s.values, color=cols, height=0.62, zorder=3)
        ax.axvline(0, color="#9aa5b1", lw=0.8)
        if value_labels:
            for b, v in zip(bars, s.values):
                ax.annotate(fmt.format(v), (v, b.get_y() + b.get_height() / 2),
                            xytext=(3 if v >= 0 else -3, 0),
                            textcoords="offset points", va="center",
                            ha="left" if v >= 0 else "right", fontsize=7.5,
                            color=config.TEXT_COLOR)
        clean_ax(ax, grid_axis="x")
        ax.xaxis.grid(True, color=config.GRID_COLOR, lw=0.8)
    else:
        bars = ax.bar(s.index.astype(str), s.values, color=cols, width=0.62, zorder=3)
        ax.axhline(0, color="#9aa5b1", lw=0.8)
        if value_labels:
            for b, v in zip(bars, s.values):
                ax.annotate(fmt.format(v), (b.get_x() + b.get_width() / 2, v),
                            xytext=(0, 3 if v >= 0 else -3),
                            textcoords="offset points", ha="center",
                            va="bottom" if v >= 0 else "top", fontsize=7.5,
                            color=config.TEXT_COLOR)
        clean_ax(ax)
        ax.tick_params(axis="x", labelrotation=30)
    if ylab:
        ax.set_ylabel(ylab, color=config.MUTED_COLOR, fontsize=8.5)
    finish(fig, title, subtitle, source, note=note)
    return save(fig, path)


def chart_heatmap(matrix, title, subtitle, source, path, cmap=None, fmt="{:.2f}",
                  h=4.4, note="", center=None, cbar_label="", annot_size=7,
                  xlab="", ylab="", cbar=True):
    setup()
    fig, ax = new(h=h, w=7.2)
    m = matrix.copy()
    if annot_size and len(m.columns) > 14:
        annot_size = 0
    if cmap is None:
        cmap = LinearSegmentedColormap.from_list(
            "inv", ["#2b6cb0", "#ffffff", "#c53030"])
    norm = None
    if center is not None:
        vmax = max(abs(np.nanmin(m.values) - center), abs(np.nanmax(m.values) - center))
        norm = TwoSlopeNorm(vmin=center - vmax, vcenter=center, vmax=center + vmax)
    im = ax.imshow(m.values, cmap=cmap, aspect="auto", norm=norm)
    ax.set_xticks(range(len(m.columns)))
    ax.set_xticklabels(m.columns, rotation=35, ha="right", fontsize=7.5)
    ax.set_yticks(range(len(m.index)))
    ax.set_yticklabels(m.index, fontsize=7.5)
    if annot_size:
        for i in range(m.shape[0]):
            for j in range(m.shape[1]):
                v = m.values[i, j]
                if pd.notna(v):
                    ax.text(j, i, fmt.format(v), ha="center", va="center",
                            fontsize=annot_size,
                            color="white" if abs(v) > (np.nanmax(np.abs(m.values)) * 0.6) else config.TEXT_COLOR)
    ax.set_xticks(np.arange(-0.5, len(m.columns), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(m.index), 1), minor=True)
    ax.grid(which="minor", color="white", lw=1.2)
    ax.tick_params(which="minor", length=0)
    for side in ax.spines.values():
        side.set_visible(False)
    if cbar:
        cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
        cb.ax.tick_params(labelsize=7, colors=config.MUTED_COLOR)
        cb.outline.set_visible(False)
        if cbar_label:
            cb.set_label(cbar_label, fontsize=7.5, color=config.MUTED_COLOR)
    if xlab:
        ax.set_xlabel(xlab, fontsize=8, color=config.MUTED_COLOR)
    if ylab:
        ax.set_ylabel(ylab, fontsize=8, color=config.MUTED_COLOR)
    finish(fig, title, subtitle, source, note=note)
    return save(fig, path)


def chart_scatter(x, y, title, subtitle, source, path, labels=None, h=3.9,
                  note="", xlab="", ylab="", fit=True, colors=None,
                  annotate_points=None, size=26):
    setup()
    fig, ax = new(h=h)
    xv = pd.Series(x).astype(float)
    yv = pd.Series(y).astype(float)
    idx = xv.index
    cols = colors or [config.PALETTE[i % len(config.PALETTE)] for i in range(len(idx))]
    ax.scatter(xv.values, yv.values, s=size, c=cols, alpha=0.85, zorder=3,
               edgecolors="white", linewidths=0.6)
    if labels:
        for i, lab in enumerate(idx):
            if annotate_points is None or lab in annotate_points:
                ax.annotate(str(lab), (xv.iloc[i], yv.iloc[i]), fontsize=7,
                            color=config.MUTED_COLOR, xytext=(3, 3),
                            textcoords="offset points")
    if fit:
        m = xv.notna() & yv.notna()
        if m.sum() > 2:
            k, b = np.polyfit(xv[m], yv[m], 1)
            xs = np.linspace(xv[m].min(), xv[m].max(), 20)
            ax.plot(xs, k * xs + b, color="#9aa5b1", lw=1, ls="--", zorder=2)
    ax.axhline(0, color="#dfe3e8", lw=0.8)
    ax.axvline(0, color="#dfe3e8", lw=0.8)
    clean_ax(ax)
    if xlab:
        ax.set_xlabel(xlab, fontsize=8.5, color=config.MUTED_COLOR)
    if ylab:
        ax.set_ylabel(ylab, fontsize=8.5, color=config.MUTED_COLOR)
    finish(fig, title, subtitle, source, note=note)
    return save(fig, path)


def chart_hist(series, title, subtitle, source, path, bins=40, h=3.6,
               note="", xlab="", vlines=(), color=None, show_mean=True):
    setup()
    fig, ax = new(h=h)
    s = clean(series)
    ax.hist(s.values, bins=bins, color=color or config.PALETTE[0], alpha=0.85,
            edgecolor="white", linewidth=0.5, zorder=3)
    med = float(s.median())
    ax.axvline(med, color=config.UP_COLOR, lw=1.2, ls="-", zorder=4)
    ax.text(med, ax.get_ylim()[1] * 0.92, f" 中位数 {med:.2f}", fontsize=7.5,
            color=config.UP_COLOR)
    for v, lab in vlines:
        ax.axvline(v, color=config.TEXT_COLOR, lw=0.9, ls="--", zorder=4)
        ax.text(v, ax.get_ylim()[1] * 0.72, f" {lab}", fontsize=7.5,
                color=config.TEXT_COLOR)
    if show_mean:
        mu = float(s.mean())
        ax.axvline(mu, color=config.PALETTE[2], lw=1.0, ls=":", zorder=4)
    clean_ax(ax)
    if xlab:
        ax.set_xlabel(xlab, fontsize=8.5, color=config.MUTED_COLOR)
    ax.set_ylabel("频数", fontsize=8.5, color=config.MUTED_COLOR)
    finish(fig, title, subtitle, source, note=note)
    return save(fig, path)


def chart_area(df, title, subtitle, source, path, labels=None, colors=None,
               h=3.8, note="", ylab="", stacked=False, ncol=4, pct=False):
    setup()
    fig, ax = new(h=h)
    d = df.copy()
    if pct:
        d = d.div(d.sum(axis=1), axis=0) * 100
    cols = list(d.columns)
    labels = labels or {c: str(c) for c in cols}
    colors = colors or {}
    xs = d.index
    ax.stackplot(xs, [d[c].fillna(0).values for c in cols],
                 labels=[labels.get(c, c) for c in cols],
                 colors=[colors.get(c, config.PALETTE[i % len(config.PALETTE)])
                         for i, c in enumerate(cols)],
                 alpha=0.9, edgecolor="white", linewidth=0.4)
    clean_ax(ax)
    date_axis(ax)
    legend(ax, ncol=ncol)
    if ylab:
        ax.set_ylabel(ylab, fontsize=8.5, color=config.MUTED_COLOR)
    if pct:
        pct_fmt(ax)
    finish(fig, title, subtitle, source, note=note)
    return save(fig, path)


def chart_candles(ohlc, title, subtitle, source, path, ma=(20, 60), h=4.6,
                  note="", volume=True):
    setup()
    if volume:
        fig, axes = new(h=h, nrows=2, sharex=True, heights=[3.4, 1.0], hspace=0.08)
        ax, axv = np.atleast_1d(axes)
    else:
        fig, ax = new(h=h)
        axv = None
    d = ohlc.dropna(subset=["open", "close"]).copy()
    up = d["close"] >= d["open"]
    for i, (dt, row) in enumerate(d.iterrows()):
        color = config.UP_COLOR if row["close"] >= row["open"] else config.DOWN_COLOR
        ax.vlines(dt, row["low"], row["high"], color=color, lw=0.7, zorder=3)
        lo = min(row["open"], row["close"])
        hi = max(row["open"], row["close"])
        ax.add_patch(plt.Rectangle((mdates.date2num(dt) - 0.45, lo), 0.9,
                                   max(hi - lo, 1e-9), color=color, zorder=4))
    for p in ma:
        ax.plot(d.index, d["close"].rolling(p).mean(), lw=1.1,
                label=f"MA{p}", color=config.PALETTE[(ma.index(p) + 1) % 8])
    clean_ax(ax)
    ax.legend(ncol=3, loc="upper left", frameon=False, fontsize=8)
    if axv is not None:
        axv.bar(d.index, d["volume"].fillna(0), color=np.where(up, config.UP_COLOR, config.DOWN_COLOR),
                width=0.9, alpha=0.55)
        clean_ax(axv)
        axv.yaxis.set_major_formatter(FuncFormatter(lambda v, _: f"{v/1e8:.0f}"))
        axv.set_ylabel("成交量（亿）", fontsize=7.5, color=config.MUTED_COLOR)
        date_axis(axv)
    else:
        date_axis(ax)
    finish(fig, title, subtitle, source, note=note)
    return save(fig, path)


def chart_waterfall(labels, values, title, subtitle, source, path, h=3.9,
                    note="", ylab="", fmt="{:.1f}"):
    setup()
    fig, ax = new(h=h)
    cum = np.cumsum([0] + list(values))
    for i, (lab, v) in enumerate(zip(labels, values)):
        base = cum[i]
        color = config.UP_COLOR if v >= 0 else config.DOWN_COLOR
        if lab.startswith("=") or lab.startswith("合计") or lab.startswith("总计"):
            color = config.PALETTE[0]
            base = 0
        ax.bar(i, v, bottom=base if not lab.startswith("合计") else 0, color=color,
               width=0.62, zorder=3)
        ax.text(i, base + v + (abs(max(cum)) * 0.015),
                fmt.format(v), ha="center", va="bottom", fontsize=7.5,
                color=config.TEXT_COLOR)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, rotation=25, ha="right", fontsize=7.5)
    ax.axhline(0, color="#9aa5b1", lw=0.8)
    clean_ax(ax)
    if ylab:
        ax.set_ylabel(ylab, fontsize=8.5, color=config.MUTED_COLOR)
    finish(fig, title, subtitle, source, note=note)
    return save(fig, path)


# ---------------------------------------------------------------- 组合辅助

def drawdown_df(df: pd.DataFrame) -> pd.DataFrame:
    return df.apply(lambda s: underwater(clean(s)))


def summary_table(df: pd.DataFrame, rf: float = 0.0) -> pd.DataFrame:
    """多资产绩效汇总：年化收益、波动、夏普、最大回撤。"""
    from .stats import cagr, sharpe

    rows = []
    for c in df.columns:
        s = clean(df[c])
        if len(s) < 30:
            continue
        rows.append({
            "资产": c,
            "年化收益(%)": cagr(s),
            "年化波动(%)": ann_vol(s),
            "夏普": sharpe(s),
            "最大回撤(%)": max_dd(s),
            "区间收益(%)": (s.iloc[-1] / s.iloc[0] - 1) * 100,
        })
    return pd.DataFrame(rows)
