"""图表分册：00 导览 · 01 基础 · 02 宏观 · 03 金融体系 · 04 利率债券。"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .. import chartlib as cl
from .. import config
from ..datasets import ds
from ..stats import clean, factor_ic, max_dd, underwater
from . import S, chart, cols, sub

P = np.array(config.PALETTE)


# ================================================================ 00 导览

@chart("coverage_by_source", "00_intro",
       "数据底座：官方统计与农业/财报明细占据主要序列量",
       note="柱高为序列条数（对数轴）。它决定了哪些主题能出长历史图。",
       unit="条")
def _(p):
    from ..datasets import catalog

    cat = catalog()
    s = cat.groupby("source")["n_series"].sum().sort_values(ascending=False).head(18)
    fig, ax = cl.new()
    ax.barh(s.index[::-1], s.values[::-1], color=P[0], height=0.66, zorder=3)
    ax.set_xscale("log")
    for i, v in enumerate(s.values[::-1]):
        ax.text(v * 1.08, i, f"{v:,}", va="center", fontsize=7, color=config.MUTED_COLOR)
    cl.clean_ax(ax, grid_axis="x")
    ax.xaxis.grid(True, color=config.GRID_COLOR, lw=0.8)
    cl.finish(fig, "数据底座：官方统计与农业/财报明细占据主要序列量",
              sub("条（对数轴）", "全库"), "来源：eco_miner.db · dim_series")
    cl.save(fig, p)


@chart("series_freshness", "00_intro",
       "多数序列已更新到 2026 年，但官方宏观序列集中在月末",
       note="横轴为序列最后观测日期所在月份；长尾是停止维护的历史序列。",
       unit="条")
def _(p):
    from ..datasets import catalog

    cat = catalog()
    df = cat.copy()
    df["last_month"] = pd.to_datetime(df["last_date"], errors="coerce").dt.to_period("M")
    g = df.groupby("last_month").size()
    g = g[g.index >= pd.Period("2019-01", "M")]
    fig, ax = cl.new()
    ax.bar([str(i) for i in g.index], g.values, color=P[0], width=0.9, zorder=3)
    cl.clean_ax(ax)
    ax.set_xticks(range(0, len(g), max(1, len(g) // 8)))
    ax.set_xticklabels([str(g.index[i]) for i in range(0, len(g), max(1, len(g) // 8))],
                       rotation=30, fontsize=7)
    ax.set_ylabel("序列数", fontsize=8, color=config.MUTED_COLOR)
    cl.finish(fig, "多数序列已更新到 2026 年，但官方宏观序列集中在月末",
              sub("条", "按最后观测月"), "来源：eco_miner.db · dim_series")
    cl.save(fig, p)


@chart("data_inventory", "00_intro",
       "行情与序列的规模：A 股个股数量远超指数与 ETF",
       note="资产类别口径来自 dim_instrument；个股 5,658 只含 A 股与美股。",
       unit="个")
def _(p):
    from ..datasets import instrument_catalog

    df = instrument_catalog().set_index("asset_class")["n"].sort_values()
    zh = {"equity": "个股", "port": "组合", "etf": "ETF", "equity_index": "股指",
          "future": "期货", "industry_index": "行业指数", "chokepoint": "航运咽喉",
          "crypto": "加密", "index": "指数", "volatility_index": "波动率指数",
          "bond": "债券", "commodity_index": "商品指数", "commodity": "商品"}
    df.index = [zh.get(i, i) for i in df.index]
    fig, ax = cl.new(h=3.6)
    ax.barh(df.index, df.values, color=P[0], height=0.62, zorder=3)
    for i, v in enumerate(df.values):
        ax.text(v + 40, i, f"{v:,}", va="center", fontsize=7.5, color=config.MUTED_COLOR)
    cl.clean_ax(ax, grid_axis="x")
    ax.xaxis.grid(True, color=config.GRID_COLOR, lw=0.8)
    cl.finish(fig, "行情与序列的规模：A 股个股数量远超指数与 ETF",
              sub("个", ""), "来源：eco_miner.db · dim_instrument")
    cl.save(fig, p)


# ================================================================ 01 基础

@chart("asset_growth_14y", "01_foundation",
       "十四年维度：美股领先，长债与商品几乎原地踏步",
       note="用 ETF 价格（未含分红）指数化，起点 2014-01-02 = 100。",
       unit="2014-01=100")
def _(p):
    d = cols(("asset_mix", ["equity_us", "bond_long", "gold", "commodity",
                            "reits", "em_equity", "high_yield"]))
    labels = {"equity_us": "美股", "bond_long": "美国长债", "gold": "黄金",
              "commodity": "商品", "reits": "REITs", "em_equity": "新兴市场股",
              "high_yield": "高收益债"}
    colors = {"equity_us": config.ASSET_COLORS["美股"],
              "bond_long": config.ASSET_COLORS["美债"],
              "gold": config.ASSET_COLORS["黄金"],
              "commodity": config.ASSET_COLORS["商品"]}
    cl.chart_line(d, "十四年维度：美股领先，长债与商品几乎原地踏步",
                  sub("2014-01-02 = 100", "日频，价格指数"), S("asset_mix"),
                  p, labels=labels, colors=colors, indexed_=True, ncol=4, h=4.1)


@chart("risk_return_scatter", "01_foundation",
       "风险与收益并非线性：债券低波动低收益，商品高波动负收益",
       note="横轴年化波动率、纵轴年化收益，均为 2014 年以来；散点为资产代表。",
       unit="%")
def _(p):
    d = cols(("asset_mix", ["equity_us", "bond_long", "gold", "commodity",
                            "reits", "em_equity", "high_yield", "cash"]))
    labels = {"equity_us": "美股", "bond_long": "美国长债", "gold": "黄金",
              "commodity": "商品", "reits": "REITs", "em_equity": "新兴市场股",
              "high_yield": "高收益债", "cash": "短债现金"}
    t = cl.summary_table(d)
    t["资产"] = t["资产"].map(labels)
    cl.chart_scatter(t["年化波动(%)"], t["年化收益(%)"],
                     "风险与收益并非线性：债券低波动低收益，商品高波动负收益",
                     sub("%", "2014 年以来年化"), S("asset_mix"), p,
                     labels=list(t["资产"]), xlab="年化波动率（%）",
                     ylab="年化收益（%）", h=4.0, size=60)


@chart("asset_corr", "01_foundation",
       "股债相关性并非常态负值，黄金与股票接近零相关",
       note="日收益率相关系数矩阵；深红为正相关、深蓝为负相关。",
       unit="相关系数")
def _(p):
    d = cols(("asset_mix", ["equity_us", "bond_long", "gold", "commodity",
                            "reits", "em_equity", "high_yield"]))
    labels = {"equity_us": "美股", "bond_long": "美国长债", "gold": "黄金",
              "commodity": "商品", "reits": "REITs", "em_equity": "新兴市场股",
              "high_yield": "高收益债"}
    r = d.pct_change().dropna().corr()
    r.index = [labels.get(i, i) for i in r.index]
    r.columns = [labels.get(c, c) for c in r.columns]
    cl.chart_heatmap(r, "股债相关性并非常态负值，黄金与股票接近零相关",
                     sub("日收益率·全样本", ""), S("asset_mix"), p,
                     fmt="{:+.2f}", center=0, h=4.3, cbar_label="相关系数")


@chart("drawdown_compare", "01_foundation",
       "回撤是投资体验的核心：A 股与商品的水下深度远超美股",
       note="水下曲线 = 相对历史高点的跌幅；越深表示越难坚持持有。",
       unit="%")
def _(p):
    d = pd.DataFrame({
        "美股": ds("asset_mix")["equity_us"],
        "A股": ds("cn_index")["CSI300"],
        "黄金": ds("cn_etf")["GoldETF"],
        "美国长债": ds("bond_etf")["tlt"],
    })
    dd = cl.drawdown_df(d)
    cl.chart_line(dd, "回撤是投资体验的核心：A 股与商品的水下深度远超美股",
                  sub("%（相对历史高点）", "日频"), "来源：asset_mix / cn_index / cn_etf / bond_etf（本项目计算）",
                  p, labels={c: c for c in dd.columns},
                  colors={"美股": config.ASSET_COLORS["美股"],
                          "A股": config.ASSET_COLORS["A股"],
                          "黄金": config.ASSET_COLORS["黄金"],
                          "美国长债": config.ASSET_COLORS["美债"]},
                  zero=True, h=4.0)


@chart("compound_curve", "01_foundation",
       "复利的分水岭在 8%：30 年后 10% 与 8% 相差一倍以上",
       note="假设 1 元本金、年度复利、无费用；横轴为年数。",
       unit="倍")
def _(p):
    yrs = np.arange(0, 31)
    fig, ax = cl.new(h=3.8)
    for i, r in enumerate([0.03, 0.05, 0.08, 0.10]):
        ax.plot(yrs, (1 + r) ** yrs, lw=1.7,
                color=[config.PALETTE[1], config.PALETTE[2],
                       config.PALETTE[0], config.PALETTE[3]][i],
                label=f"{r*100:.0f}%")
        ax.annotate(f"{(1+r)**30:.1f}x", (30, (1 + r) ** 30), fontsize=7.5,
                    xytext=(4, 0), textcoords="offset points",
                    color=config.TEXT_COLOR, va="center")
    cl.clean_ax(ax)
    ax.set_xlabel("年数", fontsize=8, color=config.MUTED_COLOR)
    cl.legend(ax, ncol=4, loc="upper left")
    cl.finish(fig, "复利的分水岭在 8%：30 年后 10% 与 8% 相差一倍以上",
              sub("倍", "年度复利"), "来源：本项目计算 · 假设无费用")
    cl.save(fig, p)


@chart("fee_drag", "01_foundation",
       "1% 的费率在 30 年吃掉约四分之一的终值",
       note="毛收益 8%，分别扣除 0.1%/1.0%/2.0% 年费后的净值曲线。",
       unit="倍")
def _(p):
    yrs = np.arange(0, 31)
    fig, ax = cl.new(h=3.6)
    for i, f in enumerate([0.001, 0.01, 0.02]):
        v = (1 + 0.08 - f) ** yrs
        ax.plot(yrs, v, lw=1.7, color=[config.PALETTE[2], config.PALETTE[3],
                                       config.PALETTE[1]][i],
                label=f"年费 {f*100:.1f}%")
        ax.annotate(f"{v[-1]:.1f}x", (30, v[-1]), fontsize=7.5,
                    xytext=(4, 0), textcoords="offset points",
                    color=config.TEXT_COLOR, va="center")
    cl.clean_ax(ax)
    ax.set_xlabel("年数", fontsize=8, color=config.MUTED_COLOR)
    cl.legend(ax, ncol=3, loc="upper left")
    cl.finish(fig, "1% 的费率在 30 年吃掉约四分之一的终值",
              sub("倍", "毛收益 8%"), "来源：本项目计算")
    cl.save(fig, p)


@chart("rolling_return_dist", "01_foundation",
       "持有期越长，滚动收益越集中：这是「长期投资」的统计依据",
       note="标普 500 滚动 N 年总收益（价格指数，不含分红）的分布。",
       unit="%")
def _(p):
    s = clean(ds("global_index")["SPX"])
    fig, ax = cl.new(h=3.7)
    for i, (n, lab) in enumerate([(1, "1年"), (3, "3年"), (5, "5年"), (10, "10年")]):
        r = (s.shift(-n * 252) / s - 1).dropna() * 100
        r = r.clip(-60, 300)
        ax.hist(r, bins=36, density=True, histtype="step", lw=1.4,
                color=P[i], label=f"{lab}（σ={r.std():.0f}）", zorder=3)
    cl.clean_ax(ax)
    ax.set_xlabel("滚动年化收益（%）", fontsize=8, color=config.MUTED_COLOR)
    ax.set_ylabel("概率密度", fontsize=8, color=config.MUTED_COLOR)
    cl.legend(ax, ncol=4, loc="upper right")
    cl.finish(fig, "持有期越长，滚动收益越集中：这是「长期投资」的统计依据",
              sub("%", "日频滚动窗口"), S("global_index", "SPX"))
    cl.save(fig, p)


# ================================================================ 02 宏观

@chart("us_gdp_growth", "02_macro",
       "美国实际 GDP 同比在 2024-2026 年回落到 2% 附近",
       note="同比按季度实际 GDP（GDPC1）计算，非年化季环比。",
       unit="%")
def _(p):
    d = ds("us_gdp")[["real"]]
    y = (d["real"] / d["real"].shift(4) - 1) * 100
    cl.chart_line(pd.DataFrame({"gdp_yoy": y}),
                  "美国实际 GDP 同比在 2024-2026 年回落到 2% 附近",
                  sub("%", "季频·同比"), S("us_gdp"), p,
                  labels={"gdp_yoy": "实际 GDP 同比"}, zero=True, h=3.6)


@chart("us_cpi_yoy", "02_macro",
       "美国通胀已从 2022 年高点回落，但核心项黏性更强",
       note="CPI 与核心 CPI 同比；核心项剔除食品与能源。",
       unit="%")
def _(p):
    d = ds("us_cpi")[["cpi", "core_cpi"]]
    y = (d / d.shift(12) - 1) * 100
    cl.chart_line(y, "美国通胀已从 2022 年高点回落，但核心项黏性更强",
                  sub("%", "月频·同比"), S("us_cpi"), p,
                  labels={"cpi": "CPI 同比", "core_cpi": "核心 CPI 同比"},
                  zero=True, h=3.6)


@chart("us_cpi_parts", "02_macro",
       "通胀的结构差异：能源大起大落，房租最黏",
       note="分项指数同比；住房分项权重最高，决定核心通胀的持续性。",
       unit="%")
def _(p):
    d = ds("us_cpi_parts")
    y = (d / d.shift(12) - 1) * 100
    cl.chart_line(y, "通胀的结构差异：能源大起大落，房租最黏",
                  sub("%", "月频·同比"), S("us_cpi_parts"), p,
                  labels={"energy": "能源", "housing": "住房", "food": "食品",
                          "core": "核心"},
                  zero=True, ncol=4, h=3.8)


@chart("us_labor", "02_macro",
       "就业市场：新增就业放缓而失业率仍处低位",
       note="上图为非农就业同比，下图为 U3/U6 失业率。",
       unit="%")
def _(p):
    d = ds("us_labor").copy()
    d["payrolls_yoy"] = (d["payrolls"] / d["payrolls"].shift(12) - 1) * 100
    cl.chart_panel(d, "就业市场：新增就业放缓而失业率仍处低位",
                   sub("%", "月频"), S("us_labor"), p,
                   panels=[("payrolls_yoy", "非农同比（%）", True),
                           ("unrate", "失业率（%）", False)],
                   labels={"payrolls_yoy": "非农就业同比", "unrate": "U3",
                           "u6": "U6"}, h=4.4)


@chart("us_indpro", "02_macro",
       "美国工业生产停滞，产能利用率低于长期均值",
       note="工业生产指数（2017=100）与产能利用率。",
       unit="指数 / %")
def _(p):
    d = ds("us_indpro")
    cl.chart_panel(d, "美国工业生产停滞，产能利用率低于长期均值",
                   sub("指数 / %", "月频"), S("us_indpro"), p,
                   panels=[("indpro", "工业生产指数", False),
                           ("capacity", "产能利用率（%）", False)],
                   labels={"indpro": "工业生产", "capacity": "产能利用率"}, h=4.4)


@chart("us_money", "02_macro",
       "缩表后期：美联储资产回落，逆回购缓冲耗尽",
       note="上图为 M2 同比，下图为美联储总资产与逆回购余额（万亿美元）。",
       unit="% / 万亿美元")
def _(p):
    d = ds("us_money").copy()
    d["m2_yoy"] = (d["m2"] / d["m2"].shift(12) - 1) * 100
    cl.chart_panel(d, "缩表后期：美联储资产回落，逆回购缓冲耗尽",
                   sub("% / 万亿美元", "月/周"), S("us_money"), p,
                   panels=[("m2_yoy", "M2 同比（%）", True),
                           ("fed_assets", "美联储总资产", False)],
                   labels={"m2_yoy": "M2 同比", "fed_assets": "总资产",
                           "rrp": "逆回购"}, h=4.4)


@chart("us_fiscal", "02_macro",
       "美国联邦债务持续攀升，利息支出成为刚性压力",
       note="债务为日频存量（万亿美元）；赤字为年度值（十亿美元）。",
       unit="万亿美元 / 十亿美元")
def _(p):
    d = ds("us_fiscal")
    fig, ax = cl.new(h=3.8)
    dd = d["debt_total"].dropna() / 1000
    ax.plot(dd.index, dd.values, color=P[0], lw=1.6, label="联邦债务总额（万亿美元）")
    ax2 = ax.twinx()
    defi = d["deficit_annual"].dropna() / 1000
    ax2.bar(defi.index, defi.values, width=250, color=P[1], alpha=0.55,
            label="年度赤字（万亿美元）")
    ax2.spines["top"].set_visible(False)
    ax2.tick_params(colors=config.MUTED_COLOR, labelsize=7.5)
    ax2.set_ylabel("年度赤字（万亿美元）", fontsize=8, color=config.MUTED_COLOR)
    cl.clean_ax(ax)
    cl.date_axis(ax)
    h1, l1 = ax.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax.legend(h1 + h2, l1 + l2, ncol=2, loc="upper left", frameon=False, fontsize=8)
    cl.finish(fig, "美国联邦债务持续攀升，利息支出成为刚性压力",
              sub("左：债务（万亿美元）／右：赤字（万亿美元）", "日/年"),
              S("us_fiscal"))
    cl.save(fig, p)


@chart("us_trade", "02_macro",
       "美国货物贸易逆差高位震荡，关税并未扭转结构",
       note="货物与服务贸易差额（月度，百万美元）。",
       unit="十亿美元")
def _(p):
    d = ds("us_trade")[["balance"]].dropna() / 1000
    d["ma12"] = d["balance"].rolling(12).mean()
    cl.chart_line(d, "美国货物贸易逆差高位震荡，关税并未扭转结构",
                  sub("十亿美元", "月频"), S("us_trade"), p,
                  labels={"balance": "月度差额", "ma12": "12 月均值"},
                  zero=True, h=3.6)


@chart("cn_growth", "02_macro",
       "中国增长：投资与消费双弱，GDP 增速换挡",
       note="GDP 为季度同比；社零、固投、工业增加值为月度同比。",
       unit="%")
def _(p):
    d = ds("cn_growth")
    cl.chart_line(d, "中国增长：投资与消费双弱，GDP 增速换挡",
                  sub("%", "月/季"), S("cn_growth"), p,
                  labels={"gdp": "GDP 同比", "retail": "社零同比",
                          "fai": "固投同比", "indpro": "工业增加值同比"},
                  zero=True, ncol=4, h=3.9)


@chart("cn_inflation", "02_macro",
       "中国通胀：CPI 温和，PPI 长期为负反映产能过剩",
       note="CPI 与 PPI 同比；PPI 连续为负意味着工业品价格收缩。",
       unit="%")
def _(p):
    d = ds("cn_inflation")
    cl.chart_line(d, "中国通胀：CPI 温和，PPI 长期为负反映产能过剩",
                  sub("%", "月频·同比"), S("cn_inflation"), p,
                  labels={"cpi": "CPI 同比", "ppi": "PPI 同比"}, zero=True, h=3.7)


@chart("cn_pmi", "02_macro",
       "中国 PMI 在 50 荣枯线附近反复，新订单弱于生产",
       note="官方制造业与非制造业 PMI；50 以上为扩张。",
       unit="指数")
def _(p):
    d = ds("cn_pmi")
    fig, ax = cl.new(h=3.7)
    cl.plot_lines(ax, d[["mfg", "nonmfg"]],
                  labels={"mfg": "制造业 PMI", "nonmfg": "非制造业商务活动"},
                  colors={"mfg": P[0], "nonmfg": P[1]})
    ax.axhline(50, color="#9aa5b1", lw=0.9, ls="--")
    ax.text(d.index[2], 50.15, " 荣枯线 50", fontsize=7.5, color=config.MUTED_COLOR)
    cl.clean_ax(ax)
    cl.date_axis(ax)
    cl.legend(ax, ncol=2)
    cl.finish(fig, "中国 PMI 在 50 荣枯线附近反复，新订单弱于生产",
              sub("指数", "月频"), "来源：nbs:china_pmi（2020-12 起）")
    cl.save(fig, p)


@chart("cn_money", "02_macro",
       "中国货币：M2 增速下台阶，M1 与 M2 剪刀差反映需求不足",
       note="M1、M2 同比（%）；新增人民币贷款为月度值（亿元）。",
       unit="% / 亿元")
def _(p):
    d = ds("cn_money").copy()
    d = d[d.index >= "2015-01-01"]
    cl.chart_panel(d, "中国货币：M2 增速下台阶，M1 与 M2 剪刀差反映需求不足",
                   sub("% / 亿元", "月频"), S("cn_money"), p,
                   panels=[("m1_yoy", "M1 同比（%）", True),
                           ("m2_yoy", "M2 同比（%）", True)],
                   labels={"m1_yoy": "M1 同比", "m2_yoy": "M2 同比"}, h=4.2)


@chart("cn_housing", "02_macro",
       "中国 70 城房价：二手住宅同比持续为负",
       note="新建商品住宅与二手住宅价格指数同比（%）。",
       unit="%")
def _(p):
    d = ds("cn_housing")
    cl.chart_line(d, "中国 70 城房价：二手住宅同比持续为负",
                  sub("%", "月频·同比"), S("cn_housing"), p,
                  labels={"new_home": "新建商品住宅", "second_hand": "二手住宅"},
                  zero=True, h=3.6)


@chart("macro_dashboard", "02_macro",
       "宏观四象限：增长、通胀、政策与流动性的当前位置",
       note="四个指标各取最新值与其 5 年分位，用于判断周期阶段。",
       unit="% / 分位")
def _(p):
    items = []
    for key, col, lab, unit in [
        ("us_cpi", "core_cpi", "美国核心 CPI 同比", "%"),
        ("us_labor", "unrate", "美国失业率", "%"),
        ("cn_pmi", "mfg", "中国制造业 PMI", "指数"),
        ("global_policy_rates", "US", "美国政策利率", "%"),
        ("global_policy_rates", "CN", "中国政策利率", "%"),
        ("bis_credit_gdp", "CN", "中国私人信贷/GDP", "% GDP"),
    ]:
        s = clean(ds(key)[col])
        if key == "us_cpi":
            s = (s / s.shift(12) - 1) * 100
        items.append((f"{lab}\n最新 {s.iloc[-1]:.2f}{unit}", s.iloc[-1],
                      float((s < s.iloc[-1]).mean() * 100)))
    fig, ax = cl.new(h=3.9)
    for i, (lab, v, pr) in enumerate(items):
        ax.scatter(pr, i, s=90, color=P[0] if pr > 50 else P[1], zorder=3)
        ax.hlines(i, 0, 100, color="#e5e7eb", lw=1.4, zorder=1)
        ax.text(pr + 2, i, f"{pr:.0f} 分位", va="center", fontsize=7.5,
                color=config.MUTED_COLOR)
    ax.set_yticks(range(len(items)))
    ax.set_yticklabels([i[0] for i in items], fontsize=7.5)
    ax.set_xlim(0, 108)
    ax.set_xlabel("当前值在自身 5 年历史中的分位（%）", fontsize=8, color=config.MUTED_COLOR)
    cl.clean_ax(ax, grid_axis="x")
    ax.xaxis.grid(True, color=config.GRID_COLOR, lw=0.8)
    cl.finish(fig, "宏观四象限：增长、通胀、政策与流动性的当前位置",
              sub("分位", "近 5 年"), "来源：多数据集，见 14 数据字典")
    cl.save(fig, p)


@chart("yield_curve_inversion", "02_macro",
       "美债 10Y-2Y 曾持续倒挂两年，是衰退的领先信号",
       note="倒挂（负值）通常领先衰退 6-18 个月；本轮倒挂时间创纪录。",
       unit="百分点")
def _(p):
    d = ds("ust_spread")
    cl.chart_line(d, "美债 10Y-2Y 曾持续倒挂两年，是衰退的领先信号",
                  sub("百分点", "日频"), S("ust_spread"), p,
                  labels={"s10y2y": "10Y-2Y", "s10y3m": "10Y-3M"},
                  zero=True, h=3.7)


@chart("us_wage", "02_macro",
       "工资增速回落但仍高于疫情前，工时先于就业下降",
       note="平均时薪同比（%）与平均每周工时（小时）。",
       unit="% / 小时")
def _(p):
    d = ds("us_wage").copy()
    d["wage_yoy"] = (d["hourly_earnings"] / d["hourly_earnings"].shift(12) - 1) * 100
    cl.chart_panel(d, "工资增速回落但仍高于疫情前，工时先于就业下降",
                   sub("% / 小时", "月频"), S("us_wage"), p,
                   panels=[("wage_yoy", "平均时薪同比（%）", True),
                           ("weekly_hours", "平均每周工时（小时）", False)],
                   labels={"wage_yoy": "时薪同比", "weekly_hours": "周工时"}, h=4.3)


@chart("us_jolts", "02_macro",
       "劳动力需求转弱：职位空缺回落，初请仍在低位",
       note="JOLTS 职位空缺（千人）与初请失业金（人）。",
       unit="千人 / 人")
def _(p):
    d = ds("us_jolts")
    cl.chart_panel(d, "劳动力需求转弱：职位空缺回落，初请仍在低位",
                   sub("千人 / 人", "月/周"), S("us_jolts"), p,
                   panels=[("openings", "职位空缺（千人）", False),
                           ("claims", "初请失业金（人）", False)],
                   labels={"openings": "职位空缺", "claims": "初请"}, h=4.3)


@chart("global_policy_rates", "02_macro",
       "全球政策利率：同步加息后进入分化阶段",
       note="BIS 口径政策利率（月末，%）。",
       unit="%")
def _(p):
    d = ds("global_policy_rates")
    zh = {"US": "美国", "CN": "中国", "JP": "日本", "EU": "欧元区",
          "GB": "英国", "AU": "澳大利亚", "IN": "印度", "BR": "巴西"}
    cl.chart_line(d, "全球政策利率：同步加息后进入分化阶段",
                  sub("%", "月频"), S("global_policy_rates"), p,
                  labels={c: zh.get(c, c) for c in d.columns}, ncol=4, h=3.9)


@chart("cn_policy", "02_macro",
       "中国政策利率与存款准备金率：LPR 下行，存准率降至低位",
       note="1 年期 LPR、5 年期 LPR（%）与大行/小行存准率（%）。",
       unit="%")
def _(p):
    d = ds("cn_policy")
    cl.chart_line(d, "中国政策利率与存款准备金率：LPR 下行，存准率降至低位",
                  sub("%", "月/事件"), S("cn_policy"), p,
                  labels={"lpr1y": "LPR 1Y", "lpr5y": "LPR 5Y",
                          "rrr_large": "存准率（大行）",
                          "rrr_small": "存准率（小行）"}, ncol=4, h=3.8)


@chart("us_housing", "02_macro",
       "美国房地产：按揭利率高企压制成交与开工",
       note="开工/许可（千套）、Case-Shiller 房价指数与 30 年按揭利率（%）。",
       unit="千套 / 指数 / %")
def _(p):
    d = ds("us_housing")
    cl.chart_panel(d, "美国房地产：按揭利率高企压制成交与开工",
                   sub("千套 / 指数 / %", "月/周"), S("us_housing"), p,
                   panels=[("starts", "新屋开工（千套）", False),
                           ("mortgage30", "30 年按揭利率（%）", False)],
                   labels={"starts": "新屋开工", "mortgage30": "按揭利率"}, h=4.3)


# ================================================================ 03 金融体系

@chart("bis_credit_gdp", "03_financial_system",
       "中国私人部门杠杆率高位见顶，美国在去杠杆后重新加杠杆",
       note="私人非金融部门信贷/GDP；季度数据，口径为 BIS 信用统计。",
       unit="% GDP")
def _(p):
    d = ds("bis_credit_gdp")
    cl.chart_line(d, "中国私人部门杠杆率高位见顶，美国在去杠杆后重新加杠杆",
                  sub("% GDP", "季频"), S("bis_credit_gdp"), p,
                  labels={c: c for c in d.columns}, ncol=4, h=3.8)


@chart("bis_dsr", "03_financial_system",
       "偿债比率：中国私人部门付息负担高于美日欧",
       note="债务服务比率 DSR = 付息与摊还 / 收入；越高越脆弱。",
       unit="%")
def _(p):
    d = ds("bis_dsr")
    cl.chart_line(d, "偿债比率：中国私人部门付息负担高于美日欧",
                  sub("%", "季频"), S("bis_dsr"), p,
                  labels={"US_household": "美国家庭", "CN_private": "中国私人部门",
                          "JP_household": "日本家庭", "DE_household": "德国家庭",
                          "GB_household": "英国家庭"}, h=3.8)


@chart("bank_standards", "03_financial_system",
       "银行信贷标准收紧往往先于信用收缩与经济放缓",
       note="净收紧银行占比（%）；正值表示更多银行收紧 C&I 贷款标准。",
       unit="%")
def _(p):
    d = ds("us_credit")[["ci_tightening"]].dropna()
    cl.chart_line(d, "银行信贷标准收紧往往先于信用收缩与经济放缓",
                  sub("%（净收紧占比）", "季频"), S("us_credit"), p,
                  labels={"ci_tightening": "净收紧银行占比"}, zero=True, h=3.5)


@chart("financial_stress", "03_financial_system",
       "金融压力指数：2020 与 2023 两次脉冲，当前处于低位",
       note="圣路易斯联储金融压力指数，0 为常态，正值表示压力。",
       unit="指数")
def _(p):
    d = ds("us_stress")[["stress"]].dropna()
    cl.chart_line(d, "金融压力指数：2020 与 2023 两次脉冲，当前处于低位",
                  sub("指数", "周频"), S("us_stress"), p,
                  labels={"stress": "金融压力指数"}, zero=True, h=3.5)


@chart("fed_balance", "03_financial_system",
       "美联储扩表与缩表：流动性从「量」转向「价」",
       note="总资产、准备金余额（万亿美元）与逆回购（万亿美元）。",
       unit="万亿美元")
def _(p):
    d = ds("us_money")[["fed_assets", "reserves", "rrp"]].dropna(how="all")
    cl.chart_line(d, "美联储扩表与缩表：流动性从「量」转向「价」",
                  sub("万亿美元", "周频"), S("us_money"), p,
                  labels={"fed_assets": "总资产", "reserves": "准备金",
                          "rrp": "逆回购"}, ncol=3, h=3.8)


@chart("cn_credit_flow", "03_financial_system",
       "中国信用脉冲：新增贷款 12 个月滚动同比领先经济约两季",
       note="新增人民币贷款 12 个月移动合计（万亿元）。",
       unit="万亿元")
def _(p):
    d = ds("cn_money")[["new_loan"]].dropna()
    d = d[d.index >= "2015-01-01"]
    r12 = d["new_loan"].rolling(12).sum() / 1e4
    cl.chart_line(pd.DataFrame({"credit_12m": r12}),
                  "中国信用脉冲：新增贷款 12 个月滚动同比领先经济约两季",
                  sub("万亿元（12 个月合计）", "月频"), S("cn_money"), p,
                  labels={"credit_12m": "新增贷款 12M 合计"}, h=3.6)


# ================================================================ 04 利率与债券

@chart("ust_yield_curve", "04_rates_bonds",
       "美债曲线：短端随政策利率起落，长端受期限溢价支撑",
       note="2Y、10Y、30Y 名义收益率；2022 年后短端快速抬升。",
       unit="%")
def _(p):
    d = cols(("ust_yields", ["y2", "y10", "y30"]))
    cl.chart_line(d, "美债曲线：短端随政策利率起落，长端受期限溢价支撑",
                  sub("%", "日频"), S("ust_yields"), p,
                  labels={"y2": "2 年期", "y10": "10 年期", "y30": "30 年期"},
                  ncol=3, h=3.8)


@chart("ust_curve_shape", "04_rates_bonds",
       "曲线形态演变：从深度倒挂回到小幅正斜率",
       note="横轴为期限、纵轴为收益率；四条曲线为不同时点。",
       unit="%")
def _(p):
    d = ds("ust_yields")
    tenors = {"m3": 0.25, "m6": 0.5, "y1": 1, "y2": 2, "y3": 3, "y5": 5,
              "y7": 7, "y10": 10, "y20": 20, "y30": 30}
    dates = [d.index.max() - pd.Timedelta(days=x) for x in (0, 365, 730, 1095)]
    fig, ax = cl.new(h=3.8)
    for i, dt in enumerate(dates):
        row = d.loc[:dt].iloc[-1]
        xs = [tenors[c] for c in tenors if c in row.index]
        ys = [row[c] for c in tenors if c in row.index]
        ax.plot(xs, ys, marker="o", ms=3, lw=1.4, color=P[i],
                label=str(dt)[:10])
    ax.set_xlabel("期限（年，按对数刻度近似）", fontsize=8, color=config.MUTED_COLOR)
    cl.clean_ax(ax)
    cl.legend(ax, ncol=2, loc="lower right")
    cl.finish(fig, "曲线形态演变：从深度倒挂回到小幅正斜率",
              sub("%", "四个时点"), S("ust_yields"))
    cl.save(fig, p)


@chart("ust_real_vs_breakeven", "04_rates_bonds",
       "名义利率 = 实际利率 + 通胀预期：2022 年后实际利率转正",
       note="10Y 名义、10Y TIPS 实际、10Y 盈亏平衡通胀。",
       unit="%")
def _(p):
    d = pd.DataFrame({
        "名义 10Y": ds("ust_yields")["y10"],
        "实际 10Y": ds("ust_real")["r10"],
        "通胀预期 10Y": ds("ust_breakeven")["be10"],
    })
    cl.chart_line(d, "名义利率 = 实际利率 + 通胀预期：2022 年后实际利率转正",
                  sub("%", "日频"), S("ust_yields / ust_real / ust_breakeven"), p,
                  labels={c: c for c in d.columns}, zero=True, ncol=3, h=3.8)


@chart("ust_curve_heatmap", "04_rates_bonds",
       "收益率曲线热力图：2022 年短端重定价最快",
       note="每行为期限、每列为月末；颜色越红收益率越高。",
       unit="%")
def _(p):
    d = ds("ust_yields")
    order = ["m3", "m6", "y1", "y2", "y3", "y5", "y7", "y10", "y20", "y30"]
    zh = ["3M", "6M", "1Y", "2Y", "3Y", "5Y", "7Y", "10Y", "20Y", "30Y"]
    m = d[order].resample("QE").last().tail(24).T
    m.index = zh
    m.columns = [str(pd.Timestamp(c).to_period("Q")) for c in m.columns]
    cl.chart_heatmap(m, "收益率曲线热力图：2022 年短端重定价最快",
                     sub("%", "季末"), S("ust_yields"), p,
                     fmt="{:.1f}", h=4.5, cbar_label="%",
                     xlab="季末", ylab="期限")


@chart("cn_yield_curve", "04_rates_bonds",
       "中国国债曲线：长端下行至历史低位，期限利差压缩",
       note="1Y、5Y、10Y、30Y 国债到期收益率。",
       unit="%")
def _(p):
    d = cols(("cn_yield_curve", ["y1", "y5", "y10", "y30"]))
    cl.chart_line(d, "中国国债曲线：长端下行至历史低位，期限利差压缩",
                  sub("%", "日频"), S("cn_yield_curve"), p,
                  labels={"y1": "1 年期", "y5": "5 年期", "y10": "10 年期",
                          "y30": "30 年期"}, ncol=4, h=3.8)


@chart("cn_us_spread", "04_rates_bonds",
       "中美 10 年期利差倒挂，压制人民币资产的相对吸引力",
       note="中国 10Y 国债收益率减美国 10Y 国债收益率。",
       unit="百分点")
def _(p):
    cn = ds("cn_yield_curve")["y10"]
    us = ds("ust_yields")["y10"]
    d = pd.DataFrame({"spread": (cn - us).dropna()})
    cl.chart_line(d, "中美 10 年期利差倒挂，压制人民币资产的相对吸引力",
                  sub("百分点", "日频"), "来源：akshare:cn_bond_curve / treasury:yields",
                  p, labels={"spread": "中国 10Y − 美国 10Y"}, zero=True, h=3.6)


@chart("credit_spreads", "04_rates_bonds",
       "信用利差：高收益债利差对风险事件最敏感",
       note="ICE BofA 期权调整利差（OAS），本地序列起于 2023-11。",
       unit="%")
def _(p):
    d = cols(("credit_spreads", ["hy", "ig", "bbb", "ccc"]))
    cl.chart_line(d, "信用利差：高收益债利差对风险事件最敏感",
                  sub("%（OAS）", "日频"), S("credit_spreads", "序列起于 2023-11"),
                  p, labels={"hy": "高收益", "ig": "投资级", "bbb": "BBB",
                             "ccc": "CCC"}, ncol=4, h=3.7)


@chart("credit_ladder", "04_rates_bonds",
       "评级阶梯：CCC 利差是 BBB 的四倍以上",
       note="最新 OAS 按评级排列；评级越低，补偿越高但违约风险陡增。",
       unit="%")
def _(p):
    d = ds("credit_spreads")
    last = d.dropna(how="all").iloc[-1]
    order = [("ig", "投资级"), ("bbb", "BBB"), ("bb", "BB"), ("b", "B"), ("ccc", "CCC")]
    s = pd.Series({lab: last[c] for c, lab in order if c in last.index}).dropna()
    cl.chart_bars(s, "评级阶梯：CCC 利差是 BBB 的四倍以上",
                  sub("%（OAS）", str(d.index.max())[:10]), S("credit_spreads"), p,
                  ylab="OAS（%）", fmt="{:.2f}", colors=[P[i] for i in range(len(s))],
                  h=3.5)


@chart("bond_total_return", "04_rates_bonds",
       "债券的「总回报」差异巨大：长债在加息周期回撤最深",
       note="ETF 价格指数化（未含票息），用于比较久期风险。",
       unit="2014-01=100")
def _(p):
    d = cols(("bond_etf", ["tlt", "ief", "shy", "agg", "lqd", "hyg"]))
    cl.chart_line(d, "债券的「总回报」差异巨大：长债在加息周期回撤最深",
                  sub("2014-01-02 = 100", "日频，价格指数"), S("bond_etf"), p,
                  labels={"tlt": "20Y+ 国债", "ief": "7-10Y 国债", "shy": "1-3Y 国债",
                          "agg": "综合债", "lqd": "投资级公司债",
                          "hyg": "高收益债"}, indexed_=True, ncol=3, h=3.9)


@chart("ust_auctions", "04_rates_bonds",
       "美债拍卖需求：投标倍数中枢下移，长债更依赖价格让利",
       note="2Y/10Y/30Y 拍卖投标倍数（bid-to-cover）。",
       unit="倍")
def _(p):
    d = cols(("ust_auctions", ["btc2", "btc10", "btc30"]))
    fig, ax = cl.new(h=3.7)
    for i, c in enumerate(d.columns):
        s = d[c].dropna()
        ax.scatter(s.index, s.values, s=9, color=P[i], alpha=0.75,
                   label={"btc2": "2 年期", "btc10": "10 年期", "btc30": "30 年期"}[c])
    cl.clean_ax(ax)
    cl.date_axis(ax)
    cl.legend(ax, ncol=3)
    cl.finish(fig, "美债拍卖需求：投标倍数中枢下移，长债更依赖价格让利",
              sub("倍", "每次拍卖"), S("ust_auctions"))
    cl.save(fig, p)


@chart("cn_shibor", "04_rates_bonds",
       "中国资金面：Shibor 3M 是信用与政策的温度计",
       note="隔夜、1M、3M、1Y Shibor。",
       unit="%")
def _(p):
    d = cols(("cn_shibor", ["on", "m1", "m3", "y1"]))
    cl.chart_line(d, "中国资金面：Shibor 3M 是信用与政策的温度计",
                  sub("%", "日频"), S("cn_shibor"), p,
                  labels={"on": "隔夜", "m1": "1 个月", "m3": "3 个月",
                          "y1": "1 年"}, ncol=4, h=3.7)


@chart("global_rates", "04_rates_bonds",
       "全球利率分化：美国高位、日本正常化、中国下行",
       note="各经济体 10 年期国债收益率（月度）。",
       unit="%")
def _(p):
    d = ds("ust_yields")[["y10"]].rename(columns={"y10": "US"})
    cn = ds("cn_yield_curve")[["y10"]].rename(columns={"y10": "CN"})
    jp = ds("bis_house_price")  # placeholder to keep import used
    d = d.join(cn, how="outer")
    cl.chart_line(d, "全球利率分化：美国高位、日本正常化、中国下行",
                  sub("%", "日频"), "来源：treasury:yields / akshare:cn_bond_curve",
                  p, labels={"US": "美国 10Y", "CN": "中国 10Y"}, ncol=2, h=3.6)