"""图表分册：10 全球 · 11 风险 · 12 组合 · 13 案例 · 14 数据 · 15 速查。"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd

from .. import chartlib as cl
from .. import config
from ..datasets import ds
from ..stats import cagr, clean, max_dd, underwater
from . import S, chart, cols, sub

P = np.array(config.PALETTE)


# ================================================================ 10 全球

@chart("dxy", "10_global",
       "美元指数：2022 年见顶后高位震荡，新兴市场货币仍承压",
       note="广义贸易加权美元与新兴市场美元指数（美联储口径）。",
       unit="指数")
def _(p):
    d = ds("dxy")
    cl.chart_line(d, "美元指数：2022 年见顶后高位震荡，新兴市场货币仍承压",
                  sub("指数（2006-01=100 口径）", "日频"), S("dxy"), p,
                  labels={"broad": "广义美元", "em": "新兴市场美元", "afe": "发达市场美元"},
                  ncol=3, h=3.7)


@chart("em_fx", "10_global",
       "新兴市场汇率：对美元普遍贬值，是本币资产的隐形拖累",
       note="各货币兑美元汇率指数化（2014-01=100）；上升表示该货币升值。",
       unit="2014-01=100")
def _(p):
    d = ds("em_fx")
    cl.chart_line(d, "新兴市场汇率：对美元普遍贬值，是本币资产的隐形拖累",
                  sub("2014-01=100", "日频"), S("em_fx",
                                            "USDCNY=人民币兑美元"), p,
                  labels={"BRL": "巴西雷亚尔", "INR": "印度卢比", "KRW": "韩元",
                          "MXN": "墨西哥比索", "TWD": "新台币", "THB": "泰铢",
                          "JPY": "日元", "CNY": "人民币"}, indexed_=True,
                  ncol=4, h=3.9)


@chart("tic_holders", "10_global",
       "外国持有美债：中国自 2018 年后持续减持，日本仍是第一大持有国",
       note="TIC 月度数据，十亿美元；2025 年后部分国家口径调整。",
       unit="十亿美元")
def _(p):
    d = ds("tic").dropna(how="all")
    d = d[d.index >= "2015-01-01"]
    cl.chart_line(d, "外国持有美债：中国自 2018 年后持续减持，日本仍是第一大持有国",
                  sub("十亿美元", "月频"), S("tic"), p,
                  labels={"china": "中国", "japan": "日本", "uk": "英国",
                          "belgium": "比利时", "lux": "卢森堡",
                          "canada": "加拿大"}, ncol=3, h=3.9)


@chart("global_liquidity", "10_global",
       "全球流动性三件套：准备金、逆回购与财政账户此消彼长",
       note="美联储准备金与逆回购、财政部一般账户（TGA），万亿美元。",
       unit="万亿美元")
def _(p):
    from ..datasource import series_renamed

    tga = series_renamed([("treasury:fiscal:tga.open", "tga")])["tga"] / 1e6
    d = ds("us_money")[["reserves", "rrp"]].join(tga, how="outer")
    d = d[d.index >= "2022-05-01"]
    cl.chart_line(d, "全球流动性三件套：准备金、逆回购与财政账户此消彼长",
                  sub("万亿美元", "周/日频"), S("us_money", "+ treasury:fiscal:tga"),
                  p, labels={"reserves": "准备金", "rrp": "逆回购",
                             "tga": "财政部 TGA"}, ncol=3, h=3.7)


@chart("cofer", "10_global",
       "储备货币份额：美元仍是主导，人民币份额缓慢上升",
       note="IMF COFER 已分配储备的币种占比（%）；季度数据。",
       unit="%")
def _(p):
    d = ds("cofer").dropna(how="all")
    cl.chart_line(d, "储备货币份额：美元仍是主导，人民币份额缓慢上升",
                  sub("%", "季频"), S("cofer"), p,
                  labels={"USD": "美元", "EUR": "欧元", "JPY": "日元",
                          "GBP": "英镑", "CNY": "人民币", "other": "其他"},
                  ncol=3, h=3.8)


@chart("gpr_epu", "10_global",
       "地缘与政策不确定性：冲击频繁，但均值回归很快",
       note="地缘政治风险指数（GPR）与美国经济政策不确定性（EPU）。",
       unit="指数")
def _(p):
    d = ds("gpr_epu")
    cl.chart_line(d, "地缘与政策不确定性：冲击频繁，但均值回归很快",
                  sub("指数", "日/月频"), S("gpr_epu"), p,
                  labels={"gpr": "GPR 地缘风险", "epu_us": "美国 EPU",
                          "epu_global": "全球 EPU"}, ncol=3, h=3.7)


# ================================================================ 11 风险

@chart("var_es", "11_risk",
       "VaR 与 ES：VaR 只划一条线，ES 才回答「破了以后有多惨」",
       note="沪深300 日收益分布；95% VaR 与 ES 位置见标注。",
       unit="%")
def _(p):
    r = clean(ds("cn_index")["CSI300"]).pct_change().dropna() * 100
    var = float(r.quantile(0.05))
    es = float(r[r <= var].mean())
    cl.chart_hist(r, "VaR 与 ES：VaR 只划一条线，ES 才回答「破了以后有多惨」",
                  sub("%（日收益）", f"n={len(r)}"), S("cn_index", "CSI300"),
                  p, bins=60, xlab="日收益率（%）", h=3.7,
                  vlines=[(var, f"VaR95 {var:.1f}%"), (es, f"ES95 {es:.1f}%")])


@chart("underwater", "11_risk",
       "水下曲线：A 股的回本周期以年计",
       note="相对历史高点的回撤（%）；横轴为时间。",
       unit="%")
def _(p):
    d = pd.DataFrame({"沪深300": ds("cn_index")["CSI300"],
                      "标普500": ds("global_index")["SPX"]}).dropna()
    dd = cl.drawdown_df(d)
    cl.chart_line(dd, "水下曲线：A 股的回本周期以年计",
                  sub("%（相对历史高点）", "日频"), S("cn_index / global_index"), p,
                  labels={"沪深300": "沪深300", "标普500": "标普500"},
                  zero=True, ncol=2, h=3.8)


@chart("rolling_corr", "11_risk",
       "股债 63 日滚动相关：负相关不是常数，2022 年后转正",
       note="标普500 与长期美债日收益的 63 日滚动相关。",
       unit="相关系数")
def _(p):
    eq = clean(ds("asset_mix")["equity_us"])
    bd = clean(ds("asset_mix")["bond_long"])
    rc = clean(eq).pct_change().rolling(63).corr(clean(bd).pct_change()).dropna()
    cl.chart_line(pd.DataFrame({"corr63": rc}),
                  "股债 63 日滚动相关：负相关不是常数，2022 年后转正",
                  sub("相关系数", "日频"), S("asset_mix"), p,
                  labels={"corr63": "63 日滚动相关"}, zero=True, h=3.6)


@chart("stress_table", "11_risk",
       "历史压力情景：同一次冲击下，各资产跌幅差异巨大",
       note="指定区间内的最大回撤（%）；2020 为疫情冲击，2022 为加息冲击。",
       unit="%")
def _(p):
    assets = {
        "标普500": ds("global_index")["SPX"],
        "沪深300": ds("cn_index")["CSI300"],
        "长期美债": ds("bond_etf")["tlt"],
        "黄金": ds("cn_etf")["GoldETF"],
        "比特币": ds("crypto")["BTC"],
    }
    windows = {
        "2015 股灾": ("2015-06-01", "2016-02-29"),
        "2018 Q4": ("2018-09-20", "2018-12-31"),
        "2020 疫情": ("2020-02-01", "2020-03-31"),
        "2022 加息": ("2022-01-01", "2022-10-31"),
    }
    rows = {}
    for name, s in assets.items():
        vals = []
        for w, (a, b) in windows.items():
            sub_ = s.loc[a:b].dropna()
            vals.append(max_dd(sub_) if len(sub_) > 10 else np.nan)
        rows[name] = vals
    m = pd.DataFrame(rows, index=list(windows)).T
    cl.chart_heatmap(m, "历史压力情景：同一次冲击下，各资产跌幅差异巨大",
                     sub("%（区间最大回撤）", ""), 
                     "来源：obs_price（本项目计算）", p,
                     fmt="{:.0f}", center=0, h=4.0, cbar_label="%",
                     xlab="情景", ylab="资产")


@chart("margin_leverage", "11_risk",
       "两融余额是散户杠杆的温度计：快速抬升后往往跟着回撤",
       note="上图为两融余额（万亿元），下图为沪深300（点）。",
       unit="万亿元 / 点")
def _(p):
    m = ds("market_panel")["margin"].dropna() / 1e4
    px = ds("cn_index")["CSI300"]
    d = pd.DataFrame({"margin": m, "csi": px}).dropna()
    cl.chart_panel(d, "两融余额是散户杠杆的温度计：快速抬升后往往跟着回撤",
                   sub("万亿元 / 点", "日频"), S("market_panel / cn_index"), p,
                   panels=[("margin", "两融余额（万亿元）", False),
                           ("csi", "沪深300（点）", False)],
                   labels={"margin": "两融余额", "csi": "沪深300"}, h=4.3)


@chart("recovery_time", "11_risk",
       "距离历史新高：A 股与港股的回本时间最长",
       note="自最近一次历史高点至今的自然日数；未回本为正。",
       unit="天")
def _(p):
    data = {
        "沪深300": ds("cn_index")["CSI300"],
        "恒生指数": ds("global_index")["HSI"],
        "标普500": ds("global_index")["SPX"],
        "纳斯达克100": ds("global_index")["NDX"],
        "日经225": ds("global_index")["N225"],
        "黄金": ds("cn_etf")["GoldETF"],
    }
    rows = {}
    for k, s in data.items():
        s = clean(s)
        peak_date = s.idxmax()
        rows[k] = (s.index[-1] - peak_date).days
    s = pd.Series(rows).sort_values()
    cl.chart_bars(s, "距离历史新高：A 股与港股的回本时间最长",
                  sub("天", "自最近高点"), "来源：obs_price（本项目计算）", p,
                  fmt="{:.0f}", horizontal=True, h=3.7)


# ================================================================ 12 组合

@chart("efficient_frontier_assets", "12_portfolio",
       "有效前沿：加入低相关资产能把同样的风险换成更高收益",
       note="由 7 类资产日收益随机组合 3000 次得到；点为风险-收益分布。",
       unit="%")
def _(p):
    d = ds("asset_mix")[["equity_us", "bond_long", "gold", "commodity",
                         "reits", "em_equity", "high_yield"]].dropna()
    r = d.pct_change().dropna()
    mu = r.mean() * 252 * 100
    cov = r.cov() * 252
    rng = np.random.default_rng(7)
    n = 3000
    W = rng.dirichlet(np.ones(len(mu)), n)
    port_ret = W @ mu.values
    port_vol = np.sqrt(np.einsum("ij,jk,ik->i", W, cov.values, W)) * 100
    sharpes = port_ret / port_vol
    fig, ax = cl.new(h=4.0)
    sc = ax.scatter(port_vol, port_ret, c=sharpes, cmap="viridis", s=7, alpha=0.55,
                    zorder=3)
    i = int(np.argmax(sharpes))
    ax.scatter([port_vol[i]], [port_ret[i]], s=110, marker="*",
               color=config.UP_COLOR, zorder=5, label="最高夏普组合")
    eq = np.ones(len(mu)) / len(mu)
    ax.scatter([np.sqrt(eq @ cov.values @ eq) * 100], [eq @ mu.values],
               s=70, marker="D", color=P[3], zorder=5, label="等权组合")
    cl.clean_ax(ax)
    ax.set_xlabel("年化波动（%）", fontsize=8.5, color=config.MUTED_COLOR)
    ax.set_ylabel("年化收益（%）", fontsize=8.5, color=config.MUTED_COLOR)
    cb = fig.colorbar(sc, ax=ax, fraction=0.026, pad=0.02)
    cb.set_label("夏普比率", fontsize=7.5, color=config.MUTED_COLOR)
    cb.outline.set_visible(False)
    cl.legend(ax, ncol=2, loc="lower right")
    cl.finish(fig, "有效前沿：加入低相关资产能把同样的风险换成更高收益",
              sub("%", "日频·随机权重"), S("asset_mix"))
    cl.save(fig, p)


@chart("sixty_forty", "12_portfolio",
       "60/40 组合：波动减半，长期收益只小幅落后",
       note="标普500 与长期美债按 60/40 月度再平衡，与纯股票对比。",
       unit="2014-01=100")
def _(p):
    eq = clean(ds("asset_mix")["equity_us"])
    bd = clean(ds("asset_mix")["bond_long"])
    d = pd.concat([eq, bd], axis=1, join="inner").dropna()
    d.columns = ["eq", "bd"]
    r = d.pct_change().fillna(0)
    m = (1 + 0.6 * r["eq"] + 0.4 * r["bd"])
    out = pd.DataFrame({"股市": (1 + r["eq"]), "60/40": m}).cumprod()
    cl.chart_line(out, "60/40 组合：波动减半，长期收益只小幅落后",
                  sub("净值（起点=1）", "日频"), S("asset_mix"), p,
                  labels={"股市": "100% 股票", "60/40": "60/40 组合"}, h=3.8)


@chart("rebalance_effect", "12_portfolio",
       "再平衡：在震荡市里能带来额外收益，在单边市里是拖累",
       note="60/40 组合：不再平衡、年度再平衡、季度再平衡三条净值曲线。",
       unit="净值")
def _(p):
    eq = clean(ds("asset_mix")["equity_us"]).resample("ME").last()
    bd = clean(ds("asset_mix")["bond_long"]).resample("ME").last()
    d = pd.concat([eq, bd], axis=1, join="inner").dropna()
    d.columns = ["eq", "bd"]
    r = d.pct_change().fillna(0)

    def run(freq):
        w = np.array([0.6, 0.4])
        nav = 1.0
        navs = []
        for i, (_, row) in enumerate(r.iterrows()):
            w = w * (1 + row.values)
            nav *= w.sum()
            navs.append(nav)
            w = w / w.sum()
            if freq and (i + 1) % freq == 0:
                w = np.array([0.6, 0.4])
        return pd.Series(navs, index=r.index)

    out = pd.DataFrame({"不再平衡": run(None), "年度再平衡": run(12),
                        "季度再平衡": run(3)})
    cl.chart_line(out, "再平衡：在震荡市里能带来额外收益，在单边市里是拖累",
                  sub("净值（起点=1）", "月频"), S("asset_mix", "本项目计算"), p,
                  labels={c: c for c in out.columns}, h=3.8)


@chart("risk_parity_weights", "12_portfolio",
       "风险平价：按波动倒数配权，债券拿到最大权重",
       note="权重 ∝ 1/年化波动，仅用价格波动，不考虑相关性。",
       unit="%")
def _(p):
    d = ds("asset_mix")[["equity_us", "bond_long", "gold", "commodity",
                         "reits", "em_equity", "high_yield"]].dropna()
    vol = d.pct_change().std() * math.sqrt(252)
    w = (1 / vol) / (1 / vol).sum() * 100
    zh = {"equity_us": "美股", "bond_long": "美国长债", "gold": "黄金",
          "commodity": "商品", "reits": "REITs", "em_equity": "新兴市场股",
          "high_yield": "高收益债"}
    w.index = [zh[i] for i in w.index]
    cl.chart_bars(w, "风险平价：按波动倒数配权，债券拿到最大权重",
                  sub("%", "全样本波动"), S("asset_mix", "本项目计算"), p,
                  fmt="{:.1f}", horizontal=True, h=3.5,
                  colors=[P[0]] * len(w))


@chart("glidepath", "12_portfolio",
       "下滑轨道：距离用钱越近，权益比例越低",
       note="目标日期基金的典型权益比例路径；粗线为中性情形。",
       unit="权益比例（%）")
def _(p):
    yrs = np.arange(40, -1, -1)
    fig, ax = cl.new(h=3.5)
    base = np.clip(30 + (yrs / 40) * 60, 30, 90)
    for i, (off, lab, alpha) in enumerate([(0, "中性", 1.0), (10, "激进 +10", 0.55),
                                           (-10, "保守 −10", 0.55)]):
        y = np.clip(base + off, 10, 95)
        ax.plot(yrs, y, lw=1.8 if i == 0 else 1.2,
                color=P[0] if i == 0 else P[3], alpha=alpha, label=lab)
    ax.set_xlabel("距离退休的年数", fontsize=8, color=config.MUTED_COLOR)
    ax.set_ylabel("权益比例（%）", fontsize=8, color=config.MUTED_COLOR)
    cl.clean_ax(ax)
    cl.legend(ax, ncol=3, loc="upper left")
    cl.finish(fig, "下滑轨道：距离用钱越近，权益比例越低",
              sub("%", "示意"), "来源：本项目计算（示意，非投资建议）")
    cl.save(fig, p)


@chart("portfolio_drift", "12_portfolio",
       "不再平衡的漂移：十年后权益权重从 60% 升到 70% 以上",
       note="60/40 组合不再平衡时，权益权重随美股上涨自然抬升。",
       unit="%")
def _(p):
    eq = clean(ds("asset_mix")["equity_us"]).resample("ME").last()
    bd = clean(ds("asset_mix")["bond_long"]).resample("ME").last()
    d = pd.concat([eq, bd], axis=1, join="inner").dropna()
    d.columns = ["eq", "bd"]
    r = d.pct_change().fillna(0)
    w = np.array([0.6, 0.4])
    ws = []
    for _, row in r.iterrows():
        w = w * (1 + row.values)
        w = w / w.sum()
        ws.append(w[0] * 100)
    s = pd.Series(ws, index=r.index)
    cl.chart_line(pd.DataFrame({"w_eq": s}),
                  "不再平衡的漂移：十年后权益权重从 60% 升到 70% 以上",
                  sub("%（权益权重）", "月频"), S("asset_mix", "本项目计算"), p,
                  labels={"w_eq": "权益权重"}, h=3.5)


# ================================================================ 13 案例

@chart("china_2015", "13_cases",
       "2015 股灾：杠杆牛市的自我强化与崩塌",
       note="上：沪深300；下：两融余额（万亿元）。杠杆见顶先于指数见顶。",
       unit="点 / 万亿元")
def _(p):
    px = ds("cn_index")["CSI300"].loc["2014-06-01":"2016-06-30"]
    mg = ds("market_panel")["margin"].loc["2014-06-01":"2016-06-30"] / 1e4
    d = pd.DataFrame({"csi": px, "margin": mg}).dropna()
    cl.chart_panel(d, "2015 股灾：杠杆牛市的自我强化与崩塌",
                   sub("点 / 万亿元", "日频"), S("cn_index / market_panel"), p,
                   panels=[("csi", "沪深300（点）", False),
                           ("margin", "两融余额（万亿元）", False)],
                   labels={"csi": "沪深300", "margin": "两融余额"}, h=4.3)


@chart("covid_2020", "13_cases",
       "2020 疫情冲击：四周内跌幅超过 30%，但修复仅用半年",
       note="2020-01 至 2020-12 各资产走势（2019-12-31=100）。",
       unit="2019-12=100")
def _(p):
    d = pd.DataFrame({
        "标普500": ds("global_index")["SPX"],
        "沪深300": ds("cn_index")["CSI300"],
        "黄金": ds("cn_etf")["GoldETF"],
        "长期美债": ds("bond_etf")["tlt"],
    }).loc["2020-01-01":"2020-12-31"].dropna(how="all")
    cl.chart_line(d, "2020 疫情冲击：四周内跌幅超过 30%，但修复仅用半年",
                  sub("2020-01-02 = 100", "日频"), S("global_index / cn_index"), p,
                  labels={c: c for c in d.columns}, indexed_=True, ncol=4, h=3.9)


@chart("rate_shock_2022", "13_cases",
       "2022 加息冲击：股债双杀，60/40 组合遭遇最差年份之一",
       note="2022-01 至 2022-12；长期美债跌幅超过股票。",
       unit="2022-01=100")
def _(p):
    d = pd.DataFrame({
        "长期美债": ds("bond_etf")["tlt"],
        "标普500": ds("global_index")["SPX"],
        "黄金": ds("cn_etf")["GoldETF"],
        "美元": ds("dxy")["broad"],
    }).loc["2022-01-01":"2022-12-31"].dropna(how="all")
    cl.chart_line(d, "2022 加息冲击：股债双杀，60/40 组合遭遇最差年份之一",
                  sub("2022-01-03 = 100", "日频"), S("bond_etf / global_index / dxy"), p,
                  labels={c: c for c in d.columns}, indexed_=True, ncol=4, h=3.9)


@chart("ai_rally", "13_cases",
       "AI 行情：半导体成为这轮周期的最强 beta",
       note="2023-01 以来 SMH（半导体）、纳指100、标普500 与沪深300。",
       unit="2023-01=100")
def _(p):
    from ..datasource import prices

    smh = prices(["us:SMH"])["us:SMH"]
    d = pd.DataFrame({"半导体 SMH": smh,
                      "纳斯达克100": ds("global_index")["NDX"],
                      "标普500": ds("global_index")["SPX"],
                      "沪深300": ds("cn_index")["CSI300"]})
    d = d.loc["2023-01-01":].dropna(how="all")
    cl.chart_line(d, "AI 行情：半导体成为这轮周期的最强 beta",
                  sub("2023-01-03 = 100", "日频"), S("global_index / cn_index + us:SMH"), p,
                  labels={c: c for c in d.columns}, indexed_=True, ncol=4, h=3.9)


@chart("neg_event_returns", "13_cases",
       "负面事件的代价：退市与违约类公告后 20 日超额收益最差",
       note="事件后 20 个交易日的平均超额收益（%）；样本为 A 股公告事件库。",
       unit="%")
def _(p):
    ne = ds("neg_events")
    g = ne.groupby("event_type").agg(n=("excess_20d", "size"),
                                     e20=("excess_20d", "mean"))
    g = g[g["n"] >= 100].sort_values("e20")
    zh = {"reduction": "减持", "management": "管理层变动", "lawsuit": "诉讼",
          "freeze": "股份冻结", "performance": "业绩变脸", "delisting": "退市风险",
          "inquiry": "问询函", "penalty": "处罚", "bankruptcy": "破产",
          "investigation": "立案调查", "default": "违约", "production": "停产"}
    g.index = [zh.get(i, i) for i in g.index]
    s = (g["e20"] * 100).sort_values()
    cl.chart_bars(s, "负面事件的代价：退市与违约类公告后 20 日超额收益最差",
                  sub("%（20 日平均超额收益）", "事件库"), S("neg_events"), p,
                  fmt="{:+.2f}", horizontal=True, h=4.0,
                  colors=[config.DOWN_COLOR if v < 0 else config.UP_COLOR for v in s.values])


@chart("event_study_curve", "13_cases",
       "事件研究：负面冲击的路径因类型而异",
       note="主要负面事件在 1/5/20 个交易日后的平均超额收益（%）。",
       unit="%")
def _(p):
    ne = ds("neg_events")
    kinds = ["delisting", "default", "performance", "lawsuit", "freeze", "reduction"]
    zh = {"delisting": "退市风险", "default": "违约", "performance": "业绩变脸",
          "lawsuit": "诉讼", "freeze": "股份冻结", "reduction": "减持"}
    fig, ax = cl.new(h=3.7)
    xs = [1, 5, 20]
    for i, k in enumerate(kinds):
        g = ne[ne["event_type"] == k]
        if len(g) < 50:
            continue
        ys = [g["excess_1d"].mean() * 100, g["excess_5d"].mean() * 100,
              g["excess_20d"].mean() * 100]
        ax.plot(xs, ys, marker="o", ms=4, lw=1.5, color=P[i], label=zh[k])
    ax.set_xticks(xs)
    ax.set_xticklabels(["1 日", "5 日", "20 日"])
    ax.axhline(0, color="#9aa5b1", lw=0.8)
    cl.clean_ax(ax)
    cl.legend(ax, ncol=3, loc="lower left")
    cl.finish(fig, "事件研究：负面冲击的路径因类型而异",
              sub("%（平均超额收益）", "事件库"), S("neg_events"))
    cl.save(fig, p)


# ================================================================ 14 数据

@chart("table_inventory", "14_data",
       "数据库表规模：行情与基本面事实表是主体",
       note="各主要表的行数（对数轴）；仅列本项目使用的表。",
       unit="行")
def _(p):
    from ..datasource import sql

    pairs = [("eco: obs_series", ("eco", "obs_series")),
             ("eco: obs_price", ("eco", "obs_price")),
             ("eco: dim_series", ("eco", "dim_series")),
             ("ashare: fact_factor_monthly", ("ashare", "fact_factor_monthly")),
             ("ashare: fact_valuation_monthly", ("ashare", "fact_valuation_monthly")),
             ("ashare: fact_financial_indicator", ("ashare", "fact_financial_indicator")),
             ("company: fact_score_metric", ("company", "fact_score_metric")),
             ("company: fact_fundamental", ("company", "fact_fundamental")),
             ("negative: fact_notice", ("negative", "fact_notice")),
             ("market: obs_market_daily", ("market", "obs_market_daily"))]
    rows = {}
    for label, (db, tbl) in pairs:
        try:
            rows[label] = int(sql(db, f"SELECT COUNT(*) AS n FROM {tbl}")["n"].iloc[0])
        except Exception:
            rows[label] = np.nan
    s = pd.Series(rows).dropna().sort_values()
    fig, ax = cl.new(h=3.9)
    ax.barh(s.index, s.values, color=P[0], height=0.64, zorder=3)
    ax.set_xscale("log")
    for i, v in enumerate(s.values):
        ax.text(v * 1.1, i, f"{v:,.0f}", va="center", fontsize=7,
                color=config.MUTED_COLOR)
    cl.clean_ax(ax, grid_axis="x")
    ax.xaxis.grid(True, color=config.GRID_COLOR, lw=0.8)
    cl.finish(fig, "数据库表规模：行情与基本面事实表是主体",
              sub("行（对数轴）", ""), "来源：各源库")
    cl.save(fig, p)


@chart("quality_flags", "14_data",
       "序列体检：缺失与陈旧是主要问题，尖峰次之",
       note="meta_quality 的 issue 标签计数（一个序列可命中多个标签）。",
       unit="条")
def _(p):
    from ..datasource import sql

    df = sql("eco", "SELECT issue FROM meta_quality WHERE issue IS NOT NULL AND issue <> ''")
    cnt: dict[str, int] = {}
    for v in df["issue"].astype(str):
        for k in v.split(","):
            k = k.strip()
            if k:
                cnt[k] = cnt.get(k, 0) + 1
    s = pd.Series(cnt).sort_values()
    zh = {"short": "样本过短", "stale": "长期未更新", "sparse": "缺失过多",
          "spike": "异常尖峰"}
    s.index = [zh.get(i, i) for i in s.index]
    cl.chart_bars(s, "序列体检：缺失与陈旧是主要问题，尖峰次之",
                  sub("条", ""), "来源：eco_miner.db · meta_quality", p,
                  fmt="{:.0f}", horizontal=True, h=3.5, colors=[P[1]] * len(s))


@chart("catalog_categories", "14_data",
       "指标覆盖：农业、机构持仓、能源与食品序列最多",
       note="按 category 统计序列条数（对数轴）。",
       unit="条")
def _(p):
    from ..datasets import catalog

    cat = catalog()
    s = cat.groupby("category")["n_series"].sum().sort_values(ascending=False).head(16)
    fig, ax = cl.new(h=3.8)
    ax.barh(s.index[::-1], s.values[::-1], color=P[0], height=0.64, zorder=3)
    ax.set_xscale("log")
    for i, v in enumerate(s.values[::-1]):
        ax.text(v * 1.1, i, f"{v:,}", va="center", fontsize=7,
                color=config.MUTED_COLOR)
    cl.clean_ax(ax, grid_axis="x")
    ax.xaxis.grid(True, color=config.GRID_COLOR, lw=0.8)
    cl.finish(fig, "指标覆盖：农业、机构持仓、能源与食品序列最多",
              sub("条（对数轴）", ""), "来源：eco_miner.db · dim_series")
    cl.save(fig, p)


# ================================================================ 15 速查

@chart("metric_coverage", "15_reference",
       "指标地图：哪些主题有长历史、哪些只有短样本",
       note="行=来源、列=类别；颜色为该组合下的序列数（对数着色）。",
       unit="条")
def _(p):
    from ..datasets import catalog

    cat = catalog()
    top_src = cat.groupby("source")["n_series"].sum().nlargest(10).index
    top_cat = cat.groupby("category")["n_series"].sum().nlargest(12).index
    m = (cat[cat["source"].isin(top_src) & cat["category"].isin(top_cat)]
         .pivot_table(index="source", columns="category", values="n_series",
                      aggfunc="sum")
         .reindex(index=top_src, columns=top_cat)
         .fillna(0))
    m = np.log10(m.replace(0, np.nan))
    cl.chart_heatmap(m, "指标地图：哪些主题有长历史、哪些只有短样本",
                     sub("log10(序列数)", ""), "来源：eco_miner.db · dim_series", p,
                     fmt="{:.1f}", h=4.6, cbar_label="log10 条数",
                     xlab="类别", ylab="来源", annot_size=5.5)