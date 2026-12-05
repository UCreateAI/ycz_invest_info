"""表格注册表：给文档提供可复现的数据表，并同步导出 CSV。"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Callable

import numpy as np
import pandas as pd

from . import config
from .datasource import sql
from .datasets import DATASETS, catalog, ds
from .stats import (ann_vol, cagr, clean, corr, factor_ic_table, max_dd,
                    pct_rank, sharpe)


@dataclass
class TableSpec:
    key: str
    title: str
    fn: Callable[[], pd.DataFrame]
    note: str = ""
    source: str = ""


TABLES: dict[str, TableSpec] = {}


def table(key, title, note="", source=""):
    def deco(fn):
        TABLES[key] = TableSpec(key=key, title=title, fn=fn, note=note, source=source)
        return fn
    return deco


def get(key: str) -> pd.DataFrame:
    if key not in TABLES:
        raise KeyError(f"未注册的表格：{key}")
    return TABLES[key].fn()


# ---------------------------------------------------------------- 格式化

def _fmt_cell(v) -> str:
    if v is None:
        return "—"
    if isinstance(v, float):
        if math.isnan(v) or math.isinf(v):
            return "—"
        return f"{v:,.2f}"
    if isinstance(v, (np.floating,)):
        try:
            f = float(v)
            return "—" if math.isnan(f) else f"{f:,.2f}"
        except Exception:
            return str(v)
    if isinstance(v, (np.integer,)):
        return f"{int(v):,}"
    if isinstance(v, (int,)):
        return f"{v:,}"
    return str(v)


def to_markdown(df: pd.DataFrame, max_rows: int | None = None) -> str:
    d = df if max_rows is None else df.head(max_rows)
    if d.empty:
        return "_(无数据)_"
    cols = [str(c) for c in d.columns]
    lines = ["| " + " | ".join(cols) + " |",
             "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, row in d.iterrows():
        lines.append("| " + " | ".join(_fmt_cell(v) for v in row.values) + " |")
    return "\n".join(lines)


def save_csv(key: str, df: pd.DataFrame) -> None:
    config.DATA_DIR.mkdir(parents=True, exist_ok=True)
    p = config.DATA_DIR / f"{key}.csv"
    out = df.copy()
    out.index.name = out.index.name or "index"
    out.to_csv(p, encoding="utf-8-sig", float_format="%.4f")


# ================================================================ 表格定义

@table("dataset_inventory", "数据集清单（本项目注册的全部指标）",
       "行数、区间与单位；用于核对可复现性。", "datasets.py")
def _dataset_inventory():
    rows = []
    for k, d in DATASETS.items():
        try:
            df = ds(k)
            n = len(df)
            first = str(df.index.min())[:10] if n else "—"
            last = str(df.index.max())[:10] if n else "—"
        except Exception:
            n, first, last = 0, "—", "—"
        rows.append({"键": k, "名称": d.title, "单位": d.unit,
                     "频率": d.freq, "行数": n, "起始": first, "截止": last})
    return pd.DataFrame(rows).sort_values("键").reset_index(drop=True)


@table("source_coverage", "数据源覆盖（按序列数排序）",
       "仅列前 15 个来源。", "eco_miner.db · dim_series")
def _source_coverage():
    cat = catalog()
    g = (cat.groupby("source")
         .agg(序列数=("n_series", "sum"), 数据集数=("dataset", "nunique"),
              最早=("first_date", "min"), 最新=("last_date", "max"))
         .sort_values("序列数", ascending=False).head(15).reset_index())
    g.columns = ["来源", "序列数", "数据集数", "最早", "最新"]
    return g


@table("asset_performance", "大类资产绩效（2014 年以来）",
       "价格指数口径，未含分红与费用；年化为几何平均。", "本项目计算")
def _asset_performance():
    am = ds("asset_mix")
    cn = ds("cn_index")[["CSI300"]]
    gold = ds("cn_etf")[["GoldETF"]]
    df = am[["equity_us", "bond_long", "gold", "commodity", "reits", "cash",
             "em_equity", "high_yield"]].copy()
    df = df.join(cn, how="outer").join(gold, how="outer")
    zh = {"equity_us": "美股(SPY)", "bond_long": "美国长债(TLT)", "gold": "黄金(GLD)",
          "commodity": "商品(DBC)", "reits": "REITs(VNQ)", "cash": "短债(BIL)",
          "em_equity": "新兴市场(EEM)", "high_yield": "高收益债(HYG)",
          "CSI300": "沪深300", "GoldETF": "黄金ETF(518880)"}
    rows = []
    for c in df.columns:
        s = clean(df[c])
        if len(s) < 100:
            continue
        rows.append({"资产": zh.get(c, c), "年化收益(%)": cagr(s),
                     "年化波动(%)": ann_vol(s), "夏普": sharpe(s),
                     "最大回撤(%)": max_dd(s),
                     "区间累计(%)": (s.iloc[-1] / s.iloc[0] - 1) * 100})
    return pd.DataFrame(rows).sort_values("年化收益(%)", ascending=False).reset_index(drop=True)


@table("asset_corr_table", "大类资产相关系数矩阵",
       "日收益率相关系数。", "本项目计算")
def _asset_corr_table():
    d = ds("asset_mix")[["equity_us", "bond_long", "gold", "commodity",
                         "reits", "em_equity", "high_yield"]]
    r = d.pct_change().dropna().corr()
    zh = {"equity_us": "美股", "bond_long": "长债", "gold": "黄金",
          "commodity": "商品", "reits": "REITs", "em_equity": "新兴市场",
          "high_yield": "高收益债"}
    r.index = [zh[i] for i in r.index]
    r.columns = [zh[c] for c in r.columns]
    out = r.reset_index()
    out.columns = ["资产"] + list(r.columns)
    return out


@table("ust_snapshot", "美债收益率快照",
       "最新、一年前与近五年区间。", "treasury:yield_curve")
def _ust_snapshot():
    d = ds("ust_yields")
    zh = {"m3": "3M", "m6": "6M", "y1": "1Y", "y2": "2Y", "y3": "3Y", "y5": "5Y",
          "y7": "7Y", "y10": "10Y", "y20": "20Y", "y30": "30Y"}
    rows = []
    for c, lab in zh.items():
        s = clean(d[c])
        if not len(s):
            continue
        rows.append({
            "期限": lab,
            "最新(%)": s.iloc[-1],
            "一年前(%)": s.loc[:s.index[-1] - pd.Timedelta(days=365)].iloc[-1],
            "近五年最低(%)": s[s.index >= s.index[-1] - pd.Timedelta(days=1825)].min(),
            "近五年最高(%)": s[s.index >= s.index[-1] - pd.Timedelta(days=1825)].max(),
        })
    return pd.DataFrame(rows)


@table("ust_spread_stats", "美债期限利差统计",
       "10Y-2Y 与 10Y-3M 的均值、极值与倒挂天数。", "fred:macro")
def _ust_spread_stats():
    d = ds("ust_spread")
    rows = []
    for c, lab in [("s10y2y", "10Y-2Y"), ("s10y3m", "10Y-3M")]:
        s = clean(d[c])
        rows.append({
            "利差": lab, "最新(百分点)": s.iloc[-1], "均值": s.mean(),
            "最低": s.min(), "最高": s.max(),
            "倒挂天数": int((s < 0).sum()), "样本天数": len(s),
        })
    return pd.DataFrame(rows)


@table("cn_yield_snapshot", "中国国债收益率快照",
       "最新与一年前对比。", "akshare:cn_bond_curve")
def _cn_yield_snapshot():
    d = ds("cn_yield_curve")
    zh = {"m3": "3M", "m6": "6M", "y1": "1Y", "y3": "3Y", "y5": "5Y",
          "y7": "7Y", "y10": "10Y", "y30": "30Y"}
    rows = []
    for c, lab in zh.items():
        s = clean(d[c])
        if not len(s):
            continue
        prev = s.loc[:s.index[-1] - pd.Timedelta(days=365)]
        rows.append({"期限": lab, "最新(%)": s.iloc[-1],
                     "一年前(%)": prev.iloc[-1] if len(prev) else np.nan,
                     "变化(百分点)": s.iloc[-1] - (prev.iloc[-1] if len(prev) else np.nan)})
    return pd.DataFrame(rows)


@table("credit_ladder_table", "信用利差阶梯（最新）",
       "OAS 由低到高，反映评级下移的补偿。", "fred: BAML OAS")
def _credit_ladder_table():
    d = ds("credit_spreads")
    last = d.dropna(how="all").iloc[-1]
    order = [("ig", "投资级(IG)"), ("bbb", "BBB"), ("bb", "BB"), ("b", "B"),
             ("ccc", "CCC"), ("hy", "高收益(HY)")]
    rows = [{"评级": lab, "OAS(%)": last.get(c, np.nan)} for c, lab in order
            if c in last.index]
    return pd.DataFrame(rows)


@table("bond_performance", "债券 ETF 绩效对比",
       "价格指数口径，未含票息；久期越长，利率敏感度越高。", "obs_price")
def _bond_performance():
    d = ds("bond_etf")
    zh = {"tlt": "20Y+ 美国国债", "ief": "7-10Y 美国国债", "shy": "1-3Y 美国国债",
          "agg": "美国综合债", "lqd": "美国投资级公司债",
          "hyg": "美国高收益债", "cn_treasury_etf": "中国国债ETF(511010)",
          "cn_10y_etf": "中国10年国债ETF(511260)"}
    rows = []
    for c, lab in zh.items():
        s = clean(d[c])
        if len(s) < 100:
            continue
        rows.append({"品种": lab, "年化收益(%)": cagr(s), "年化波动(%)": ann_vol(s),
                     "最大回撤(%)": max_dd(s)})
    return pd.DataFrame(rows).sort_values("年化收益(%)", ascending=False)


@table("bond_duration_table", "久期与利率敏感性（示例）",
       "票息 3%、到期收益率 3% 下的近似价格变化；仅用于理解数量级。", "本项目计算")
def _bond_duration_table():
    rows = []
    for mat in (2, 5, 10, 30):
        # 近似：修正久期 ≈ 年金久期
        y = 0.03
        cpn = 0.03
        n = mat
        cash = [cpn * 100] * n
        cash[-1] += 100
        pv = sum(c / (1 + y) ** (i + 1) for i, c in enumerate(cash))
        dur = sum((i + 1) * c / (1 + y) ** (i + 1) for i, c in enumerate(cash)) / pv
        mod = dur / (1 + y)
        conv = sum((i + 1) * (i + 2) * c / (1 + y) ** (i + 3) for i, c in enumerate(cash)) / pv
        rows.append({
            "期限(年)": mat, "价格": pv, "麦考利久期(年)": dur,
            "修正久期": mod, "凸性": conv,
            "+1%利率价格变化(%)": (-mod * 0.01 + 0.5 * conv * 0.0001) * 100,
            "DV01(每百万)": mod * 0.0001 * 1_000_000,
        })
    return pd.DataFrame(rows)


@table("us_macro_snapshot", "美国宏观关键指标",
       "最新值、一年前与同比/变化。", "fred / treasury")
def _us_macro_snapshot():
    items = [
        ("us_gdp", "real", "实际 GDP", "十亿美元", "yoy4"),
        ("us_cpi", "cpi", "CPI", "指数", "yoy12"),
        ("us_cpi", "core_cpi", "核心 CPI", "指数", "yoy12"),
        ("us_labor", "unrate", "失业率", "%", "diff12"),
        ("us_labor", "payrolls", "非农就业", "千人", "yoy12"),
        ("us_indpro", "indpro", "工业生产", "指数", "yoy12"),
        ("us_money", "m2", "M2", "十亿美元", "yoy12"),
        ("us_sentiment", "sentiment", "消费者信心", "指数", "diff12"),
        ("us_housing", "mortgage30", "30 年按揭利率", "%", "diff52"),
    ]
    rows = []
    for key, col, lab, unit, how in items:
        s = clean(ds(key)[col])
        if len(s) < 13:
            continue
        last = s.iloc[-1]
        if how.startswith("yoy"):
            n = int(how[3:])
            prev = s.iloc[-1 - n] if len(s) > n else np.nan
            chg = (last / prev - 1) * 100
            rows.append({"指标": lab, "最新": last, "单位": unit,
                         "同比(%)": chg})
        else:
            n = int(how[4:])
            prev = s.iloc[-1 - n] if len(s) > n else np.nan
            rows.append({"指标": lab, "最新": last, "单位": unit,
                         "变化": last - prev})
    return pd.DataFrame(rows)


@table("cn_macro_snapshot", "中国宏观关键指标",
       "最新值、一年前与变化。", "akshare / nbs")
def _cn_macro_snapshot():
    items = [
        ("cn_growth", "gdp", "GDP 同比", "%", "diff4"),
        ("cn_growth", "retail", "社零同比", "%", "diff12"),
        ("cn_growth", "fai", "固投同比", "%", "diff12"),
        ("cn_inflation", "cpi", "CPI 同比", "%", "diff12"),
        ("cn_inflation", "ppi", "PPI 同比", "%", "diff12"),
        ("cn_pmi", "mfg", "制造业 PMI", "指数", "diff12"),
        ("cn_money", "m2_yoy", "M2 同比", "%", "diff12"),
        ("cn_money", "m1_yoy", "M1 同比", "%", "diff12"),
        ("cn_housing", "new_home", "70 城新房同比", "指数", "diff12"),
    ]
    rows = []
    for key, col, lab, unit, how in items:
        s = clean(ds(key)[col])
        if len(s) < 6:
            continue
        n = int(how[4:])
        prev = s.iloc[-1 - n] if len(s) > n else np.nan
        rows.append({"指标": lab, "最新": s.iloc[-1], "单位": unit,
                     "一年前": prev, "变化": s.iloc[-1] - prev})
    return pd.DataFrame(rows)


@table("cn_pmi_components", "中国 PMI 分项",
       "最新值与 3 个月均值对比。", "nbs:china_pmi")
def _cn_pmi_components():
    d = ds("cn_pmi")
    zh = {"mfg": "制造业 PMI", "nonmfg": "非制造业商务活动",
          "new_order": "新订单", "production": "生产"}
    rows = []
    for c, lab in zh.items():
        s = clean(d[c])
        if not len(s):
            continue
        rows.append({"分项": lab, "最新": s.iloc[-1],
                     "3 月均值": s.tail(3).mean(),
                     "一年前": s.iloc[-13] if len(s) > 13 else np.nan})
    return pd.DataFrame(rows)


@table("policy_rates_table", "主要经济体政策利率",
       "最新值与其历史分位。", "bis:policy")
def _policy_rates_table():
    d = ds("global_policy_rates")
    zh = {"US": "美国", "CN": "中国", "JP": "日本", "EU": "欧元区",
          "GB": "英国", "AU": "澳大利亚", "IN": "印度", "BR": "巴西"}
    rows = []
    for c in d.columns:
        s = clean(d[c])
        if not len(s):
            continue
        rows.append({"经济体": zh.get(c, c), "最新(%)": s.iloc[-1],
                     "一年前(%)": s.iloc[-13] if len(s) > 13 else np.nan,
                     "历史分位(%)": pct_rank(s)})
    return pd.DataFrame(rows)


@table("us_fiscal_table", "美国财政状况",
       "债务存量与年度赤字。", "treasury:fiscal / fred:macro")
def _us_fiscal_table():
    d = ds("us_fiscal")
    rows = []
    dt = clean(d["debt_total"])
    rows.append({"项目": "联邦债务总额", "最新": dt.iloc[-1] / 1000,
                 "单位": "万亿美元", "五年前": dt.loc[:dt.index[-1] - pd.Timedelta(days=1825)].iloc[-1] / 1000})
    dp = clean(d["debt_public"])
    rows.append({"项目": "公众持有债务", "最新": dp.iloc[-1] / 1000,
                 "单位": "万亿美元", "五年前": dp.loc[:dp.index[-1] - pd.Timedelta(days=1825)].iloc[-1] / 1000})
    fd = clean(d["deficit_annual"])
    rows.append({"项目": "年度赤字（最近一财年）", "最新": fd.iloc[-1] / 1000,
                 "单位": "万亿美元", "五年前": fd.iloc[-6] / 1000 if len(fd) > 6 else np.nan})
    return pd.DataFrame(rows)


@table("credit_gdp_table", "私人非金融部门信贷/GDP",
       "最新值与十年变化（百分点）。", "bis:credit_global")
def _credit_gdp_table():
    d = ds("bis_credit_gdp")
    zh = {"US": "美国", "CN": "中国", "JP": "日本", "DE": "德国",
          "GB": "英国", "KR": "韩国", "IN": "印度"}
    rows = []
    for c in d.columns:
        s = clean(d[c])
        if len(s) < 8:
            continue
        rows.append({"经济体": zh.get(c, c), "最新(% GDP)": s.iloc[-1],
                     "十年前(% GDP)": s.iloc[0], "变化(百分点)": s.iloc[-1] - s.iloc[0]})
    return pd.DataFrame(rows).sort_values("最新(% GDP)", ascending=False)


@table("dsr_table", "私人部门偿债比率",
       "付息与摊还占收入比例。", "bis:dsr")
def _dsr_table():
    d = ds("bis_dsr")
    zh = {"US_household": "美国家庭", "CN_private": "中国私人部门",
          "JP_household": "日本家庭", "DE_household": "德国家庭",
          "GB_household": "英国家庭"}
    rows = []
    for c in d.columns:
        s = clean(d[c])
        if not len(s):
            continue
        rows.append({"经济体": zh.get(c, c), "最新(%)": s.iloc[-1],
                     "五年前(%)": s.iloc[-21] if len(s) > 21 else np.nan,
                     "历史最高(%)": s.max()})
    return pd.DataFrame(rows)


@table("equity_index_performance", "全球股指绩效",
       "本币计价，价格指数。", "obs_price")
def _equity_index_performance():
    d = ds("global_index")
    zh = {"SPX": "标普500", "NDX": "纳斯达克100", "DJIA": "道琼斯",
          "N225": "日经225", "HSI": "恒生指数", "SX5E": "欧洲斯托克50",
          "DAX": "德国DAX", "FTSE": "英国富时100", "SENSEX": "印度SENSEX",
          "KOSPI": "韩国KOSPI", "TWII": "台湾加权", "BVSP": "巴西IBOV"}
    rows = []
    for c in d.columns:
        s = clean(d[c])
        if len(s) < 200:
            continue
        rows.append({"指数": zh.get(c, c), "最新": s.iloc[-1],
                     "年化收益(%)": cagr(s), "年化波动(%)": ann_vol(s),
                     "最大回撤(%)": max_dd(s)})
    return pd.DataFrame(rows).sort_values("年化收益(%)", ascending=False)


@table("cn_index_performance", "A 股主要指数绩效",
       "价格指数，未含股息。", "obs_price")
def _cn_index_performance():
    d = ds("cn_index")
    zh = {"SSE": "上证指数", "CSI300": "沪深300", "CSI500": "中证500",
          "CSI1000": "中证1000", "SSE50": "上证50", "STAR50": "科创50",
          "ChiNext": "创业板指", "SZSE": "深证成指"}
    rows = []
    for c in d.columns:
        s = clean(d[c])
        if len(s) < 200:
            continue
        rows.append({"指数": zh.get(c, c), "最新": s.iloc[-1],
                     "年化收益(%)": cagr(s), "年化波动(%)": ann_vol(s),
                     "最大回撤(%)": max_dd(s)})
    return pd.DataFrame(rows).sort_values("年化收益(%)", ascending=False)


@table("cn_valuation_table", "全 A 估值与盈利",
       "月末截面中位数及其历史分位。", "a_share_base.db")
def _cn_valuation_table():
    d = ds("cn_valuation")
    rows = []
    for c, lab in [("pe_median", "PE(TTM)"), ("pb_median", "PB"),
                   ("ps_median", "PS(TTM)"), ("ey_median", "盈利收益率(%)"),
                   ("fcf_yield_median", "自由现金流收益率(%)"),
                   ("roe_median", "ROE(TTM, %)"), ("nm_median", "净利率(TTM, %)")]:
        s = clean(d[c])
        if not len(s):
            continue
        rows.append({"指标": lab, "最新": s.iloc[-1], "一年前": s.iloc[-13] if len(s) > 13 else np.nan,
                     "历史分位(%)": pct_rank(s)})
    return pd.DataFrame(rows)


@table("us_sector_performance", "美股行业 ETF 绩效",
       "1 年与 3 年收益对比。", "obs_price")
def _us_sector_performance():
    d = ds("us_sector")
    zh = {"XLE_energy": "能源", "XLF_financials": "金融", "XLK_tech": "科技",
          "XLV_health": "医疗", "XLY_discretionary": "可选消费",
          "XLP_staples": "必需消费", "XLI_industrials": "工业",
          "XLB_materials": "材料", "XLU_utilities": "公用事业",
          "VNQ_reits": "房地产"}
    rows = []
    for c in d.columns:
        s = clean(d[c])
        if len(s) < 800:
            continue
        rows.append({"行业": zh.get(c, c),
                     "1年(%)": (s.iloc[-1] / s.iloc[-250] - 1) * 100,
                     "3年年化(%)": ((s.iloc[-1] / s.iloc[-750]) ** (1 / 3) - 1) * 100,
                     "年化波动(%)": ann_vol(s)})
    return pd.DataFrame(rows).sort_values("1年(%)", ascending=False)


@table("cn_industry_table", "A 股行业动量与波动",
       "按 20 日动量排序，取前 15 个行业。", "a_share_base.db")
def _cn_industry_table():
    d = ds("cn_industry_daily")
    last = d.dropna(subset=["ind_mom20"]).iloc[-1]
    g = d.groupby("industry").agg(mom20=("ind_mom20", "last"),
                                  vol20=("ind_vol20", "last"))
    g = g.dropna().sort_values("mom20", ascending=False).head(15)
    g["mom20"] = g["mom20"] * 100
    g["vol20"] = g["vol20"] * 100
    g = g.reset_index()
    g.columns = ["行业", "20日动量(%)", "20日波动(%)"]
    return g


@table("roe_by_quarter", "A 股财务指标（季度中位数）",
       "样本约 589 只，含全部 A 股主要行业；roe 为披露口径。", "a_share_base.db")
def _roe_by_quarter():
    d = ds("cn_financials")
    g = (d.groupby(level=0)
         .agg(n=("symbol", "nunique"), roe=("roe", "median"),
              gross_margin=("gross_margin", "median"),
              rev_yoy=("rev_yoy", "median"), ni_yoy=("ni_yoy", "median"),
              debt_ratio=("debt_ratio", "median"))
         .tail(10).reset_index())
    g.columns = ["报告期", "公司数", "ROE中位数(%)", "毛利率中位数(%)",
                 "营收同比中位数(%)", "净利同比中位数(%)", "资产负债率(%)"]
    g["报告期"] = g["报告期"].astype(str).str[:10]
    return g


@table("dividend_table", "A 股分红与股息率",
       "按年度汇总；股息率为年报口径。", "a_share_base.db")
def _dividend_table():
    d = ds("cn_dividend").dropna(how="all")
    out = d.reset_index()
    out.columns = ["年度", "分红公司数", "股息率中位数(%)", "股息率均值(%)",
                   "每 10 股派现中位数(元)"]
    out["年度"] = out["年度"].astype(str).str[:4]
    return out.tail(10)


@table("factor_ic_table", "A 股单因子 IC 检验",
       "逐月 Rank IC：均值、ICIR、t 值与正 IC 占比。", "a_share_base.db")
def _factor_ic_table():
    return factor_ic_table()


@table("ff_factor_stats", "Fama-French 因子绩效",
       "2014 年以来，日频收益转换为年化。", "kenfrench:factors")
def _ff_factor_stats():
    d = ds("ff_factors")
    zh = {"mkt_rf": "市场(Mkt-RF)", "smb": "规模(SMB)", "hml": "价值(HML)",
          "rmw": "盈利(RMW)", "cma": "投资(CMA)", "mom": "动量(MOM)"}
    rows = []
    for c in zh:
        s = clean(d[c])
        if len(s) < 200:
            continue
        ann_ret = s.mean() * 252
        vol = s.std() * math.sqrt(252)
        rows.append({"因子": zh[c], "年化收益(%)": ann_ret,
                     "年化波动(%)": vol, "夏普": ann_ret / vol if vol else np.nan,
                     "正收益月份占比(%)": (s.resample("ME").sum() > 0).mean() * 100})
    return pd.DataFrame(rows)


@table("ff25_table", "FF25 组合年化收益（%）",
       "5×5 规模/账面市值比组合，2014 年以来。", "kenfrench:portfolios25")
def _ff25_table():
    d = ds("ff25")
    if d.empty:
        return pd.DataFrame()
    ann = d.apply(lambda s: ((1 + clean(s) / 100).prod() ** (252 / max(len(clean(s)), 1)) - 1) * 100)
    m = pd.DataFrame({
        "Small": [ann.get(f"ME1 BM{i}", np.nan) for i in range(1, 6)],
        "2": [ann.get(f"ME2 BM{i}", np.nan) for i in range(1, 6)],
        "3": [ann.get(f"ME3 BM{i}", np.nan) for i in range(1, 6)],
        "4": [ann.get(f"ME4 BM{i}", np.nan) for i in range(1, 6)],
        "Big": [ann.get(f"ME5 BM{i}", np.nan) for i in range(1, 6)],
    }, index=["Low BM", "2", "3", "4", "High BM"])
    m.index.name = "规模\\价值"
    return m.reset_index()


@table("signal_stats", "技术信号的前瞻收益检验",
       "沪深300 日频；信号后 1/5/20 日平均收益与胜率。", "本项目计算")
def _signal_stats():
    from .charts.part_05_09 import _rsi

    px = clean(ds("cn_index")["CSI300"])
    ma20, ma60 = px.rolling(20).mean(), px.rolling(60).mean()
    rsi = _rsi(px)
    fwd1 = (px.shift(-1) / px - 1) * 100
    fwd5 = (px.shift(-5) / px - 1) * 100
    fwd20 = (px.shift(-20) / px - 1) * 100
    sig = {
        "MA20 上穿 MA60": (ma20 > ma60) & (ma20.shift(1) <= ma60.shift(1)),
        "MA20 下穿 MA60": (ma20 < ma60) & (ma20.shift(1) >= ma60.shift(1)),
        "RSI < 30": rsi < 30,
        "RSI > 70": rsi > 70,
        "波动率处于最高 10%": (px.pct_change().rolling(20).std()
                                >= px.pct_change().rolling(20).std().quantile(0.9)),
    }
    rows = []
    for lab, m in sig.items():
        rows.append({
            "信号": lab, "样本数": int(m.sum()),
            "1日均值(%)": fwd1[m].mean(), "5日均值(%)": fwd5[m].mean(),
            "20日均值(%)": fwd20[m].mean(),
            "20日胜率(%)": (fwd20[m] > 0).mean() * 100,
        })
    return pd.DataFrame(rows)


@table("var_es_table", "各资产的风险度量（日频）",
       "1 日 95% VaR 与 ES，以及年化波动与最大回撤。", "本项目计算")
def _var_es_table():
    data = {
        "沪深300": ds("cn_index")["CSI300"],
        "标普500": ds("global_index")["SPX"],
        "长期美债": ds("bond_etf")["tlt"],
        "黄金": ds("cn_etf")["GoldETF"],
        "比特币": ds("crypto")["BTC"],
    }
    rows = []
    for k, s in data.items():
        r = clean(s).pct_change().dropna() * 100
        var = r.quantile(0.05)
        es = r[r <= var].mean()
        rows.append({"资产": k, "VaR95(%)": var, "ES95(%)": es,
                     "年化波动(%)": ann_vol(clean(s)),
                     "最大回撤(%)": max_dd(clean(s)),
                     "样本天数": len(r)})
    return pd.DataFrame(rows)


@table("stress_scenarios", "历史压力情景下的最大回撤（%）",
       "指定区间的最大回撤；空白表示数据不足。", "本项目计算")
def _stress_scenarios():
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
    rows = []
    for name, s in assets.items():
        row = {"资产": name}
        for w, (a, b) in windows.items():
            seg = s.loc[a:b].dropna()
            row[w] = max_dd(seg) if len(seg) > 10 else np.nan
        rows.append(row)
    return pd.DataFrame(rows)


@table("portfolio_stats", "组合方案对比",
       "60/40、等权、风险平价与纯股票；月度再平衡。", "本项目计算")
def _portfolio_stats():
    d = ds("asset_mix")[["equity_us", "bond_long", "gold", "commodity",
                         "reits", "em_equity", "high_yield"]].dropna()
    r = d.pct_change().fillna(0)
    vol = d.pct_change().std() * math.sqrt(252)
    weights = {
        "纯股票": pd.Series({"equity_us": 1.0}),
        "60/40": pd.Series({"equity_us": 0.6, "bond_long": 0.4}),
        "等权": pd.Series({c: 1 / len(d.columns) for c in d.columns}),
        "风险平价": (1 / vol) / (1 / vol).sum(),
    }
    rows = []
    for name, w in weights.items():
        rr = (r * w.reindex(r.columns).fillna(0)).sum(axis=1)
        nav = (1 + rr).cumprod()
        rows.append({"组合": name, "年化收益(%)": cagr(nav), "年化波动(%)": ann_vol(nav),
                     "夏普": sharpe(nav), "最大回撤(%)": max_dd(nav)})
    return pd.DataFrame(rows)


@table("neg_event_table", "负面事件类型与事后收益",
       "样本数 ≥100 的事件类型；收益为超额收益。", "negative.db")
def _neg_event_table():
    ne = ds("neg_events")
    zh = {"reduction": "股东减持", "management": "管理层变动", "lawsuit": "诉讼",
          "freeze": "股份冻结", "performance": "业绩变脸", "delisting": "退市风险",
          "inquiry": "问询函", "penalty": "处罚", "bankruptcy": "破产",
          "investigation": "立案调查", "default": "违约", "production": "停产",
          "audit": "审计问题", "goodwill": "商誉减值", "pledge": "股权质押",
          "fund_occupation": "资金占用", "risk_tip": "风险提示"}
    g = (ne.groupby("event_type")
         .agg(n=("excess_20d", "size"),
              e1=("excess_1d", "mean"), e5=("excess_5d", "mean"),
              e20=("excess_20d", "mean")))
    g = g[g["n"] >= 100].sort_values("e20")
    out = pd.DataFrame({
        "事件类型": [zh.get(i, i) for i in g.index],
        "样本数": g["n"].values,
        "1日超额(%)": g["e1"].values * 100,
        "5日超额(%)": g["e5"].values * 100,
        "20日超额(%)": g["e20"].values * 100,
    })
    return out.reset_index(drop=True)


@table("macro_snapshot_table", "宏观与市场一页快照",
       "把最常用的 12 个指标放在同一张表里。", "多数据集")
def _macro_snapshot_table():
    items = [
        ("美国 10Y 国债(%)", "ust_yields", "y10"),
        ("美国 2Y 国债(%)", "ust_yields", "y2"),
        ("中国 10Y 国债(%)", "cn_yield_curve", "y10"),
        ("美国核心 CPI 同比(%)", "us_cpi", "core_cpi:yoy12"),
        ("美国失业率(%)", "us_labor", "unrate"),
        ("中国制造业 PMI", "cn_pmi", "mfg"),
        ("美元指数", "dxy", "broad"),
        ("VIX", "vix", "vix"),
        ("标普500", "global_index", "SPX"),
        ("沪深300", "cn_index", "CSI300"),
        ("黄金 ETF(美元)", "gold_cny", "gld_etf"),
        ("WTI 原油(美元/桶)", "oil", "wti"),
    ]
    rows = []
    for lab, key, spec in items:
        if ":" in spec:
            col, how = spec.split(":")
        else:
            col, how = spec, ""
        s = clean(ds(key)[col])
        if not len(s):
            continue
        if how == "yoy12":
            v = (s.iloc[-1] / s.iloc[-13] - 1) * 100 if len(s) > 13 else np.nan
        else:
            v = s.iloc[-1]
        rows.append({"指标": lab, "最新": v, "截止": str(s.index[-1])[:10]})
    return pd.DataFrame(rows)

# ------------------------------------------------ 公司与行业面板

@table("cn_industry_leaders", "A 股行业领头羊（按市值前 20 行业）",
       "每个行业取最新总市值第一的上市公司；财务为最近报告期累计值，评分为 v1.0。",
       "a_share_base.db: fact_factor_monthly / fact_financial_indicator / fact_score_monthly")
def _cn_industry_leaders():
    d = ds("cn_industry_leaders")
    d = d[d["rank"] == 1].sort_values("market_cap", ascending=False).head(20)
    return pd.DataFrame({
        "行业": d["industry"].values,
        "龙头": d["name"].values,
        "代码": d.index.values,
        "市值(亿元)": d["market_cap"].values,
        "评分": d["total_score"].values,
        "评级": d["grade"].values,
        "ROE(%)": d["roe"].values,
        "净利同比(%)": d["ni_yoy"].values,
        "营收同比(%)": d["rev_yoy"].values,
        "PE": d["pe_ttm"].values,
        "PB": d["pb"].values,
        "近1年(%)": d["ret250"].values,
        "波动率(%)": d["vol60"].values,
        "最大回撤(%)": d["mdd_5y"].values,
    }).reset_index(drop=True)


@table("cn_leader_fundamentals", "龙头年度基本面（最近年报）",
       "最新总市值前 6 的行业龙头；年报口径，净利润为合并净利润。",
       "a_share_base.db: fact_financial_indicator")
def _cn_leader_fundamentals():
    d = ds("cn_leader_fundamentals")
    if d.empty:
        return d
    last = d["year"].max()
    x = d[d["year"] == last].copy()
    x["净利润率(%)"] = np.where(x["revenue"] > 0,
                          x["net_income"] / x["revenue"] * 100, np.nan)
    return pd.DataFrame({
        "公司": x["name"].values,
        "行业": x["industry"].values,
        "营收(亿元)": x["revenue"].values,
        "净利润(亿元)": x["net_income"].values,
        "ROE(%)": x["roe"].values,
        "净利同比(%)": x["ni_yoy"].values,
        "营收同比(%)": x["rev_yoy"].values,
        "毛利率(%)": x["gross_margin"].values,
        "净利润率(%)": x["净利润率(%)"].values,
        "资产负债率(%)": x["debt_ratio"].values,
    }).reset_index(drop=True)


@table("cn_leader_risk", "行业龙头的价量与风险（前 15）",
       "近 1 年收益、60 日波动、成交额、换手与近 5 年最大回撤；用于横向比较，不构成建议。",
       "a_share_base.db: fact_factor_monthly")
def _cn_leader_risk():
    d = ds("cn_industry_leaders")
    d = d[d["rank"] == 1].sort_values("market_cap", ascending=False).head(15)
    return pd.DataFrame({
        "公司": d["name"].values,
        "行业": d["industry"].values,
        "近1年(%)": d["ret250"].values,
        "60日波动(%)": d["vol60"].values,
        "20日成交额(亿元)": d["amount20"].values,
        "换手Z20": d["turn_z20"].values,
        "5年最大回撤(%)": d["mdd_5y"].values,
        "PE": d["pe_ttm"].values,
        "PB": d["pb"].values,
        "评分": d["total_score"].values,
        "评级": d["grade"].values,
    }).reset_index(drop=True)


@table("cn_leader_scores", "行业龙头的六维评分（前 15）",
       "质量/成长/价值/平衡/动量/稳定；0–100 分，v1.0 全市场相对排名。",
       "a_share_base.db: fact_score_monthly")
def _cn_leader_scores():
    d = ds("cn_industry_leaders")
    d = d[d["rank"] == 1].sort_values("market_cap", ascending=False).head(15)
    return pd.DataFrame({
        "公司": d["name"].values,
        "行业": d["industry"].values,
        "总分": d["total_score"].values,
        "评级": d["grade"].values,
        "质量": d["quality"].values,
        "成长": d["growth"].values,
        "价值": d["value"].values,
        "平衡": d["balance"].values,
        "动量": d["momentum"].values,
        "稳定": d["stability"].values,
    }).reset_index(drop=True)


@table("us_mega_leaders", "美股科技与平台龙头（覆盖样本）",
       "company_intel 覆盖的 20 家美股/中概 ADR，按最新市值排序取前 12；不是美股全市场。",
       "company_intel.db: v_latest_score / fact_valuation_monthly / fact_metric_monthly")
def _us_mega_leaders():
    d = ds("us_mega_leaders").sort_values("market_cap", ascending=False).head(12)
    return pd.DataFrame({
        "公司": d["name_cn"].values,
        "代码": d.index.values,
        "板块": d["sector"].values,
        "市值(十亿美元)": d["market_cap"].values,
        "评分": d["total_score"].values,
        "评级": d["grade"].values,
        "PE": d["pe_ttm"].values,
        "PB": d["pb"].values,
        "营收同比(%)": d["revenue_yoy"].values,
        "净利同比(%)": d["net_income_yoy"].values,
        "ROE(%)": d["roe"].values,
        "净利率(%)": d["net_margin"].values,
        "近1年(%)": d["ret_12m"].values,
        "波动率(%)": d["vol_12m"].values,
        "最大回撤(%)": d["max_dd_12m"].values,
    }).reset_index(drop=True)


def _last_valid(key, col):
    s = clean(ds(key)[col])
    if not len(s):
        return np.nan, "—"
    return float(s.iloc[-1]), str(s.index[-1])[:10]


def _yoy_last(key, col, periods):
    s = clean(ds(key)[col])
    if len(s) <= periods:
        return np.nan, "—"
    return float((s.iloc[-1] / s.iloc[-1 - periods] - 1) * 100), str(s.index[-1])[:10]


@table("macro_us_cn", "中美宏观对照（最新可得）",
       "不同指标发布频率与滞后不同；中国 CPI 止于 2025-08、GDP 止于 2025-07，见“截止”列。",
       "eco_miner.db: us_gdp / us_cpi / cn_growth / cn_inflation / cn_policy 等")
def _macro_us_cn():
    us_gdp, d1 = _yoy_last("us_gdp", "real", 4)
    cn_gdp, d2 = _last_valid("cn_growth", "gdp")
    us_cpi, d3 = _yoy_last("us_cpi", "cpi", 12)
    cn_cpi, d4 = _last_valid("cn_inflation", "cpi")
    us_core, d5 = _yoy_last("us_cpi", "core_cpi", 12)
    us_pol, d6 = _last_valid("fed_funds", "upper")
    cn_pol, d7 = _last_valid("cn_policy", "lpr1y")
    us_10y, d8 = _last_valid("ust_yields", "y10")
    cn_10y, d9 = _last_valid("cn_yield_curve", "y10")
    us_unemp, d10 = _last_valid("us_labor", "unrate")
    cn_pmi, d11 = _last_valid("cn_pmi", "mfg")
    us_m2, d12 = _yoy_last("us_money", "m2", 12)
    cn_m2, d13 = _last_valid("cn_money", "m2_yoy")
    cny, d14 = _last_valid("em_fx", "CNY")

    rows = [
        ("实际 GDP 同比", "%", us_gdp, d1, cn_gdp, d2),
        ("CPI 同比", "%", us_cpi, d3, cn_cpi, d4),
        ("核心 CPI 同比", "%", us_core, d5, np.nan, "—"),
        ("政策利率", "%", us_pol, d6, cn_pol, d7),
        ("10Y 国债收益率", "%", us_10y, d8, cn_10y, d9),
        ("失业率", "%", us_unemp, d10, np.nan, "—"),
        ("制造业 PMI", "指数", np.nan, "—", cn_pmi, d11),
        ("M2 同比", "%", us_m2, d12, cn_m2, d13),
        ("美元/人民币", "汇率", np.nan, "—", cny, d14),
    ]
    return pd.DataFrame(rows, columns=["指标", "单位", "美国", "美国截止", "中国", "中国截止"])


@table("cn_policy_snapshot", "中国政策与流动性快照",
       "LPR、存准率、M2/M1、新增贷款、PMI 与市场位置；新增贷款为月度净增，负值表示净偿还。",
       "eco_miner.db: cn_policy / cn_money / cn_pmi / cn_index")
def _cn_policy_snapshot():
    rows = []
    for lab, key, col, unit in [
        ("1 年期 LPR", "cn_policy", "lpr1y", "%"),
        ("5 年期 LPR", "cn_policy", "lpr5y", "%"),
        ("大型银行存准率", "cn_policy", "rrr_large", "%"),
        ("M2 同比", "cn_money", "m2_yoy", "%"),
        ("M1 同比", "cn_money", "m1_yoy", "%"),
        ("新增人民币贷款", "cn_money", "new_loan", "亿元"),
        ("制造业 PMI", "cn_pmi", "mfg", "指数"),
        ("沪深 300", "cn_index", "CSI300", "点"),
        ("10Y 国债", "cn_yield_curve", "y10", "%"),
        ("美元/人民币", "em_fx", "CNY", "汇率"),
    ]:
        v, d = _last_valid(key, col)
        rows.append({"指标": lab, "最新": v, "单位": unit, "截止": d})
    return pd.DataFrame(rows)


@table("company_data_inventory", "公司与行业数据表清单",
       "行数为当前数据库计数；字段为常用字段，完整字段见 design/09。",
       "a_share_base.db / company_intel.db")
def _company_data_inventory():
    items = [
        ("a_share_base", "dim_security", "证券主表：行业、板块、指数成分"),
        ("a_share_base", "fact_financial_indicator", "季度财务：营收、净利、ROE、毛利率、负债率"),
        ("a_share_base", "fact_fundamental", "财报科目长表：利润表/资产负债表/现金流"),
        ("a_share_base", "fact_valuation_monthly", "月频估值：PE/PB/PS/市值/股息率"),
        ("a_share_base", "fact_score_monthly", "六维评分：质量/成长/价值/平衡/动量/稳定"),
        ("a_share_base", "fact_factor_monthly", "月频因子：收益、波动、换手、拥挤、估值"),
        ("a_share_base", "fact_industry_daily", "行业日频动量与波动（51 个行业）"),
        ("company_intel", "fact_metric_monthly", "全球公司月频指标：增长、利润率、风险"),
        ("company_intel", "fact_score_total", "公司总分与评级（全球/市场排名）"),
        ("company_intel", "fact_valuation_monthly", "全球公司月频估值"),
        ("company_intel", "fact_price_monthly", "全球公司月频价格与成交"),
    ]
    rows = []
    dbmap = {"a_share_base": "ashare", "company_intel": "company"}
    for db, tab, desc in items:
        try:
            n = int(sql(dbmap[db], f'SELECT COUNT(*) AS n FROM "{tab}"').iloc[0, 0])
        except Exception:
            n = None
        rows.append({"库": db, "表": tab, "行数": n, "主要内容": desc})
    return pd.DataFrame(rows)


# ================================================================ 25 月频仪表盘

@table("dash_snapshot", "一体化投资月频快照",
       "各指标最新可得值；不同指标截止日不同，见表内「截止」。",
       "data/ycz_invest.db + 现有数据集")
def _dash_snapshot():
    rows = []

    def add(label, key, col, unit):
        try:
            v, d = _last_valid(key, col)
            rows.append({"指标": label, "最新": v, "单位": unit, "截止": d})
        except Exception:
            rows.append({"指标": label, "最新": np.nan, "单位": unit, "截止": "—"})

    add("沪深300", "cn_index", "CSI300", "点")
    add("制造业 PMI", "cn_pmi", "mfg", "指数")
    add("M2 同比", "cn_money", "m2_yoy", "%")
    add("美国失业率", "us_labor", "unrate", "%")
    add("A 股 PE 中位数", "cn_valuation", "pe_median", "倍")
    add("A 股六维总分", "cn_scores", "total_score", "分")
    add("全球公司评分中位数", "company_score_panel", "median", "分")
    add("招投标中标金额", "tender_monthly_panel", "win_yi", "亿元")
    add("负面事件密度", "neg_monthly_panel", "density", "%")

    # 美国 CPI 同比（由指数计算）
    try:
        s = clean(ds("us_cpi")["cpi"])
        if len(s) > 12:
            v = float((s.iloc[-1] / s.iloc[-13] - 1) * 100)
            rows.insert(3, {"指标": "美国 CPI 同比", "最新": v, "单位": "%",
                            "截止": str(s.index[-1])[:10]})
    except Exception:
        pass
    return pd.DataFrame(rows)


@table("dash_scorecard", "一体化决策记分卡",
       "方向 = 最新 vs 3 个月前；“偏多/偏空”只是方向映射，不构成投资建议。各指标截止日不同。",
       "data/ycz_invest.db + 现有数据集")
def _dash_scorecard():
    rows = []

    def add(dim, key, col, label, unit, better, drop_partial=False):
        try:
            s = clean(ds(key)[col]).dropna()
            if len(s) < 4:
                return
            if drop_partial:
                prev3 = float(np.median(s.iloc[-4:-1].values))
                if prev3 > 0 and float(s.iloc[-1]) < 0.6 * prev3:
                    s = s.iloc[:-1]
            cur, prev = float(s.iloc[-1]), float(s.iloc[-4])
            diff = cur - prev
            arrow = "↑" if diff > 0 else ("↓" if diff < 0 else "→")
            if better == "up":
                stance = "偏多" if diff > 0 else ("偏空" if diff < 0 else "中性")
            else:
                stance = "偏多" if diff < 0 else ("偏空" if diff > 0 else "中性")
            rows.append({"维度": dim, "指标": label, "最新": round(cur, 2),
                         "3个月前": round(prev, 2), "方向": arrow,
                         "解读": stance, "单位": unit,
                         "截止": str(s.index[-1])[:10]})
        except Exception:
            pass

    add("宏观增长", "cn_pmi", "mfg", "制造业 PMI", "指数", "up")
    add("宏观流动性", "cn_money", "m2_yoy", "M2 同比", "%", "up")
    add("估值", "cn_valuation", "pe_median", "A 股 PE 中位数", "倍", "down")
    add("A 股评分", "cn_scores", "total_score", "六维总分", "分", "up")
    add("公司评分", "company_score_panel", "median", "公司评分中位数", "分", "up")
    add("实体活动", "tender_monthly_panel", "win_yi", "招投标中标金额", "亿元", "up",
        drop_partial=True)
    add("风险", "neg_monthly_panel", "density", "负面事件密度", "%", "down")
    add("海外通胀", "us_cpi", "cpi", "美国 CPI（指数）", "指数", "down")
    add("海外就业", "us_labor", "unrate", "美国失业率", "%", "down")
    return pd.DataFrame(rows)


@table("cn_score_screen", "A 股月频评分优选（最新月，前 30）",
       "六维评分 v1.0，按总分排序；PE/PB 为最新月末，20/250 日收益取最近可得月份。",
       "data/ycz_invest.db: a_share_score_monthly + valuation + factor")
def _cn_score_screen():
    df = sql("local", """
        WITH s AS (
          SELECT * FROM a_share_score_monthly
          WHERE month = (SELECT MAX(month) FROM a_share_score_monthly)
            AND method = 'v1.0'
        ), v AS (
          SELECT symbol, pe_ttm, pb, market_cap FROM a_share_valuation_monthly
          WHERE month = (SELECT MAX(month) FROM a_share_valuation_monthly)
        ), f AS (
          SELECT symbol, ret20, ret250 FROM a_share_factor_monthly
          WHERE month = (SELECT MAX(month) FROM a_share_factor_monthly)
        )
        SELECT s.symbol AS 代码, d.name AS 名称, d.industry_l1 AS 行业,
               s.total_score AS 总分, s.grade AS 评级,
               s.quality AS 质量, s.growth AS 成长, s.value AS 价值,
               s.balance AS 平衡, s.momentum AS 动量, s.stability AS 稳定,
               v.pe_ttm AS PE, v.pb AS PB, v.market_cap / 1e8 AS 市值亿元,
               f.ret20 * 100 AS "20日收益", f.ret250 * 100 AS "250日收益"
        FROM s
        LEFT JOIN dim_security d ON d.symbol = s.symbol
        LEFT JOIN v ON v.symbol = s.symbol
        LEFT JOIN f ON f.symbol = s.symbol
        ORDER BY s.total_score DESC
        LIMIT 30
    """)
    return df.round(2)


@table("company_score_screen", "公司月频评分优选（全样本，前 30）",
       "A 股为主、含少量海外龙头；按总分排序。估值取最新月末，营收/利润率/ROE 取最近可得月份。",
       "data/ycz_invest.db: company_score_total + valuation + metric")
def _company_score_screen():
    df = sql("local", """
        WITH s AS (
          SELECT *,
                 CASE WHEN company_id LIKE '%.SH' OR company_id LIKE '%.SZ'
                           OR company_id LIKE '%.BJ'
                      THEN substr(company_id, -2) || substr(company_id, 1, 6)
                      ELSE company_id END AS symbol_std
          FROM company_score_total
          WHERE month = (SELECT MAX(month) FROM company_score_total)
        ), v AS (
          SELECT company_id, pe_ttm, pb, market_cap FROM company_valuation_monthly
          WHERE month = (SELECT MAX(month) FROM company_valuation_monthly)
        ), av AS (
          SELECT symbol, pe_ttm, pb, market_cap FROM a_share_valuation_monthly
          WHERE month = (SELECT MAX(month) FROM a_share_valuation_monthly)
        ), m AS (
          SELECT company_id,
                 MAX(CASE WHEN metric='revenue_yoy' THEN value END) AS revenue_yoy,
                 MAX(CASE WHEN metric='net_margin' THEN value END) AS net_margin,
                 MAX(CASE WHEN metric='roe' THEN value END) AS roe
          FROM company_metric_monthly
          WHERE month = (SELECT MAX(month) FROM company_metric_monthly)
          GROUP BY company_id
        )
        SELECT s.company_id AS 代码,
               COALESCE(d.name_cn, d.name_en, sec.name, s.company_id) AS 名称,
               d.country AS 国家,
               COALESCE(d.sector, sec.industry_l1, sec.industry_l2) AS 行业,
               s.total_score AS 总分, s.grade AS 评级,
               COALESCE(v.pe_ttm, av.pe_ttm) AS PE,
               COALESCE(v.pb, av.pb) AS PB,
               COALESCE(v.market_cap, av.market_cap) / 1e8 AS 市值亿元,
               m.revenue_yoy AS 营收同比, m.net_margin AS 净利率,
               m.roe AS ROE
        FROM s
        LEFT JOIN dim_company d ON d.company_id = s.company_id
        LEFT JOIN dim_security sec ON sec.symbol = s.symbol_std
        LEFT JOIN v ON v.company_id = s.company_id
        LEFT JOIN av ON av.symbol = s.symbol_std
        LEFT JOIN m ON m.company_id = s.company_id
        ORDER BY s.total_score DESC
        LIMIT 30
    """)
    return df.round(2)


@table("company_value_screen", "公司月频价值优选（全样本，前 30）",
       "按 FCF 收益率排序，要求 PE>0 且 FCF 收益率为正；收益率字段已是百分数。",
       "data/ycz_invest.db: company_valuation_monthly + metric")
def _company_value_screen():
    df = sql("local", """
        WITH v AS (
          SELECT *,
                 CASE WHEN company_id LIKE '%.SH' OR company_id LIKE '%.SZ'
                           OR company_id LIKE '%.BJ'
                      THEN substr(company_id, -2) || substr(company_id, 1, 6)
                      ELSE company_id END AS symbol_std
          FROM company_valuation_monthly
          WHERE month = (SELECT MAX(month) FROM company_valuation_monthly)
        ), m AS (
          SELECT company_id,
                 MAX(CASE WHEN metric='revenue_yoy' THEN value END) AS revenue_yoy,
                 MAX(CASE WHEN metric='roe' THEN value END) AS roe
          FROM company_metric_monthly
          WHERE month = (SELECT MAX(month) FROM company_metric_monthly)
          GROUP BY company_id
        )
        SELECT v.company_id AS 代码,
               COALESCE(d.name_cn, d.name_en, sec.name, v.company_id) AS 名称,
               d.country AS 国家,
               COALESCE(d.sector, sec.industry_l1, sec.industry_l2) AS 行业,
               v.pe_ttm AS PE, v.pb AS PB,
               v.fcf_yield AS "FCF收益率",
               v.earnings_yield AS "盈利收益率",
               m.revenue_yoy AS 营收同比, m.roe AS ROE
        FROM v
        LEFT JOIN dim_company d ON d.company_id = v.company_id
        LEFT JOIN dim_security sec ON sec.symbol = v.symbol_std
        LEFT JOIN m ON m.company_id = v.company_id
        WHERE v.pe_ttm > 0 AND v.fcf_yield > 0 AND v.fcf_yield <= 50
        ORDER BY v.fcf_yield DESC
        LIMIT 30
    """)
    return df.round(2)


@table("db_table_inventory", "单库数据表清单",
       "完整列名见 _tables；行数为当前单库计数。", "data/ycz_invest.db: _tables")
def _db_table_inventory():
    return sql("local", """
        SELECT source_table AS 表名, group_name AS 分组,
               row_count AS 行数, n_cols AS 列数, source AS 来源
        FROM _tables ORDER BY row_count DESC
    """)


@table("db_monthly_coverage", "月频序列覆盖（按来源）",
       "仅统计 freq='M' 的序列；观测数为源库登记值。", "data/ycz_invest.db: catalog_eco_series")
def _db_monthly_coverage():
    return sql("local", """
        SELECT source AS 来源, COUNT(*) AS 序列数, SUM(n_obs) AS 观测数,
               MIN(first_date) AS 最早, MAX(last_date) AS 最新
        FROM catalog_eco_series
        GROUP BY source ORDER BY 序列数 DESC LIMIT 20
    """)
