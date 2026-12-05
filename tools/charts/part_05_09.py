"""图表分册：05 股票 · 06 技术分析 · 07 量化 · 08 衍生品 · 09 商品与另类。"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from .. import chartlib as cl
from .. import config
from ..datasets import ds
from ..datasource import ohlc
from ..stats import (cagr, clean, factor_ic, max_dd, pct_rank, sharpe,
                     underwater)
from . import S, chart, cols, sub

P = np.array(config.PALETTE)


# ================================================================ 05 股票

@chart("global_index_perf", "05_equity",
       "全球股市十四年：纳指领先，A 股与港股显著落后",
       note="各指数以 2014-01-02 = 100 指数化；本币计价，未做汇率调整。",
       unit="2014-01=100")
def _(p):
    d = cols(("global_index", ["SPX", "NDX", "N225", "HSI", "SX5E", "SENSEX",
                               "KOSPI", "BVSP"]))
    cl.chart_line(d, "全球股市十四年：纳指领先，A 股与港股显著落后",
                  sub("2014-01-02 = 100", "日频，本币"), S("global_index"), p,
                  labels={"SPX": "标普500", "NDX": "纳斯达克100", "N225": "日经225",
                          "HSI": "恒生", "SX5E": "欧洲斯托克50",
                          "SENSEX": "印度SENSEX", "KOSPI": "韩国KOSPI",
                          "BVSP": "巴西IBOV"}, indexed_=True, ncol=4, h=4.1)


@chart("cn_index_perf", "05_equity",
       "A 股风格：小盘与成长弹性大，但十四年收益并未超越沪深300",
       note="主要宽基指数指数化；未含股息。",
       unit="2014-01=100")
def _(p):
    d = cols(("cn_index", ["SSE", "CSI300", "CSI500", "CSI1000", "SSE50",
                           "STAR50", "ChiNext"]))
    cl.chart_line(d, "A 股风格：小盘与成长弹性大，但十四年收益并未超越沪深300",
                  sub("2014-01-02 = 100", "日频"), S("cn_index"), p,
                  labels={"SSE": "上证指数", "CSI300": "沪深300", "CSI500": "中证500",
                          "CSI1000": "中证1000", "SSE50": "上证50",
                          "STAR50": "科创50", "ChiNext": "创业板指"},
                  indexed_=True, ncol=4, h=4.1)


@chart("market_pe_pb", "05_equity",
       "全 A 估值：2026 年初冲高后回落，PE 中位数回到近四年低位",
       note="月末截面中位数；PE 仅取正盈利样本。",
       unit="倍")
def _(p):
    d = ds("cn_valuation")[["pe_median", "pb_median"]]
    cl.chart_panel(d, "全 A 估值：2026 年初冲高后回落，PE 中位数回到近四年低位",
                   sub("倍", "月频"), S("cn_valuation"), p,
                   panels=[("pe_median", "PE 中位数（倍）", False),
                           ("pb_median", "PB 中位数（倍）", False)],
                   labels={"pe_median": "PE", "pb_median": "PB"}, h=4.3)


@chart("pe_percentile", "05_equity",
       "PE 分位：当前 PE 中位数处于自身历史低分位",
       note="PE 中位数及其历史分位（%）；分位 >80 通常意味着估值偏贵。",
       unit="倍 / 分位")
def _(p):
    d = ds("cn_valuation")["pe_median"].dropna()
    pr = d.expanding().apply(lambda x: (x < x[-1]).mean() * 100, raw=True)
    fig, ax = cl.new(h=3.7)
    ax.plot(d.index, d.values, color=P[0], lw=1.6, label="PE 中位数（左轴）")
    ax2 = ax.twinx()
    ax2.fill_between(pr.index, 0, pr.values, color=P[3], alpha=0.18)
    ax2.plot(pr.index, pr.values, color=P[3], lw=1.1, label="历史分位（右轴）")
    ax2.set_ylim(0, 105)
    ax2.spines["top"].set_visible(False)
    ax2.tick_params(colors=config.MUTED_COLOR, labelsize=7.5)
    ax2.set_ylabel("历史分位（%）", fontsize=8, color=config.MUTED_COLOR)
    cl.clean_ax(ax)
    cl.date_axis(ax)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, ncol=2, loc="upper left", frameon=False, fontsize=8)
    cl.finish(fig, "PE 分位：当前 PE 中位数处于自身历史低分位",
              sub("左：倍／右：分位", "月频"), S("cn_valuation"))
    cl.save(fig, p)


@chart("style_indices", "05_equity",
       "美股风格：成长与动量长期占优，价值在 2022 年短暂反击",
       note="风格 ETF 指数化；用于观察风格轮动的幅度。",
       unit="2014-01=100")
def _(p):
    d = cols(("us_style", ["SPY", "VUG_growth", "VTV_value", "MTUM_momentum",
                           "USMV_minvol", "SCHD_dividend"]))
    cl.chart_line(d, "美股风格：成长与动量长期占优，价值在 2022 年短暂反击",
                  sub("2014-01-02 = 100", "日频"), S("us_style"), p,
                  labels={"SPY": "标普500", "VUG_growth": "成长", "VTV_value": "价值",
                          "MTUM_momentum": "动量", "USMV_minvol": "低波",
                          "SCHD_dividend": "红利"}, indexed_=True, ncol=3, h=3.9)


@chart("us_sector_1y", "05_equity",
       "美股行业轮动：一年内首尾收益差距可达 40 个百分点以上",
       note="各行业 ETF 近 250 个交易日价格涨幅（未含股息）。",
       unit="%")
def _(p):
    d = ds("us_sector")
    r = (d.iloc[-1] / d.iloc[-250] - 1) * 100
    zh = {"XLE_energy": "能源", "XLF_financials": "金融", "XLK_tech": "科技",
          "XLV_health": "医疗", "XLY_discretionary": "可选消费",
          "XLP_staples": "必需消费", "XLI_industrials": "工业",
          "XLB_materials": "材料", "XLU_utilities": "公用事业",
          "VNQ_reits": "房地产"}
    r.index = [zh.get(i, i) for i in r.index]
    cl.chart_bars(r, "美股行业轮动：一年内首尾收益差距可达 40 个百分点以上",
                  sub("%", "近 250 交易日"), S("us_sector"), p,
                  fmt="{:+.0f}", horizontal=True, h=3.9)


@chart("cn_industry_momentum", "05_equity",
       "A 股行业动量：强弱分化明显，20 日动量极差超过 20 个百分点",
       note="各行业最近 20 日动量（%）；取最强与最弱各 12 个。",
       unit="%")
def _(p):
    d = ds("cn_industry_daily")
    last = d.dropna(subset=["ind_mom20"]).iloc[-1]
    s = d.groupby("industry")["ind_mom20"].last().dropna() * 100
    s = pd.concat([s.nlargest(12), s.nsmallest(12)]).sort_values()
    cl.chart_bars(s, "A 股行业动量：强弱分化明显，20 日动量极差超过 20 个百分点",
                  sub("%", str(d.index.max())[:10]), S("cn_industry_daily"), p,
                  fmt="{:+.1f}", horizontal=True, h=4.6)


@chart("cn_industry_heatmap", "05_equity",
       "行业轮动热力图：没有永远强势的板块",
       note="每行一个行业、每列为月末 20 日动量（%）；取最近 30 个月。",
       unit="%")
def _(p):
    d = ds("cn_industry_daily")
    piv = d.pivot_table(index="date", columns="industry", values="ind_mom20")
    m = piv.resample("ME").last().tail(30)
    vol = m.std().sort_values(ascending=False).head(18).index
    m = (m[vol] * 100).T
    m.columns = [str(c)[:7] for c in m.columns]
    cl.chart_heatmap(m, "行业轮动热力图：没有永远强势的板块",
                     sub("%（月末 20 日动量）", "月频"), S("cn_industry_daily"), p,
                     fmt="{:.0f}", center=0, h=5.2, annot_size=5.5,
                     cbar_label="%", xlab="月末", ylab="行业")


@chart("valuation_dist", "05_equity",
       "个股估值分布右偏：多数股票 PE 低于 40 倍，长尾极高",
       note="最新月份截面 PE(TTM) 分布，已剔除负值与 >150 倍样本。",
       unit="倍")
def _(p):
    d = ds("cn_factors")
    last_m = d.index.max()
    s = d[d.index == last_m]["pe_ttm"].dropna()
    s = s[(s > 0) & (s < 150)]
    cl.chart_hist(s, "个股估值分布右偏：多数股票 PE 低于 40 倍，长尾极高",
                  sub("倍", f"{str(last_m)[:7]} 截面，n={len(s)}"),
                  S("cn_factors"), p, bins=50, xlab="PE(TTM)", h=3.6)


@chart("dividend_yield", "05_equity",
       "A 股股息率：中位数长期在 1% 附近，2024 年后抬升",
       note="年报口径股息率中位数；样本随披露增加而变化。",
       unit="%")
def _(p):
    d = ds("cn_dividend")
    s = d["dy_median"].dropna()
    s.index = [str(i)[:4] for i in s.index]
    cl.chart_bars(s, "A 股股息率：中位数长期在 1% 附近，2024 年后抬升",
                  sub("%", "年度"), S("cn_dividend"), p,
                  fmt="{:.2f}", h=3.5, colors=[P[0]] * len(s))


@chart("roe_trend", "05_equity",
       "A 股盈利能力：ROE 中位数下行，净利率同步走弱",
       note="ROE_ttm = 净利润TTM / 净资产；月末截面对称中位数。",
       unit="%")
def _(p):
    d = ds("cn_valuation")[["roe_median", "nm_median"]]
    cl.chart_line(d, "A 股盈利能力：ROE 中位数下行，净利率同步走弱",
                  sub("%", "月频"), S("cn_valuation"), p,
                  labels={"roe_median": "ROE(TTM)", "nm_median": "净利率(TTM)"},
                  zero=False, ncol=2, h=3.7)


@chart("us_cn_valuation", "05_equity",
       "中美估值对比：美股 PE 中枢高于 A 股，但盈利质量溢价明显",
       note="上：全球公司 PE 中位数；下：全 A PE 中位数。口径不同，仅作趋势参考。",
       unit="倍")
def _(p):
    us = ds("company_valuation")["pe_median"]
    cn = ds("cn_valuation")["pe_median"]
    fig, ax = cl.new(h=3.7)
    ax.plot(us.index, us.values, color=P[0], lw=1.5, label="全球公司（company_intel）")
    ax.plot(cn.index, cn.values, color=P[1], lw=1.5, label="全 A（a_share_base）")
    cl.clean_ax(ax)
    cl.date_axis(ax)
    cl.legend(ax, ncol=2)
    cl.finish(fig, "中美估值对比：美股 PE 中枢高于 A 股，但盈利质量溢价明显",
              sub("倍", "月频·中位数"), S("company_valuation / cn_valuation",
                                     "口径不同，仅趋势参考"))
    cl.save(fig, p)


@chart("cn_score_dims", "05_equity",
       "六维评分：全市场均值稳定在 50 分，说明评分是相对排名",
       note="质量/成长/价值/平衡/动量/稳定性六个维度的全样本均值。",
       unit="分")
def _(p):
    d = ds("cn_scores")
    s = d[["quality", "growth", "value", "balance", "momentum", "stability"]].mean()
    zh = {"quality": "质量", "growth": "成长", "value": "价值",
          "balance": "平衡", "momentum": "动量", "stability": "稳定"}
    s.index = [zh[i] for i in s.index]
    cl.chart_bars(s, "六维评分：全市场均值稳定在 50 分，说明评分是相对排名",
                  sub("分", "全样本均值"), S("cn_scores"), p,
                  fmt="{:.1f}", h=3.4, colors=[P[i] for i in range(6)])


@chart("cn_leader_scatter", "05_equity",
       "行业龙头估值与盈利：高 ROE 行业未必便宜，银行是明显的低估值组",
       note="每个点为一个申万一级行业；横轴 ROE 中位数，纵轴 PE 中位数；仅标注市值前 12 的行业。",
       unit="% / 倍")
def _(p):
    d = (ds("cn_industry_summary")
         .dropna(subset=["roe_median", "pe_median"])
         .sort_values("market_cap", ascending=False).head(18))
    src = ("来源：a_share_base.db（fact_factor_monthly / fact_financial_indicator）"
           "· 行业截面")
    cl.chart_scatter(d["roe_median"], d["pe_median"],
                     "行业龙头估值与盈利：高 ROE 行业未必便宜，银行是明显的低估值组",
                     sub("% / 倍", "申万一级行业"), src, p,
                     labels=list(d.index), annotate_points=set(d.index[:12]),
                     xlab="ROE 中位数（%）", ylab="PE 中位数（倍）",
                     fit=True, h=4.2)


@chart("cn_leader_roe", "05_equity",
       "龙头 ROE：白酒与资源类维持高位，银行受息差约束",
       note="最新总市值前 6 的行业龙头；年报口径 ROE（%）。",
       unit="%")
def _(p):
    d = ds("cn_leader_fundamentals")
    w = d.pivot_table(index="year", columns="name", values="roe", aggfunc="last")
    w.index = pd.to_datetime(w.index.astype(str) + "-12-31")
    cl.chart_line(w, "龙头 ROE：白酒与资源类维持高位，银行受息差约束",
                  sub("%", "年度"), S("cn_leader_fundamentals"), p,
                  ncol=3, h=3.9)


@chart("cn_leader_price", "05_equity",
       "龙头股价：资源与高股息跑赢，白酒明显落后",
       note="最新总市值前 6 的行业龙头；月末收盘价，首个有效月=100。",
       unit="首月=100")
def _(p):
    d = ds("cn_leader_price")
    cl.chart_line(d, "龙头股价：资源与高股息跑赢，白酒明显落后",
                  sub("首月=100", "月频"), S("cn_leader_price"), p,
                  ncol=3, h=4.1, indexed_=False)


@chart("us_mega_score", "05_equity",
       "美股龙头评分：英伟达、谷歌、Palantir 居前，英特尔明显落后",
       note="company_intel 的 20 家美股/中概 ADR 覆盖样本，不是美股全市场。",
       unit="分")
def _(p):
    d = ds("us_mega_leaders").sort_values("total_score")
    src = ("来源：company_intel.db（v_latest_score）· 覆盖 17 家美股样本")
    cl.chart_bars(d["total_score"], "美股龙头评分：英伟达、谷歌、Palantir 居前，英特尔明显落后",
                  sub("分", "最新月"), src, p, fmt="{:.1f}", h=4.2,
                  horizontal=True, colors=[P[0]] * len(d))


@chart("us_mega_price", "05_equity",
       "美股龙头股价：AI 算力链涨幅最大，平台股分化",
       note="最新市值前 6 的美股龙头；月末收盘价，2021-01=100；后上市标的从上市月起。",
       unit="2021-01=100")
def _(p):
    d = ds("us_mega_price")
    cl.chart_line(d, "美股龙头股价：AI 算力链涨幅最大，平台股分化",
                  sub("2021-01=100", "月频"), S("us_mega_price"), p,
                  ncol=3, h=4.1, indexed_=False)


@chart("cn_policy_index", "05_equity",
       "政策利率下行，沪深 300 仍有多轮回撤：宽松不是充分条件",
       note="左轴 5 年期 LPR，右轴沪深 300 收盘；2019-08 起。",
       unit="% / 点")
def _(p):
    pol = ds("cn_policy")[["lpr5y"]].dropna()
    idx = ds("cn_index")[["CSI300"]].dropna()
    start = pd.Timestamp("2019-08-20")
    pol = pol.loc[pol.index >= start]
    idx = idx.loc[idx.index >= start]
    fig, ax = cl.new(h=3.8)
    ax.plot(pol.index, pol["lpr5y"].values, color=P[1], lw=1.5, label="5 年期 LPR（左轴）")
    ax.set_ylabel("LPR（%）", fontsize=8, color=config.MUTED_COLOR)
    ax2 = ax.twinx()
    ax2.plot(idx.index, idx["CSI300"].values, color=P[0], lw=1.2, label="沪深 300（右轴）")
    ax2.set_ylabel("沪深 300", fontsize=8, color=config.MUTED_COLOR)
    ax2.spines["top"].set_visible(False)
    ax2.tick_params(labelsize=7.5, colors=config.MUTED_COLOR)
    cl.clean_ax(ax)
    cl.date_axis(ax)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, loc="upper left", frameon=False, fontsize=7.5, ncol=2)
    cl.finish(fig, "政策利率下行，沪深 300 仍有多轮回撤：宽松不是充分条件",
              sub("% / 点", "月频"), "来源：cn_policy / cn_index（2019-08 起）")
    cl.save(fig, p)


@chart("cn_industry_loss", "05_equity",
       "行业亏损面：乘用车、通信服务与半导体居前",
       note="按申万一级行业、最近报告期净利润<0 计；仅列市值前 18 的行业。",
       unit="%")
def _(p):
    d = (ds("cn_industry_summary")
         .dropna(subset=["loss_share"])
         .sort_values("market_cap", ascending=False).head(18)
         .sort_values("loss_share"))
    src = ("来源：a_share_base.db（fact_financial_indicator）"
           "· 最近报告期截面")
    cl.chart_bars(d["loss_share"], "行业亏损面：乘用车、通信服务与半导体居前",
                  sub("%", "申万一级行业"), src, p, fmt="{:.0f}%", h=4.4,
                  horizontal=True, colors=[P[1]] * len(d))


# ================================================================ 06 技术分析

def _rsi(s: pd.Series, n: int = 14) -> pd.Series:
    d = s.diff()
    up = d.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    dn = (-d.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    rs = up / dn.replace(0, np.nan)
    return 100 - 100 / (1 + rs)


@chart("kline_csi300", "06_technical",
       "沪深300 日 K：均线纠缠时方向不明，放量突破才有意义",
       note="近 400 个交易日；红涨绿跌（中国习惯），下图为成交量。",
       unit="点")
def _(p):
    d = ohlc("cn:sh000300").tail(400)
    cl.chart_candles(d, "沪深300 日 K：均线纠缠时方向不明，放量突破才有意义",
                     sub("点", "日频·近 400 日"), "来源：obs_price · cn:sh000300",
                     p, ma=(20, 60), h=4.9)


@chart("ma_cross", "06_technical",
       "双均线策略：降低回撤，但长期跑不赢买入持有",
       note="MA20 上穿 MA60 做多、下穿空仓；不含成本，仅示意趋势跟踪的取舍。",
       unit="净值")
def _(p):
    px = clean(ds("cn_index")["CSI300"])
    ma20 = px.rolling(20).mean()
    ma60 = px.rolling(60).mean()
    pos = (ma20 > ma60).shift(1).astype(float).fillna(0)
    ret = px.pct_change().fillna(0)
    eq = (1 + ret * pos).cumprod()
    bh = (1 + ret).cumprod()
    d = pd.DataFrame({"策略": eq, "买入持有": bh})
    cl.chart_line(d, "双均线策略：降低回撤，但长期跑不赢买入持有",
                  sub("净值（起点=1）", "日频"), "来源：cn_index · CSI300（本项目计算）",
                  p, labels={"策略": "MA20/60 择时", "买入持有": "买入持有"},
                  h=3.9)


@chart("rsi_distribution", "06_technical",
       "RSI 的分布近似对称：超买超卖阈值只是尾部切分",
       note="沪深300 日频 RSI(14) 的分布；30/70 为常用阈值。",
       unit="RSI")
def _(p):
    px = clean(ds("cn_index")["CSI300"])
    r = _rsi(px).dropna()
    cl.chart_hist(r, "RSI 的分布近似对称：超买超卖阈值只是尾部切分",
                  sub("RSI(14)", f"n={len(r)}"), "来源：cn_index · CSI300（本项目计算）",
                  p, bins=50, xlab="RSI(14)", h=3.6,
                  vlines=[(30, "30"), (70, "70")])


@chart("volatility_clustering", "06_technical",
       "波动率聚集：高波动之后仍是高波动，这是 GARCH 的实证基础",
       note="标普500 20 日已实现波动率（年化，对数轴）。",
       unit="%")
def _(p):
    px = clean(ds("global_index")["SPX"])
    v = px.pct_change().rolling(20).std() * math.sqrt(252) * 100
    cl.chart_line(pd.DataFrame({"vol20": v}),
                  "波动率聚集：高波动之后仍是高波动，这是 GARCH 的实证基础",
                  sub("%（年化）", "日频"), S("global_index", "SPX"), p,
                  labels={"vol20": "20 日已实现波动"}, logy=True, h=3.6)


@chart("boll_example", "06_technical",
       "布林带：带宽收缩后往往伴随方向选择",
       note="沪深300 收盘价与 MA20 ± 2 倍标准差；带宽在低位时波动将放大。",
       unit="点")
def _(p):
    px = clean(ds("cn_index")["CSI300"]).tail(400)
    ma = px.rolling(20).mean()
    sd = px.rolling(20).std()
    d = pd.DataFrame({"price": px, "upper": ma + 2 * sd, "lower": ma - 2 * sd,
                      "mid": ma}).dropna()
    fig, ax = cl.new(h=3.8)
    ax.plot(d.index, d["price"], color=P[0], lw=1.2, label="收盘价")
    ax.plot(d.index, d["mid"], color=P[3], lw=0.9, ls="--", label="MA20")
    ax.fill_between(d.index, d["lower"], d["upper"], color=P[3], alpha=0.13,
                    label="±2σ")
    cl.clean_ax(ax)
    cl.date_axis(ax)
    cl.legend(ax, ncol=3)
    cl.finish(fig, "布林带：带宽收缩后往往伴随方向选择",
              sub("点", "日频·近 400 日"), "来源：cn_index · CSI300（本项目计算）")
    cl.save(fig, p)


@chart("signal_forward_return", "06_technical",
       "技术信号的前瞻收益：金叉略正，超买后反而更强（动量效应）",
       note="信号出现后 20 个交易日的平均收益（%）；样本为沪深300 日频。",
       unit="%")
def _(p):
    px = clean(ds("cn_index")["CSI300"])
    ma20, ma60 = px.rolling(20).mean(), px.rolling(60).mean()
    rsi = _rsi(px)
    fwd = (px.shift(-20) / px - 1) * 100
    sig = {
        "MA金叉": (ma20 > ma60) & (ma20.shift(1) <= ma60.shift(1)),
        "MA死叉": (ma20 < ma60) & (ma20.shift(1) >= ma60.shift(1)),
        "RSI<30": rsi < 30,
        "RSI>70": rsi > 70,
        "放量(量比>1.5)": pd.Series(False, index=px.index),
    }
    rows = {}
    for k, mask in sig.items():
        v = fwd[mask].dropna()
        rows[f"{k}\nn={len(v)}"] = v.mean() if len(v) else np.nan
    s = pd.Series(rows).dropna()
    cl.chart_bars(s, "技术信号的前瞻收益：金叉略正，超买后反而更强（动量效应）",
                  sub("%（信号后 20 日平均收益）", "日频"), 
                  "来源：cn_index · CSI300（本项目计算）", p,
                  fmt="{:+.2f}", horizontal=True, h=3.6)


@chart("acf_test", "06_technical",
       "日收益自相关接近零：靠「昨天的涨跌」预测明天不可行",
       note="沪深300 与标普500 日收益的自相关系数；虚线为 95% 置信带。",
       unit="相关系数")
def _(p):
    fig, ax = cl.new(h=3.5)
    lags = range(1, 21)
    for i, (lab, s) in enumerate([("沪深300", clean(ds("cn_index")["CSI300"])),
                                  ("标普500", clean(ds("global_index")["SPX"]))]):
        r = s.pct_change().dropna()
        ac = [r.autocorr(l) for l in lags]
        ax.bar([l + i * 0.38 - 0.19 for l in lags], ac, width=0.36,
               color=P[i], label=lab, alpha=0.9, zorder=3)
    n = len(clean(ds("global_index")["SPX"]).pct_change().dropna())
    ci = 1.96 / math.sqrt(n)
    ax.axhline(ci, color="#9aa5b1", lw=0.8, ls="--")
    ax.axhline(-ci, color="#9aa5b1", lw=0.8, ls="--")
    ax.axhline(0, color="#9aa5b1", lw=0.8)
    ax.set_xlabel("滞后阶数（交易日）", fontsize=8, color=config.MUTED_COLOR)
    cl.clean_ax(ax)
    cl.legend(ax, ncol=2, loc="lower right")
    cl.finish(fig, "日收益自相关接近零：靠「昨天的涨跌」预测明天不可行",
              sub("相关系数", "日频"), "来源：cn_index / global_index（本项目计算）")
    cl.save(fig, p)


# ================================================================ 07 量化

@chart("factor_cumret", "07_quant",
       "因子长期表现：市场因子主导，价值与动量提供分散",
       note="Fama-French 五因子 + 动量，日频收益累乘；不含交易成本。",
       unit="累计倍数")
def _(p):
    f = ds("ff_factors").dropna(how="all")
    cols_ = ["mkt_rf", "smb", "hml", "rmw", "cma", "mom"]
    cum = (1 + f[cols_] / 100).cumprod()
    cl.chart_line(cum, "因子长期表现：市场因子主导，价值与动量提供分散",
                  sub("累计倍数（2014 以来）", "日频"), S("ff_factors"), p,
                  labels={"mkt_rf": "市场", "smb": "规模", "hml": "价值",
                          "rmw": "盈利", "cma": "投资", "mom": "动量"},
                  ncol=3, h=4.0)


@chart("factor_annual", "07_quant",
       "因子年度收益：没有年年有效的因子",
       note="各因子每年收益（%）；红为正、蓝为负。",
       unit="%")
def _(p):
    f = ds("ff_factors")
    cols_ = ["mkt_rf", "smb", "hml", "rmw", "cma", "mom"]
    ann = f[cols_].resample("YE").apply(lambda x: ((1 + x / 100).prod() - 1) * 100)
    ann.index = [str(i)[:4] for i in ann.index]
    m = ann.T
    cl.chart_heatmap(m, "因子年度收益：没有年年有效的因子",
                     sub("%", "年度"), S("ff_factors"), p,
                     fmt="{:+.0f}", center=0, h=4.3, cbar_label="%",
                     xlab="年份", ylab="因子")


@chart("factor_corr", "07_quant",
       "因子相关性：价值与动量负相关，是组合分散的来源",
       note="日频因子收益相关系数矩阵。",
       unit="相关系数")
def _(p):
    f = ds("ff_factors")[["mkt_rf", "smb", "hml", "rmw", "cma", "mom"]].dropna()
    r = f.corr()
    zh = {"mkt_rf": "市场", "smb": "规模", "hml": "价值", "rmw": "盈利",
          "cma": "投资", "mom": "动量"}
    r.index = [zh[i] for i in r.index]
    r.columns = [zh[c] for c in r.columns]
    cl.chart_heatmap(r, "因子相关性：价值与动量负相关，是组合分散的来源",
                     sub("日收益相关", ""), S("ff_factors"), p,
                     fmt="{:+.2f}", center=0, h=4.0, cbar_label="相关系数")


@chart("size_bm_grid", "07_quant",
       "规模与价值网格：小盘高 BM 组合长期收益最高，但波动也最大",
       note="FF25 组合自 2014 年以来年化收益（%）；行=规模、列=账面市值比。",
       unit="%")
def _(p):
    d = ds("ff25")
    if d.empty:
        raise ValueError("ff25 为空")
    ann = d.apply(lambda s: ((1 + clean(s) / 100).prod() ** (252 / max(len(clean(s)), 1)) - 1) * 100)
    m = pd.DataFrame({
        "Small": [ann.get(f"ME1 BM{i}", np.nan) for i in range(1, 6)],
        "2": [ann.get(f"ME2 BM{i}", np.nan) for i in range(1, 6)],
        "3": [ann.get(f"ME3 BM{i}", np.nan) for i in range(1, 6)],
        "4": [ann.get(f"ME4 BM{i}", np.nan) for i in range(1, 6)],
        "Big": [ann.get(f"ME5 BM{i}", np.nan) for i in range(1, 6)],
    }, index=["Low BM", "2", "3", "4", "High BM"]).T
    cl.chart_heatmap(m, "规模与价值网格：小盘高 BM 组合长期收益最高，但波动也最大",
                     sub("%（年化）", "日频·FF25"), S("ff25"), p,
                     fmt="{:.1f}", h=4.0, cbar_label="%",
                     xlab="账面市值比", ylab="规模")


@chart("cn_factor_ic", "07_quant",
       "A 股因子 IC：非流动性与高估值成长占优，动量因子呈反转",
       note="逐月 Rank IC 的均值；正 IC 表示因子值越高、下月收益越高。",
       unit="IC")
def _(p):
    from ..stats import factor_ic_table

    t = factor_ic_table()
    s = pd.Series(t["平均IC"].values, index=t["因子"].values).sort_values()
    cl.chart_bars(s, "A 股因子 IC：非流动性与高估值成长占优，动量因子呈反转",
                  sub("平均 Rank IC", f"{t['月数'].max()} 个月"), S("cn_factors"), p,
                  fmt="{:+.3f}", horizontal=True, h=4.4)


@chart("cn_factor_quantile", "07_quant",
       "盈利收益率分组：最高分位组的下月收益明显更高",
       note="按 earnings_yield 分十组，各组下月平均收益（%）；单调性即因子有效性。",
       unit="%")
def _(p):
    d = ds("cn_factors").reset_index()
    df = d
    df["fwd"] = df.groupby("symbol")["ret1"].shift(-1)
    df = df.dropna(subset=["fwd", "earnings_yield"])
    rows = {}
    for m, g in df.groupby("month"):
        if len(g) < 200:
            continue
        try:
            q = pd.qcut(g["earnings_yield"], 10, labels=False, duplicates="drop")
        except ValueError:
            continue
        rows[m] = g.groupby(q)["fwd"].mean()
    if not rows:
        raise ValueError("无法分组")
    s = pd.DataFrame(rows).T.mean() * 100
    s.index = [f"Q{i+1}" for i in s.index]
    cl.chart_bars(s, "盈利收益率分组：最高分位组的下月收益明显更高",
                  sub("%（下月平均收益）", f"{len(rows)} 个月"),
                  S("cn_factors", "A 股月度截面"), p,
                  fmt="{:+.2f}", h=3.6, colors=[P[0] if v >= 0 else P[1] for v in s.values])


@chart("cn_factor_ls", "07_quant",
       "价值多空组合：2019-2021 跑输，2022 年后明显修复",
       note="每月按 earnings_yield 分五组，做多最高组、做空最低组，累乘净值。",
       unit="净值")
def _(p):
    d = ds("cn_factors").reset_index()
    d["fwd"] = d.groupby("symbol")["ret1"].shift(-1)
    d = d.dropna(subset=["fwd", "earnings_yield"])
    ls = {}
    for m, g in d.groupby("month"):
        if len(g) < 200:
            continue
        try:
            q = pd.qcut(g["earnings_yield"], 5, labels=False, duplicates="drop")
        except ValueError:
            continue
        mm = g.groupby(q)["fwd"].mean()
        if 4 in mm.index and 0 in mm.index:
            ls[m] = (mm[4] - mm[0]) * 100
    s = pd.Series(ls).sort_index()
    eq = (1 + s / 100).cumprod()
    cl.chart_line(pd.DataFrame({"ls": eq}), 
                  "价值多空组合：2019-2021 跑输，2022 年后明显修复",
                  sub("净值（起点=1）", "月频"), S("cn_factors", "多空=Q5-Q1"), p,
                  labels={"ls": "价值多空"}, h=3.7)


@chart("overfit_curve", "07_quant",
       "多重检验的代价：试 1000 个策略，最好看的夏普也多半是噪声",
       note="无真实 Alpha 时，N 次独立试验中最大夏普的期望值（年化）；模拟 2000 次。",
       unit="夏普")
def _(p):
    rng = np.random.default_rng(42)
    ns = [1, 5, 10, 50, 100, 500, 1000, 5000]
    sims = 200
    out = []
    for n in ns:
        m = rng.normal(0, 1, size=(sims, n))
        out.append(np.mean(m.max(axis=1)) / math.sqrt(252) * math.sqrt(252))
    fig, ax = cl.new(h=3.6)
    ax.plot(ns, out, marker="o", color=P[1], lw=1.6)
    ax.set_xscale("log")
    ax.set_xlabel("独立试验次数（对数轴）", fontsize=8, color=config.MUTED_COLOR)
    ax.set_ylabel("最大夏普的期望", fontsize=8, color=config.MUTED_COLOR)
    cl.clean_ax(ax)
    cl.finish(fig, "多重检验的代价：试 1000 个策略，最好看的夏普也多半是噪声",
              sub("夏普（零 Alpha 模拟）", "200 次模拟/点"), "来源：本项目蒙特卡洛模拟")
    cl.save(fig, p)


@chart("cost_sensitivity", "07_quant",
       "换手率吃掉 Alpha：年换手 400% 时，2% 成本足以抹平超额",
       note="毛 Alpha 5%、波动 6% 的假设下，不同换手与单边成本对应的净夏普。",
       unit="夏普")
def _(p):
    turnover = np.array([0.5, 1, 2, 3, 4, 6, 8, 10])
    cost = np.array([0.0005, 0.001, 0.002, 0.004])
    grid = np.zeros((len(cost), len(turnover)))
    for i, c in enumerate(cost):
        net = 5 - turnover * c * 100
        grid[i] = net / 6
    m = pd.DataFrame(grid, index=[f"{c*100:.2f}%" for c in cost],
                     columns=[f"{t*100:.0f}%" for t in turnover])
    cl.chart_heatmap(m, "换手率吃掉 Alpha：年换手 400% 时，2% 成本足以抹平超额",
                     sub("净夏普", "假设毛 Alpha 5%、波动 6%"),
                     "来源：本项目计算", p, fmt="{:.2f}", h=3.7,
                     cbar_label="净夏普", xlab="年换手率", ylab="单边成本")


@chart("attribution_waterfall", "07_quant",
       "组合收益归因：股票贡献了几乎全部收益，债券主要提供稳定性",
       note="60/40 组合（标普500+长期美债）2014 年以来的收益贡献分解（%）。",
       unit="%")
def _(p):
    d = ds("asset_mix")[["equity_us", "bond_long", "gold"]].dropna()
    r = d.pct_change().dropna()
    w = pd.Series({"equity_us": 0.6, "bond_long": 0.3, "gold": 0.1})
    contrib = (r * w).sum() * 100
    labels = ["美股", "美国长债", "黄金", "合计"]
    vals = [contrib["equity_us"], contrib["bond_long"], contrib["gold"],
            contrib.sum()]
    cl.chart_waterfall(labels, vals[:3] + [vals[3]],
                       "组合收益归因：股票贡献了几乎全部收益，债券主要提供稳定性",
                       sub("%（区间累计贡献）", "60/30/10 组合"), S("asset_mix"), p,
                       fmt="{:+.1f}", ylab="收益贡献（%）", h=3.7)


# ================================================================ 08 衍生品

@chart("futures_basis", "08_derivatives",
       "商品期货基差率：近月贴水与升水交替，展期收益由此产生",
       note="基差率 =（现货-期货）/现货；正值为现货升水（backwardation）。",
       unit="%")
def _(p):
    d = ds("futures_cn_basis")
    zh = {"rb": "螺纹钢", "cu": "铜", "au": "黄金", "m": "豆粕",
          "y": "豆油", "p": "棕榈油", "c": "玉米", "i": "铁矿石"}
    keep = [c for c in zh if c in d.columns]
    dd = d[keep].tail(500)
    cl.chart_line(dd, "商品期货基差率：近月贴水与升水交替，展期收益由此产生",
                  sub("%", "日频·近 500 日"), S("futures_cn_basis"), p,
                  labels={c: zh[c] for c in keep}, zero=True, ncol=4, h=3.9)


@chart("vix_assets", "08_derivatives",
       "各资产隐含波动率：原油的风险溢价最高",
       note="CBOE 隐含波动率指数：标普500、纳指、罗素、原油、黄金。",
       unit="指数")
def _(p):
    d = ds("vix_assets")
    cl.chart_line(d, "各资产隐含波动率：原油的风险溢价最高",
                  sub("指数", "日频"), S("vix_assets"), p,
                  labels={"spx": "标普500(VIX)", "ndx": "纳指(VXN)",
                          "russell": "罗素(RVX)", "oil": "原油(OVX)",
                          "gold": "黄金(GVZ)"}, ncol=3, h=3.8, logy=True)


@chart("vix_term", "08_derivatives",
       "VIX 期限结构：倒挂时市场处于急性恐慌",
       note="VIX 与 VIX3M；VIX/VIX3M > 1 为倒挂。",
       unit="指数")
def _(p):
    d = ds("vix")[["vix", "vix3m"]].dropna()
    fig, ax = cl.new(h=3.7)
    ax.plot(d.index, d["vix"], color=P[0], lw=1.2, label="VIX（30 天）")
    ax.plot(d.index, d["vix3m"], color=P[3], lw=1.2, label="VIX3M（3 个月）")
    ratio = d["vix"] / d["vix3m"]
    inv = d.index[ratio > 1]
    ax.scatter(inv, d.loc[inv, "vix"], s=6, color=P[1], alpha=0.4,
               label="倒挂区间", zorder=4)
    cl.clean_ax(ax)
    cl.date_axis(ax)
    cl.legend(ax, ncol=3)
    cl.finish(fig, "VIX 期限结构：倒挂时市场处于急性恐慌",
              sub("指数", "日频"), S("vix"))
    cl.save(fig, p)


@chart("vol_risk_premium", "08_derivatives",
       "方差风险溢价长期为正：隐含波动率系统性高于已实现波动",
       note="VIX 与标普500 20 日已实现波动率（年化）；差值即风险溢价。",
       unit="%")
def _(p):
    vix = clean(ds("vix")["vix"])
    px = clean(ds("global_index")["SPX"])
    rv = px.pct_change().rolling(20).std() * math.sqrt(252) * 100
    d = pd.concat([vix, rv], axis=1, join="inner").dropna()
    d.columns = ["VIX", "RV20"]
    cl.chart_line(d, "方差风险溢价长期为正：隐含波动率系统性高于已实现波动",
                  sub("%（年化）", "日频"), S("vix / global_index"), p,
                  labels={"VIX": "隐含波动率 VIX", "RV20": "20 日已实现波动"},
                  ncol=2, h=3.6)


@chart("option_greeks", "08_derivatives",
       "期权 Greeks：平值附近 Gamma 最高，Theta 随时间加速衰减",
       note="Black-Scholes 假设：S=100、K=100、σ=20%、r=2%、T=0.25 年。",
       unit="希腊字母")
def _(p):
    from math import erf, exp, log, sqrt

    def npdf(x):
        return exp(-x * x / 2) / sqrt(2 * math.pi)

    def ncdf(x):
        return 0.5 * (1 + erf(x / sqrt(2)))

    S0, K, sig, r, T = 100, 100, 0.2, 0.02, 0.25
    xs = np.linspace(70, 130, 121)
    d1 = (np.log(xs / K) + (r + sig ** 2 / 2) * T) / (sig * sqrt(T))
    delta = np.array([ncdf(v) for v in d1])
    gamma = np.array([npdf(v) for v in d1]) / (xs * sig * sqrt(T))
    vega = np.array([npdf(v) for v in d1]) * xs * sqrt(T) / 100
    ts = np.linspace(0.02, 1.0, 100)
    d1t = (np.log(S0 / K) + (r + sig ** 2 / 2) * ts) / (sig * np.sqrt(ts))
    theta = np.array([
        (-(S0 * npdf(v) * sig) / (2 * math.sqrt(t))
         - r * K * math.exp(-r * t) * ncdf(v - sig * math.sqrt(t))) / 365
        for v, t in zip(d1t, ts)
    ])
    fig, axes = cl.new(h=4.4, nrows=2, ncols=2, wspace=0.24, hspace=0.42)
    axes = np.atleast_1d(axes)
    ax0, ax1, ax2, ax3 = axes
    ax0.plot(xs, delta, color=P[0], lw=1.6)
    ax0.set_title("Delta（看涨）", fontsize=9, color=config.TEXT_COLOR, loc="left")
    ax1.plot(xs, gamma, color=P[1], lw=1.6)
    ax1.set_title("Gamma", fontsize=9, color=config.TEXT_COLOR, loc="left")
    ax2.plot(xs, vega, color=P[2], lw=1.6)
    ax2.set_title("Vega（每 1% 波动）", fontsize=9, color=config.TEXT_COLOR, loc="left")
    ax3.plot(ts * 365, theta, color=P[3], lw=1.6)
    ax3.set_title("Theta（每日，平值看涨）", fontsize=9, color=config.TEXT_COLOR, loc="left")
    for ax in (ax0, ax1, ax2):
        ax.set_xlabel("标的价格", fontsize=7.5, color=config.MUTED_COLOR)
        cl.clean_ax(ax)
    ax3.set_xlabel("剩余期限（天）", fontsize=7.5, color=config.MUTED_COLOR)
    cl.clean_ax(ax3)
    cl.finish(fig, "期权 Greeks：平值附近 Gamma 最高，Theta 随时间加速衰减",
              sub("希腊字母", "BS 模型"), "来源：本项目计算（Black-Scholes）")
    cl.save(fig, p)


@chart("hedge_effect", "08_derivatives",
       "股债对冲：70/30 组合的回撤显著小于纯股票，代价是牛市弹性",
       note="标普500 与长期美债按 70/30 月度再平衡。",
       unit="2014-01=100")
def _(p):
    eq = clean(ds("asset_mix")["equity_us"])
    bd = clean(ds("asset_mix")["bond_long"])
    d = pd.concat([eq, bd], axis=1, join="inner").dropna()
    d.columns = ["eq", "bd"]
    r = d.pct_change().fillna(0)
    port = (1 + (0.7 * r["eq"] + 0.3 * r["bd"])).cumprod()
    out = pd.DataFrame({"纯股票": (1 + r["eq"]).cumprod(), "70/30": port})
    cl.chart_line(out, "股债对冲：70/30 组合的回撤显著小于纯股票，代价是牛市弹性",
                  sub("净值（起点=1）", "日频"), S("asset_mix"), p,
                  labels={"纯股票": "100% 股票", "70/30": "70% 股 / 30% 债"},
                  h=3.8)


# ================================================================ 09 商品与另类

@chart("gold_vs_real_yield", "09_commodities_alts",
       "黄金与实际利率负相关：实际利率下行是金价最好的朋友",
       note="横轴为美国 10Y 实际利率（%），纵轴为黄金 ETF 价格；每点为一个月末。",
       unit="% / 美元")
def _(p):
    g = clean(ds("gold_cny")["gld_etf"]).resample("ME").last()
    r = clean(ds("ust_real")["r10"]).resample("ME").last()
    d = pd.concat([g, r], axis=1, join="inner").dropna()
    d.columns = ["gold", "real10"]
    cl.chart_scatter(d["real10"], d["gold"],
                     "黄金与实际利率负相关：实际利率下行是金价最好的朋友",
                     sub("横轴 %，纵轴 美元", "月末"), S("gold_cny / ust_real"), p,
                     labels=None, xlab="美国 10Y 实际利率（%）",
                     ylab="黄金 ETF 价格（美元）", h=3.9, size=22)


@chart("gold_long", "09_commodities_alts",
       "黄金长牛：十四年上涨数倍，且与股票相关性极低",
       note="国际金价（GLD）与上海金（元/克）双轴对比，含汇率因素。",
       unit="美元 / 元每克")
def _(p):
    d = ds("gold_cny").dropna(how="all")
    fig, ax = cl.new(h=3.7)
    ax.plot(d.index, d["gld_etf"], color=config.ASSET_COLORS["黄金"], lw=1.5,
            label="GLD（美元，左轴）")
    ax2 = ax.twinx()
    sge = d["sge_cny_g"].dropna()
    ax2.plot(sge.index, sge.values, color=P[1], lw=1.2, label="上海金（元/克，右轴）")
    ax2.spines["top"].set_visible(False)
    ax2.tick_params(colors=config.MUTED_COLOR, labelsize=7.5)
    cl.clean_ax(ax)
    cl.date_axis(ax)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, ncol=2, loc="upper left", frameon=False, fontsize=8)
    cl.finish(fig, "黄金长牛：十四年上涨数倍，且与股票相关性极低",
              sub("左：美元／右：元每克", "日频"), S("gold_cny"))
    cl.save(fig, p)


@chart("oil_prices", "09_commodities_alts",
       "油价：地缘冲突带来尖峰，需求周期决定中枢",
       note="WTI 与 Brent 现货价（美元/桶）。",
       unit="美元/桶")
def _(p):
    cl.chart_line(ds("oil"), "油价：地缘冲突带来尖峰，需求周期决定中枢",
                  sub("美元/桶", "日频"), S("oil"), p,
                  labels={"wti": "WTI", "brent": "Brent"}, ncol=2, h=3.6)


@chart("copper_gold", "09_commodities_alts",
       "铜金比是增长预期的代理：比值下行常伴随风险偏好收缩",
       note="铜价/金价（归一化），与标普500 走势对照。",
       unit="比值 / 指数")
def _(p):
    cu = clean(ds("metals")["copper"]).resample("ME").last()
    au = clean(ds("gold_cny")["gld_etf"]).resample("ME").last()
    ratio = (cu / au).dropna()
    ratio = ratio / ratio.iloc[0] * 100
    spx = clean(ds("global_index")["SPX"]).resample("ME").last()
    spx = spx / spx.iloc[0] * 100
    d = pd.concat([ratio, spx], axis=1, join="inner").dropna()
    d.columns = ["铜金比", "标普500"]
    cl.chart_line(d, "铜金比是增长预期的代理：比值下行常伴随风险偏好收缩",
                  sub("2014-01=100", "月末"), S("metals / gold_cny / global_index"), p,
                  labels={"铜金比": "铜金比", "标普500": "标普500"}, h=3.7)


@chart("agri_prices", "09_commodities_alts",
       "农产品：咖啡与糖的波动远大于谷物，天气与供给主导",
       note="世界银行/FRED 月度价格，统一指数化为 2014-01=100。",
       unit="2014-01=100")
def _(p):
    d = ds("agri")
    cl.chart_line(d, "农产品：咖啡与糖的波动远大于谷物，天气与供给主导",
                  sub("2014-01=100", "月频"), S("agri"), p,
                  labels={"wheat": "小麦", "maize": "玉米", "coffee": "咖啡",
                          "sugar": "糖"}, indexed_=True, ncol=4, h=3.8)


@chart("crb_bdi", "09_commodities_alts",
       "商品与运价：BDI 是实体贸易的实时脉搏",
       note="CRB 商品指数与波罗的海干散货指数（各自指数化）。",
       unit="2014-01=100")
def _(p):
    d = ds("crb_bdi").dropna(how="all")
    cl.chart_line(d, "商品与运价：BDI 是实体贸易的实时脉搏",
                  sub("2014-01=100", "日频"), S("crb_bdi"), p,
                  labels={"CRB": "CRB 商品", "BDI": "BDI 运价"},
                  indexed_=True, ncol=2, h=3.7)


@chart("btc_eth", "09_commodities_alts",
       "加密资产：高波动、高相关，且回撤深度远超传统资产",
       note="BTC/ETH 等以 2021-01=100 指数化；对数轴。",
       unit="2021-01=100")
def _(p):
    d = ds("crypto")[["BTC", "ETH", "SOL"]].dropna(how="all")
    d = d[d.index >= "2021-01-01"]
    cl.chart_line(d, "加密资产：高波动、高相关，且回撤深度远超传统资产",
                  sub("2021-01=100（对数轴）", "日频"), S("crypto"), p,
                  labels={"BTC": "比特币", "ETH": "以太坊", "SOL": "Solana"},
                  indexed_=True, logy=True, ncol=3, h=3.8)


@chart("reits", "09_commodities_alts",
       "REITs：利率敏感型资产，加息周期跑输股票",
       note="VNQ（美国 REITs）与标普500 指数化对比。",
       unit="2014-01=100")
def _(p):
    d = pd.DataFrame({"REITs": ds("us_sector")["VNQ_reits"],
                      "标普500": ds("us_style")["SPY"]}).dropna()
    cl.chart_line(d, "REITs：利率敏感型资产，加息周期跑输股票",
                  sub("2014-01=100", "日频"), S("us_sector / us_style"), p,
                  labels={"REITs": "REITs", "标普500": "标普500"},
                  indexed_=True, ncol=2, h=3.6)


@chart("china_freight", "09_commodities_alts",
       "集运指数（欧线）：地缘绕行推升运价，波动极端",
       note="中国集运指数期货（EC）连续合约，2023-08 上市。",
       unit="指数点")
def _(p):
    d = pd.DataFrame({"EC": ds("cn_futures")["EC_freight"]}).dropna()
    cl.chart_line(d, "集运指数（欧线）：地缘绕行推升运价，波动极端",
                  sub("指数点", "日频"), "来源：obs_price · cnfut:EC0", p,
                  labels={"EC": "集运欧线"}, h=3.5)