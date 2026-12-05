"""图表分册：25 月频投资仪表盘。

数据主要来自本项目自有的 data/ycz_invest.db（月频表 + 维度表），
宏观与 A 股面板复用既有数据集。
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .. import chartlib as cl
from .. import config
from ..datasets import ds
from ..datasource import sql
from ..stats import clean
from . import S, chart, sub

P = np.array(config.PALETTE)


@chart("dash_cross_asset", "25_monthly_dashboard",
       "月频大类资产：美股与黄金领先，长债与商品落后",
       note="月末收盘指数化，2019-01=100；本币计价，未做汇率调整。",
       unit="2019-01=100")
def _(p):
    t = "月频大类资产：美股与黄金领先，长债与商品落后"
    d = ds("asset_mix")[["equity_us", "bond_long", "gold", "commodity",
                         "reits", "cash"]]
    d = cl.resample_month_end(d).dropna(how="all")
    d = d[d.index >= "2019-01-01"]
    cl.chart_line(d, t, sub("2019-01=100", "月频"), S("asset_mix"), p,
                  labels={"equity_us": "美股", "bond_long": "长债", "gold": "黄金",
                          "commodity": "商品", "reits": "REITs", "cash": "现金"},
                  indexed_=True, ncol=3, h=4.1, legend_loc="upper left")


@chart("dash_cn_growth_liquidity", "25_monthly_dashboard",
       "中国增长与流动性：PMI 在荣枯线附近，M2 增速下台阶",
       note="PMI 为制造业，50 为荣枯线；M2 为同比。",
       unit="指数 / %")
def _(p):
    t = "中国增长与流动性：PMI 在荣枯线附近，M2 增速下台阶"
    pmi = clean(ds("cn_pmi")["mfg"]).resample("ME").last()
    m2 = clean(ds("cn_money")["m2_yoy"]).resample("ME").last()
    d = pd.concat([pmi.rename("pmi"), m2.rename("m2")], axis=1).dropna(how="all")
    d = d[d.index >= "2019-01-01"]
    fig, ax = cl.new(h=3.9)
    ax.plot(d.index, d["pmi"], color=P[0], lw=1.7, label="制造业 PMI（左）")
    ax.axhline(50, color="#9aa5b1", lw=0.8, ls="--")
    if d["pmi"].notna().any():
        lo = min(46.0, float(d["pmi"].min()) - 1)
        hi = max(53.0, float(d["pmi"].max()) + 1)
        ax.set_ylim(lo, hi)
    ax2 = ax.twinx()
    ax2.plot(d.index, d["m2"], color=P[3], lw=1.4, label="M2 同比（右）")
    ax2.set_ylabel("M2 同比（%）", fontsize=8, color=config.MUTED_COLOR)
    ax2.spines["top"].set_visible(False)
    ax2.tick_params(colors=config.MUTED_COLOR, labelsize=7.5)
    cl.clean_ax(ax)
    cl.date_axis(ax)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, ncol=2, loc="upper left", frameon=False, fontsize=8)
    cl.finish(fig, t, sub("左：指数／右：%", "月频"),
              S("nbs:china_pmi + akshare:cn_money_supply"))
    cl.save(fig, p)


@chart("dash_cn_valuation_score", "25_monthly_dashboard",
       "A 股估值与评分：PE 中位数回落，六维总分保持中性",
       note="PE 为全 A 月末截面中位数；六维总分为全市场均值（50 为中性）。",
       unit="倍 / 分")
def _(p):
    t = "A 股估值与评分：PE 中位数回落，六维总分保持中性"
    d = pd.concat([ds("cn_valuation")["pe_median"],
                   ds("cn_scores")["total_score"]], axis=1).dropna(how="all")
    cl.chart_panel(d, t, sub("倍 / 分", "月频"),
                   S("cn_valuation + cn_scores"), p,
                   panels=[("pe_median", "PE 中位数（倍）", False),
                           ("total_score", "六维总分（分）", False)], h=4.4)


@chart("dash_company_score", "25_monthly_dashboard",
       "公司评分（A 股为主）：中位数稳定在 50 分附近，分布随周期扩张收缩",
       note="每月全样本评分的 P25–P75 区间；评分是横截面相对分。",
       unit="分")
def _(p):
    t = "公司评分（A 股为主）：中位数稳定在 50 分附近，分布随周期扩张收缩"
    d = ds("company_score_panel")
    fig, ax = cl.new(h=3.8)
    ax.fill_between(d.index, d["p25"], d["p75"], color=P[0], alpha=0.15,
                    label="P25–P75")
    ax.plot(d.index, d["median"], color=P[0], lw=1.8, label="中位数")
    ax.plot(d.index, d["mean"], color=P[1], lw=1.0, ls="--", label="均值")
    cl.clean_ax(ax)
    cl.date_axis(ax)
    cl.legend(ax, ncol=3)
    cl.finish(fig, t, sub("分", "月频"), S("company_score_panel"))
    cl.save(fig, p)


@chart("dash_company_fundamental", "25_monthly_dashboard",
       "公司基本面（A 股为主）：营收与利润增速转弱，ROE 与净利率承压",
       note="逐月全样本中位数；利润增速的极端值会放大波动。",
       unit="%")
def _(p):
    t = "公司基本面（A 股为主）：营收与利润增速转弱，ROE 与净利率承压"
    d = ds("company_fundamental_panel")[
        ["revenue_yoy", "net_income_yoy", "roe", "net_margin"]]
    d = d[d.index >= "2019-01-01"].dropna(how="all")
    cl.chart_line(d, t, sub("截面中位数，%", "月频"),
                  S("company_fundamental_panel"), p,
                  labels={"revenue_yoy": "营收同比", "net_income_yoy": "净利同比",
                          "roe": "ROE", "net_margin": "净利率"},
                  zero=True, ncol=2, h=4.1)


@chart("dash_company_valuation", "25_monthly_dashboard",
       "公司估值（A 股为主）：PE 中枢 20–25 倍，PB 波动更大",
       note="逐月全样本中位数；PE 仅取正盈利样本。",
       unit="倍")
def _(p):
    t = "公司估值（A 股为主）：PE 中枢 20–25 倍，PB 波动更大"
    d = ds("company_valuation_panel")[["pe_median", "pb_median"]]
    d = d[d.index >= "2019-01-01"].dropna(how="all")
    cl.chart_panel(d, t, sub("倍", "月频"), S("company_valuation_panel"), p,
                   panels=[("pe_median", "PE 中位数（倍）", False),
                           ("pb_median", "PB 中位数（倍）", False)], h=4.4)


@chart("dash_tender_activity", "25_monthly_dashboard",
       "招投标活动：中标金额与公告数呈现明显的月度脉冲",
       note="金额为公告口径汇总；月末月可能不完整。",
       unit="亿元 / 条")
def _(p):
    t = "招投标活动：中标金额与公告数呈现明显的月度脉冲"
    d = ds("tender_monthly_panel")[["win_yi", "n"]]
    d = d[d.index >= "2019-01-01"].dropna(how="all")
    cl.chart_panel(d, t, sub("亿元 / 条", "月频"), S("tender_monthly_panel"), p,
                   panels=[("win_yi", "中标金额（亿元）", False),
                           ("n", "公告数（条）", False)], h=4.4)


@chart("dash_neg_density", "25_monthly_dashboard",
       "负面事件密度：2025 年以来高位回落，但仍在 30% 以上",
       note="密度 = 有负面事件的公司数 / 样本公司数，按月对行业取均值。",
       unit="%")
def _(p):
    t = "负面事件密度：2025 年以来高位回落，但仍在 30% 以上"
    d = ds("neg_monthly_panel")
    fig, ax = cl.new(h=3.6)
    ax.plot(d.index, d["density"], color=P[1], lw=1.8, marker="o", ms=3)
    ax.set_ylim(0, max(60, float(d["density"].max()) + 5))
    cl.clean_ax(ax)
    cl.date_axis(ax)
    cl.finish(fig, t, sub("%", "月频"), S("neg_monthly_panel"))
    cl.save(fig, p)


@chart("dash_db_coverage", "25_monthly_dashboard",
       "月频数据底座：OECD、Ember 与 NBS 序列最多",
       note="仅统计 freq='M' 的序列；按来源取前 15。",
       unit="条")
def _(p):
    t = "月频数据底座：OECD、Ember 与 NBS 序列最多"
    df = sql("local", """
        SELECT source, COUNT(*) AS n FROM catalog_eco_series
        GROUP BY source ORDER BY n DESC LIMIT 15
    """)
    s = df.set_index("source")["n"]
    cl.chart_bars(s, t, sub("条", "月频序列"), S("data/ycz_invest.db · catalog_eco_series"),
                  p, horizontal=True, fmt="{:,.0f}", h=4.2,
                  colors=[P[0]] * len(s), sort=True)


@chart("dash_us_macro", "25_monthly_dashboard",
       "美国宏观：CPI 同比回落，失业率仍处低位",
       note="CPI 同比由指数计算；失业率为 U3。",
       unit="%")
def _(p):
    t = "美国宏观：CPI 同比回落，失业率仍处低位"
    cpi = clean(ds("us_cpi")["cpi"])
    yoy = (cpi / cpi.shift(12) - 1) * 100
    un = clean(ds("us_labor")["unrate"])
    d = pd.concat([yoy.rename("cpi_yoy"), un.rename("unrate")], axis=1).dropna(how="all")
    d = d[d.index >= "2019-01-01"]
    cl.chart_panel(d, t, sub("CPI 同比 / 失业率，%", "月频"),
                   S("us_cpi + us_labor"), p,
                   panels=[("cpi_yoy", "CPI 同比（%）", True),
                           ("unrate", "失业率（%）", False)], h=4.4)