"""数据集注册表：文档取数的唯一入口。

约定
----
* 每个数据集返回 ``pd.DataFrame``，``DatetimeIndex`` 名为 ``date``。
* 列名为 ASCII（便于 ``{{stat:key.col.field}}`` 引用），中文标签在图表/表格层给。
* 函数内只做取数与轻量整形，不做统计。
"""
from __future__ import annotations

import warnings
from dataclasses import dataclass, field
from typing import Callable

import numpy as np
import pandas as pd

from .datasource import prices, series_renamed, sql

# ---------------------------------------------------------------- 注册框架


@dataclass
class Dataset:
    key: str
    fn: Callable[[], pd.DataFrame]
    title: str
    unit: str = ""
    source: str = ""
    freq: str = ""
    note: str = ""
    min_obs: int = 20
    _df: pd.DataFrame | None = field(default=None, repr=False)

    def get(self) -> pd.DataFrame:
        if self._df is None:
            df = self.fn()
            if df is None:
                df = pd.DataFrame()
            if len(df) and not isinstance(df.index, pd.DatetimeIndex):
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", UserWarning)
                    try:
                        df.index = pd.to_datetime(df.index)
                    except Exception:
                        pass
            if len(df) and isinstance(df.index, pd.DatetimeIndex) and not df.index.name:
                df.index.name = "date"
            self._df = df.sort_index()
        return self._df


DATASETS: dict[str, Dataset] = {}


def dataset(key, title, unit="", source="", freq="", note="", min_obs=20):
    def deco(fn):
        DATASETS[key] = Dataset(
            key=key, fn=fn, title=title, unit=unit, source=source,
            freq=freq, note=note, min_obs=min_obs,
        )
        return fn
    return deco


def ds(key: str) -> pd.DataFrame:
    if key not in DATASETS:
        raise KeyError(f"未注册的数据集：{key}")
    return DATASETS[key].get()


def meta(key: str) -> Dataset:
    return DATASETS[key]


def _s(pairs, db="eco") -> pd.DataFrame:
    df = series_renamed(pairs, db=db)
    return df.dropna(how="all")


def _p(pairs) -> pd.DataFrame:
    """[(instrument_id, 列名)] → 收盘价宽表（已做拆股近似修复）。"""
    from .datasource import split_adjust

    ids = [p[0] for p in pairs]
    wide = prices(ids)
    out = pd.DataFrame(index=wide.index)
    for iid, name in pairs:
        if iid in wide.columns:
            out[name] = wide[iid]
    out = out.dropna(how="all")
    # 加密货币无拆股概念，且单日波动可能超大，不做跳变修复
    keep = [n for (iid, n) in pairs if not iid.startswith("crypto:")]
    if keep:
        fixed = split_adjust(out[keep])
        out[keep] = fixed
    return out


def _yoy(df: pd.DataFrame, periods: int = 12) -> pd.DataFrame:
    return df.pct_change(periods) * 100


def _diff(df: pd.DataFrame, periods: int = 12) -> pd.DataFrame:
    return df.diff(periods)


# ================================================================ 利率 / 债券

@dataset("ust_yields", "美债关键期限收益率", "%", "treasury:yield_curve", "D",
         note="美国财政部日频国债收益率曲线")
def _ust_yields():
    return _s([
        ("treasury:yields:nominal.3Mo", "m3"),
        ("treasury:yields:nominal.6Mo", "m6"),
        ("treasury:yields:nominal.1Yr", "y1"),
        ("treasury:yields:nominal.2Yr", "y2"),
        ("treasury:yields:nominal.3Yr", "y3"),
        ("treasury:yields:nominal.5Yr", "y5"),
        ("treasury:yields:nominal.7Yr", "y7"),
        ("treasury:yields:nominal.10Yr", "y10"),
        ("treasury:yields:nominal.20Yr", "y20"),
        ("treasury:yields:nominal.30Yr", "y30"),
    ])


@dataset("ust_real", "美债实际收益率（TIPS）", "%", "treasury:yield_curve", "D")
def _ust_real():
    return _s([
        ("treasury:yields:real.5YR", "r5"),
        ("treasury:yields:real.7YR", "r7"),
        ("treasury:yields:real.10YR", "r10"),
        ("treasury:yields:real.20YR", "r20"),
        ("treasury:yields:real.30YR", "r30"),
    ])


@dataset("ust_spread", "美债期限利差", "百分点", "fred:macro:T10Y2Y/T10Y3M", "D")
def _ust_spread():
    return _s([
        ("fred:macro:T10Y2Y", "s10y2y"),
        ("fred:macro:T10Y3M", "s10y3m"),
    ])


@dataset("ust_breakeven", "美债盈亏平衡通胀率", "%", "fred:macro:T5YIE/T10YIE", "D")
def _ust_breakeven():
    return _s([
        ("fred:macro:T5YIE", "be5"),
        ("fred:macro:T10YIE", "be10"),
    ])


@dataset("fed_funds", "联邦基金利率与目标区间", "%", "fred:macro:DFF/DFEDTARU/DFEDTARL", "D")
def _fed_funds():
    return _s([
        ("fred:macro:DFEDTARU", "upper"),
        ("fred:macro:DFEDTARL", "lower"),
        ("fred:macro:DFF", "effr"),
    ])


@dataset("cn_yield_curve", "中国国债收益率曲线", "%", "akshare:cn_bond_curve:govt", "D")
def _cn_yield_curve():
    return _s([
        ("akshare:cn_bond_curve:govt.3m", "m3"),
        ("akshare:cn_bond_curve:govt.6m", "m6"),
        ("akshare:cn_bond_curve:govt.1y", "y1"),
        ("akshare:cn_bond_curve:govt.3y", "y3"),
        ("akshare:cn_bond_curve:govt.5y", "y5"),
        ("akshare:cn_bond_curve:govt.7y", "y7"),
        ("akshare:cn_bond_curve:govt.10y", "y10"),
        ("akshare:cn_bond_curve:govt.30y", "y30"),
    ])


@dataset("cn_yield_aaa", "中国 AAA 中短期票据与银行普通债收益率", "%",
         "akshare:cn_bond_curve:mtn_aaa", "D")
def _cn_yield_aaa():
    return _s([
        ("akshare:cn_bond_curve:mtn_aaa.1y", "aaa1"),
        ("akshare:cn_bond_curve:mtn_aaa.3y", "aaa3"),
        ("akshare:cn_bond_curve:mtn_aaa.5y", "aaa5"),
        ("akshare:cn_bond_curve:mtn_aaa.10y", "aaa10"),
        ("akshare:cn_bond_curve:govt.1y", "gov1"),
        ("akshare:cn_bond_curve:govt.5y", "gov5"),
        ("akshare:cn_bond_curve:govt.10y", "gov10"),
    ])


@dataset("credit_spreads", "美国信用利差（OAS）", "%", "fred:flows:BAML*OAS", "D",
         min_obs=200, note="本地库 OAS 序列起于 2023-11")
def _credit_spreads():
    return _s([
        ("fred:macro:BAMLH0A0HYM2", "hy"),
        ("fred:macro:BAMLC0A0CM", "ig"),
        ("fred:flows:BAMLC0A4CBBB", "bbb"),
        ("fred:flows:BAMLH0A1HYBB", "bb"),
        ("fred:flows:BAMLH0A2HYB", "b"),
        ("fred:flows:BAMLH0A3HYC", "ccc"),
    ])


@dataset("ust_auctions", "美债拍卖投标倍数与得标利率", "倍 / %", "treasury:auctions", "次")
def _ust_auctions():
    return _s([
        ("treasury:auctions:auction.2y.bid_to_cover", "btc2"),
        ("treasury:auctions:auction.10y.bid_to_cover", "btc10"),
        ("treasury:auctions:auction.30y.bid_to_cover", "btc30"),
        ("treasury:auctions:auction.10y.yield", "ay10"),
        ("treasury:auctions:auction.30y.yield", "ay30"),
    ])


@dataset("cn_shibor", "中国 Shibor 各期限利率", "%", "akshare:cn_shibor", "D")
def _cn_shibor():
    return _s([
        ("akshare:cn_shibor:on", "on"),
        ("akshare:cn_shibor:1w", "w1"),
        ("akshare:cn_shibor:1m", "m1"),
        ("akshare:cn_shibor:3m", "m3"),
        ("akshare:cn_shibor:1y", "y1"),
    ])


@dataset("cn_policy", "中国政策利率：LPR 与存准率", "%", "akshare:china_macro:lpr / cn_rrr", "M")
def _cn_policy():
    return _s([
        ("akshare:china_macro:lpr.LPR1Y", "lpr1y"),
        ("akshare:china_macro:lpr.LPR5Y", "lpr5y"),
        ("akshare:cn_rrr:large_bank", "rrr_large"),
        ("akshare:cn_rrr:small_bank", "rrr_small"),
    ])


@dataset("global_policy_rates", "主要经济体政策利率", "%", "bis:policy", "M")
def _global_policy_rates():
    return _s([
        ("bis:policy:US", "US"),
        ("bis:policy:CN", "CN"),
        ("bis:policy:JP", "JP"),
        ("bis:policy:XM", "EU"),
        ("bis:policy:GB", "GB"),
        ("bis:policy:AU", "AU"),
        ("bis:policy:IN", "IN"),
        ("bis:policy:BR", "BR"),
    ])


@dataset("bond_etf", "债券 ETF 价格（未复权）", "美元/元", "obs_price", "D")
def _bond_etf():
    return _p([
        ("us:TLT", "tlt"),
        ("us:IEF", "ief"),
        ("us:SHY", "shy"),
        ("us:AGG", "agg"),
        ("us:LQD", "lqd"),
        ("us:HYG", "hyg"),
        ("cnetf:511010", "cn_treasury_etf"),
        ("cnetf:511260", "cn_10y_etf"),
    ])


# ================================================================ 美国宏观

@dataset("us_gdp", "美国 GDP（实际与名义）", "十亿美元", "fred:macro:GDPC1/GDP", "Q")
def _us_gdp():
    return _s([
        ("fred:macro:GDPC1", "real"),
        ("fred:macro:GDP", "nominal"),
    ])


@dataset("us_cpi", "美国 CPI 与 PCE 物价指数", "指数", "fred:macro:CPI*", "M")
def _us_cpi():
    return _s([
        ("fred:macro:CPIAUCSL", "cpi"),
        ("fred:macro:CPILFESL", "core_cpi"),
        ("fred:macro:PCEPI", "pce"),
        ("fred:macro:PCEPILFE", "core_pce"),
    ])


@dataset("us_cpi_parts", "美国 CPI 主要分项", "指数", "fred:macro:CPI*SL", "M")
def _us_cpi_parts():
    return _s([
        ("fred:macro:CPIENGSL", "energy"),
        ("fred:macro:CPIHOSSL", "housing"),
        ("fred:macro:CPIUFDSL", "food"),
        ("fred:macro:CPILFESL", "core"),
    ])


@dataset("us_labor", "美国就业：非农、失业率与参与率", "千人 / %", "fred:macro:PAYEMS/UNRATE", "M")
def _us_labor():
    return _s([
        ("fred:macro:PAYEMS", "payrolls"),
        ("fred:macro:UNRATE", "unrate"),
        ("fred:macro:U6RATE", "u6"),
        ("fred:macro:CIVPART", "participation"),
    ])


@dataset("us_jolts", "美国劳动力需求：职位空缺与初请失业金", "千人 / 人", "fred:macro:JTSJOL/ICSA", "M/W")
def _us_jolts():
    return _s([
        ("fred:macro:JTSJOL", "openings"),
        ("fred:macro:ICSA", "claims"),
    ])


@dataset("us_wage", "美国工资与工时", "美元 / 小时", "fred:macro:AHETPI/AWHAETP", "M")
def _us_wage():
    return _s([
        ("fred:macro:AHETPI", "hourly_earnings"),
        ("fred:macro:AWHAETP", "weekly_hours"),
    ])


@dataset("us_indpro", "美国工业生产与产能利用率", "指数 / %", "fred:macro:INDPRO/TCU", "M")
def _us_indpro():
    return _s([
        ("fred:macro:INDPRO", "indpro"),
        ("fred:macro:TCU", "capacity"),
    ])


@dataset("us_orders", "美国制造业订单与零售", "百万美元", "fred:macro:AMTMNO/NEWORDER/RSAFS", "M")
def _us_orders():
    return _s([
        ("fred:macro:AMTMNO", "new_orders"),
        ("fred:macro:NEWORDER", "core_capex"),
        ("fred:macro:RSAFS", "retail_sales"),
    ])


@dataset("us_money", "美国货币供应与美联储资产负债表", "十亿美元", "fred:macro:M2SL/WALCL", "M/W")
def _us_money():
    df = _s([
        ("fred:macro:M1SL", "m1"),
        ("fred:macro:M2SL", "m2"),
        ("fred:macro:WALCL", "fed_assets"),
        ("fred:macro:WRESBAL", "reserves"),
        ("fred:macro:RRPONTSYD", "rrp"),
    ])
    for c in ("fed_assets", "reserves"):
        if c in df:
            df[c] = df[c] / 1000.0
    return df


@dataset("us_fiscal", "美国财政：联邦债务与赤字", "十亿美元", "treasury:fiscal / fred:macro", "D/A")
def _us_fiscal():
    df = _s([
        ("treasury:fiscal:debt.total", "debt_total"),
        ("treasury:fiscal:debt.held_public", "debt_public"),
    ])
    extra = _s([
        ("fred:macro:FYFSD", "deficit_annual"),
        ("fred:macro:FYGFDPUN", "debt_public_annual"),
    ])
    return df.join(extra, how="outer")


@dataset("us_trade", "美国贸易收支", "百万美元", "fred:macro:BOPGSTB/IMPGS/EXPGS", "M/Q")
def _us_trade():
    return _s([
        ("fred:macro:BOPGSTB", "balance"),
        ("fred:macro:IMPGS", "imports"),
        ("fred:macro:EXPGS", "exports"),
    ])


@dataset("us_sentiment", "美国消费者信心与通胀预期", "指数 / %", "fred:macro:UMCSENT/MICH", "M")
def _us_sentiment():
    return _s([
        ("fred:macro:UMCSENT", "sentiment"),
        ("fred:macro:MICH", "infl_exp_1y"),
    ])


@dataset("us_housing", "美国房地产：开工、许可、房价与按揭利率", "千套 / 指数 / %",
         "fred:macro:HOUST/PERMIT/CSUSHPINSA/MORTGAGE30US", "M/W")
def _us_housing():
    return _s([
        ("fred:macro:HOUST", "starts"),
        ("fred:macro:PERMIT", "permits"),
        ("fred:macro:CSUSHPINSA", "case_shiller"),
        ("fred:macro:MORTGAGE30US", "mortgage30"),
    ])


@dataset("us_credit", "美国消费信贷与银行信贷标准", "百万美元 / %",
         "fred:macro:TOTALSL / fred:flows:DRTSCILM", "M/Q")
def _us_credit():
    return _s([
        ("fred:macro:TOTALSL", "consumer_credit"),
        ("fred:flows:DRTSCILM", "ci_tightening"),
    ])


@dataset("us_stress", "美国金融压力指数与政策不确定性", "指数",
         "fred:macro:STLFSI4/USEPUINDXD", "W/D")
def _us_stress():
    return _s([
        ("fred:macro:STLFSI4", "stress"),
        ("fred:macro:USEPUINDXD", "epu_us"),
        ("fred:macro:GEPUCURRENT", "epu_global"),
    ])


# ================================================================ 中国宏观

@dataset("cn_growth", "中国增长：GDP、社零、固投与工业增加值", "%",
         "akshare:china_macro / akshare_sense", "M/Q")
def _cn_growth():
    return _s([
        ("akshare:china_macro:gdp_yoy", "gdp"),
        ("akshare:china_macro:retail_sales_yoy", "retail"),
        ("akshare:china_macro:fai_yoy", "fai"),
        ("akshare_sense:china_sense:industrial_value_added.iva_yoy", "indpro"),
    ])


@dataset("cn_inflation", "中国通胀：CPI 与 PPI", "%",
         "akshare:china_macro / nbs:china_ppi_inputs", "M")
def _cn_inflation():
    return _s([
        ("akshare:china_macro:cpi_yoy", "cpi"),
        ("nbs:china_ppi_inputs:cn_ppi_output_all", "ppi"),
    ])


@dataset("cn_pmi", "中国 PMI：制造业与非制造业", "指数", "nbs:china_pmi", "M")
def _cn_pmi():
    return _s([
        ("nbs:china_pmi:cn_mfg_pmi", "mfg"),
        ("nbs:china_pmi:cn_nonmfg_business", "nonmfg"),
        ("nbs:china_pmi:cn_mfg_pmi_new_order", "new_order"),
        ("nbs:china_pmi:cn_mfg_pmi_production", "production"),
    ])


@dataset("cn_money", "中国货币与信用", "% / 亿元",
         "akshare:cn_money_supply / akshare_sense", "M")
def _cn_money():
    return _s([
        ("akshare:cn_money_supply:m2_yoy", "m2_yoy"),
        ("akshare:cn_money_supply:m1_yoy", "m1_yoy"),
        ("akshare_sense:china_sense:credit_flow.new_loan", "new_loan"),
    ])


@dataset("cn_trade", "中国进出口", "% / 亿美元", "akshare:china_macro", "M")
def _cn_trade():
    return _s([
        ("akshare:china_macro:exports_yoy", "exports_yoy"),
        ("akshare:china_macro:imports_yoy", "imports_yoy"),
        ("akshare:china_macro:trade_balance", "balance"),
    ])


@dataset("cn_housing", "中国 70 城房价同比", "指数同比", "akshare_sense:china_sense:housing70", "M")
def _cn_housing():
    return _s([
        ("akshare_sense:china_sense:housing70.new_home_yoy", "new_home"),
        ("akshare_sense:china_sense:housing70.second_hand_yoy", "second_hand"),
    ])


@dataset("cn_confidence", "中国消费者信心与菜篮子价格", "指数", "akshare_sense", "M/D")
def _cn_confidence():
    return _s([
        ("akshare_sense:china_sense:consumer_confidence.confidence_index", "confidence"),
        ("akshare_sense:china_sense:consumer_confidence.expectation_index", "expectation"),
        ("akshare_sense:china_sense:vegetable_basket.index", "veg_basket"),
    ])


# ================================================================ 全球 / 资金流

@dataset("dxy", "美元指数（广义与新兴市场）", "指数", "fred:macro:DTWEX*", "D")
def _dxy():
    return _s([
        ("fred:macro:DTWEXBGS", "broad"),
        ("fred:macro:DTWEXEMEGS", "em"),
        ("fred:macro:DTWEXAFEGS", "afe"),
    ])


@dataset("em_fx", "新兴市场与主要货币兑美元", "汇率", "fred:macro:DEX*", "D")
def _em_fx():
    return _s([
        ("fred:macro:DEXBZUS", "BRL"),
        ("fred:macro:DEXINUS", "INR"),
        ("fred:macro:DEXKOUS", "KRW"),
        ("fred:macro:DEXMXUS", "MXN"),
        ("fred:macro:DEXTAUS", "TWD"),
        ("fred:macro:DEXTHUS", "THB"),
        ("fred:macro:DEXJPUS", "JPY"),
        ("fred:macro:DEXCHUS", "CNY"),
    ])


@dataset("tic", "外国持有美国国债（TIC）", "十亿美元", "treasury:tic:mfh", "M")
def _tic():
    return _s([
        ("treasury:tic:mfh.China_Mainland", "china"),
        ("treasury:tic:mfh.Japan", "japan"),
        ("treasury:tic:mfh.United_Kingdom", "uk"),
        ("treasury:tic:mfh.Belgium", "belgium"),
        ("treasury:tic:mfh.Luxembourg", "lux"),
        ("treasury:tic:mfh.Canada", "canada"),
        ("treasury:tic:mfh.Grand_Total", "total"),
    ])


@dataset("cofer", "全球外汇储备货币构成", "%", "imf:cofer", "Q")
def _cofer():
    return _s([
        ("imf:cofer:cofer.raxgfxarusdrt_pt", "USD"),
        ("imf:cofer:cofer.raxgfxareurort_pt", "EUR"),
        ("imf:cofer:cofer.raxgfxarjpyrt_pt", "JPY"),
        ("imf:cofer:cofer.raxgfxargbprt_pt", "GBP"),
        ("imf:cofer:cofer.raxgfxarcnyrt_pt", "CNY"),
        ("imf:cofer:cofer.raxgfxarocrt_pt", "other"),
    ])


@dataset("gpr_epu", "地缘政治风险与政策不确定性", "指数",
         "policyuncertainty / fred:macro", "M/D")
def _gpr_epu():
    gpr = _s([("policyuncertainty:gpr:gpr", "gpr"),
              ("policyuncertainty:gpr:gprc", "gpr_c")])
    epu = _s([("fred:macro:USEPUINDXD", "epu_us"),
              ("fred:macro:GEPUCURRENT", "epu_global")])
    return gpr.join(epu, how="outer")


@dataset("bis_credit_gdp", "私人非金融部门信贷/GDP", "% of GDP", "bis:credit_global", "Q")
def _bis_credit_gdp():
    return _s([
        ("bis:credit_global:US.P", "US"),
        ("bis:credit_global:CN.P", "CN"),
        ("bis:credit_global:JP.P", "JP"),
        ("bis:credit_global:DE.P", "DE"),
        ("bis:credit_global:GB.P", "GB"),
        ("bis:credit_global:KR.P", "KR"),
        ("bis:credit_global:IN.P", "IN"),
    ])


@dataset("bis_dsr", "私人部门偿债比率（DSR）", "%", "bis:dsr", "Q")
def _bis_dsr():
    return _s([
        ("bis:dsr:US.H", "US_household"),
        ("bis:dsr:CN.P", "CN_private"),
        ("bis:dsr:JP.H", "JP_household"),
        ("bis:dsr:DE.H", "DE_household"),
        ("bis:dsr:GB.H", "GB_household"),
    ])


@dataset("bis_house_price", "实际房价指数同比", "% YoY", "bis:property", "Q")
def _bis_house_price():
    return _s([
        ("bis:property:US.R.yoy", "US"),
        ("bis:property:CN.R.yoy", "CN"),
        ("bis:property:JP.R.yoy", "JP"),
        ("bis:property:DE.R.yoy", "DE"),
        ("bis:property:GB.R.yoy", "GB"),
    ])


# ================================================================ 市场

@dataset("global_index", "全球主要股指（收盘）", "点", "obs_price", "D")
def _global_index():
    return _p([
        ("global:SPX", "SPX"),
        ("global:NDX", "NDX"),
        ("global:DJIA", "DJIA"),
        ("global:N225", "N225"),
        ("global:HSI", "HSI"),
        ("global:SX5E", "SX5E"),
        ("global:GDAXI", "DAX"),
        ("global:FTSE", "FTSE"),
        ("global:SENSEX", "SENSEX"),
        ("global:KS11", "KOSPI"),
        ("global:TWII", "TWII"),
        ("global:BVSP", "BVSP"),
    ])


@dataset("cn_index", "中国 A 股主要指数", "点", "obs_price", "D")
def _cn_index():
    return _p([
        ("cn:sh000001", "SSE"),
        ("cn:sh000300", "CSI300"),
        ("cn:sh000905", "CSI500"),
        ("cn:sh000852", "CSI1000"),
        ("cn:sh000016", "SSE50"),
        ("cn:sh000688", "STAR50"),
        ("cn:sz399006", "ChiNext"),
        ("cn:sz399001", "SZSE"),
    ])


@dataset("us_style", "美股风格指数（ETF）", "美元", "obs_price", "D")
def _us_style():
    return _p([
        ("us:SPY", "SPY"),
        ("us:VTV", "VTV_value"),
        ("us:VUG", "VUG_growth"),
        ("us:IWM", "IWM_small"),
        ("us:QUAL", "QUAL_quality"),
        ("us:MTUM", "MTUM_momentum"),
        ("us:USMV", "USMV_minvol"),
        ("us:SCHD", "SCHD_dividend"),
    ])


@dataset("us_sector", "美股行业 ETF", "美元", "obs_price", "D")
def _us_sector():
    return _p([
        ("us:XLE", "XLE_energy"),
        ("us:XLF", "XLF_financials"),
        ("us:XLK", "XLK_tech"),
        ("us:XLV", "XLV_health"),
        ("us:XLY", "XLY_discretionary"),
        ("us:XLP", "XLP_staples"),
        ("us:XLI", "XLI_industrials"),
        ("us:XLB", "XLB_materials"),
        ("us:XLU", "XLU_utilities"),
        ("us:VNQ", "VNQ_reits"),
    ])


@dataset("asset_mix", "大类资产代表（ETF / 指数）", "美元", "obs_price", "D")
def _asset_mix():
    return _p([
        ("us:SPY", "equity_us"),
        ("us:TLT", "bond_long"),
        ("us:GLD", "gold"),
        ("us:DBC", "commodity"),
        ("us:VNQ", "reits"),
        ("us:BIL", "cash"),
        ("us:EEM", "em_equity"),
        ("us:HYG", "high_yield"),
    ])


@dataset("cn_etf", "中国 ETF（未复权）", "元", "obs_price", "D")
def _cn_etf():
    return _p([
        ("cnetf:510300", "CSI300ETF"),
        ("cnetf:510500", "CSI500ETF"),
        ("cnetf:588000", "STAR50ETF"),
        ("cnetf:159915", "ChiNextETF"),
        ("cnetf:518880", "GoldETF"),
        ("cnetf:511010", "TreasuryETF"),
        ("cnetf:513100", "NasdaqETF"),
        ("cnetf:513500", "SP500ETF"),
        ("cnetf:512480", "SemiETF"),
        ("cnetf:512690", "LiquorETF"),
        ("cnetf:512880", "SecuritiesETF"),
        ("cnetf:512010", "HealthcareETF"),
    ])


@dataset("cn_futures", "中国商品期货连续合约", "元", "obs_price", "D")
def _cn_futures():
    return _p([
        ("cnfut:RB0", "RB_rebar"),
        ("cnfut:CU0", "CU_copper"),
        ("cnfut:AU0", "AU_gold"),
        ("cnfut:AG0", "AG_silver"),
        ("cnfut:M0", "M_soybean_meal"),
        ("cnfut:Y0", "Y_soybean_oil"),
        ("cnfut:P0", "P_palm"),
        ("cnfut:C0", "C_corn"),
        ("cnfut:A0", "A_soybean"),
        ("cnfut:TA0", "TA_PTA"),
        ("cnfut:SC0", "SC_crude"),
        ("cnfut:EC0", "EC_freight"),
    ])


@dataset("crypto", "加密资产（USDT 计价）", "USDT", "obs_price", "D")
def _crypto():
    return _p([
        ("crypto:BTCUSDT", "BTC"),
        ("crypto:ETHUSDT", "ETH"),
        ("crypto:SOLUSDT", "SOL"),
        ("crypto:BNBUSDT", "BNB"),
        ("crypto:XRPUSDT", "XRP"),
    ])


@dataset("oil", "原油价格", "美元/桶", "fred:macro:DCOIL*", "D")
def _oil():
    return _s([
        ("fred:macro:DCOILWTICO", "wti"),
        ("fred:macro:DCOILBRENTEU", "brent"),
    ])


@dataset("metals", "工业金属与铁矿石", "美元/吨", "fred:macro", "M")
def _metals():
    return _s([
        ("fred:macro:PCOPPUSDM", "copper"),
        ("fred:macro:PALUMUSDM", "aluminium"),
        ("fred:macro:PIORECRUSDM", "iron_ore"),
    ])


@dataset("agri", "农产品价格", "美元/吨", "fred:macro", "M")
def _agri():
    return _s([
        ("fred:macro:PWHEAMTUSDM", "wheat"),
        ("fred:macro:PMAIZMTUSDM", "maize"),
        ("fred:macro:PCOFFOTMUSDM", "coffee"),
        ("fred:macro:PSUGAISAUSDM", "sugar"),
    ])


@dataset("crb_bdi", "商品指数与干散货运价", "指数 / 点", "obs_price", "D")
def _crb_bdi():
    return _p([
        ("global:CRB", "CRB"),
        ("global:BDI", "BDI"),
    ])


@dataset("gold_cny", "黄金：国际金价与上海金", "美元/盎司 · 元/克", "obs_price / akshare:cn_gold", "D")
def _gold_cny():
    usd = _p([("us:GLD", "gld_etf")])
    sge = _s([("akshare:cn_gold:gold.Au99.99.close", "sge_cny_g")])
    return usd.join(sge, how="outer")


@dataset("vix", "波动率指数", "指数", "cboe:vol", "D")
def _vix():
    return _s([
        ("cboe:vol:vol.vix", "vix"),
        ("cboe:vol:vol.vix3m", "vix3m"),
        ("cboe:vol:vol.vvix", "vvix"),
        ("cboe:vol:vol.skew", "skew"),
    ])


@dataset("vix_assets", "各资产隐含波动率", "指数", "cboe:vol", "D")
def _vix_assets():
    return _s([
        ("cboe:vol:vol.vix", "spx"),
        ("cboe:vol:vol.vxn", "ndx"),
        ("cboe:vol:vol.rvx", "russell"),
        ("cboe:vol:vol.ovx", "oil"),
        ("cboe:vol:vol.gvz", "gold"),
    ])


@dataset("futures_cn_basis", "中国商品期货基差率", "%", "akshare:cn_futures_basis", "D", min_obs=100,
         note="基差率 = 现货 - 期货 / 现货；仅取主力连续口径的 12 个品种")
def _futures_cn_basis():
    prods = ["rb", "cu", "au", "ag", "m", "y", "p", "c", "a", "ta", "i", "al"]
    ids = [f"akshare:cn_futures_basis:basis.{p}.dom_basis_rate" for p in prods]
    marks = ",".join("?" * len(ids))
    df = sql("eco", f"SELECT series_id, date, value FROM obs_series WHERE series_id IN ({marks})", ids)
    if df.empty:
        return df
    df["k"] = df["series_id"].str.split(":").str[-1].str.split(".").str[1]
    wide = df.pivot_table(index="date", columns="k", values="value", aggfunc="last")
    wide.index = pd.to_datetime(wide.index)
    return wide


@dataset("ff_factors", "Fama-French 五因子与动量", "%", "kenfrench:factors", "D")
def _ff_factors():
    return _s([
        ("kenfrench:factors:ff5.Mkt-RF", "mkt_rf"),
        ("kenfrench:factors:ff5.SMB", "smb"),
        ("kenfrench:factors:ff5.HML", "hml"),
        ("kenfrench:factors:ff5.RMW", "rmw"),
        ("kenfrench:factors:ff5.CMA", "cma"),
        ("kenfrench:factors:mom.Mom", "mom"),
        ("kenfrench:factors:ff5.RF", "rf"),
    ])


@dataset("ff25", "Fama-French 25 个规模/账面市值比组合", "%", "kenfrench:portfolios25", "D")
def _ff25():
    df = sql("eco", """
        SELECT series_id, date, value FROM obs_series
        WHERE series_id LIKE 'kenfrench:portfolios25:%'
    """)
    if df.empty:
        return df
    df["k"] = df["series_id"].str.split(":").str[-1].str.replace("port25.", "", regex=False)
    wide = df.pivot_table(index="date", columns="k", values="value", aggfunc="last")
    wide.index = pd.to_datetime(wide.index)
    return wide


@dataset("ff_industries", "Fama-French 49 行业组合", "%", "kenfrench:industries", "D")
def _ff_industries():
    df = sql("eco", """
        SELECT series_id, date, value FROM obs_series
        WHERE series_id LIKE 'kenfrench:industries:%'
    """)
    if df.empty:
        return df
    df["k"] = df["series_id"].str.split(":").str[-1].str.replace("ind49.", "", regex=False)
    wide = df.pivot_table(index="date", columns="k", values="value", aggfunc="last")
    wide.index = pd.to_datetime(wide.index)
    return wide


# ================================================================ A 股面板

@dataset("market_panel", "A 股市场日频面板", "混合", "nonconsensus.db: obs_market_daily", "D",
         note="涨跌停、换手、两融、北向、PE/PB 分位、恐贪指数")
def _market_panel():
    df = sql("market", "SELECT * FROM obs_market_daily ORDER BY date")
    if df.empty:
        return df
    df["date"] = pd.to_datetime(df["date"])
    return df.set_index("date")


@dataset("cn_valuation", "全 A 估值与盈利（月频聚合）", "倍 / %",
         "a_share_base.db: fact_valuation_monthly", "M",
         note="按月末截面取中位数；ROE_ttm = ttm_net_income / equity")
def _cn_valuation():
    df = sql("ashare", """
        SELECT month, symbol, pe_ttm, pb, ps_ttm, earnings_yield, fcf_yield,
               ttm_net_income, equity, market_cap, ttm_revenue
        FROM fact_valuation_monthly
    """)
    if df.empty:
        return df
    df["month"] = pd.to_datetime(df["month"])
    df["roe_ttm"] = np.where(
        (df["equity"] > 0) & df["ttm_net_income"].notna(),
        df["ttm_net_income"] / df["equity"] * 100, np.nan)
    df["nm_ttm"] = np.where(
        (df["ttm_revenue"] > 0) & df["ttm_net_income"].notna(),
        df["ttm_net_income"] / df["ttm_revenue"] * 100, np.nan)
    pos = df["pe_ttm"].where(df["pe_ttm"] > 0)
    df["pe_ttm"] = pos
    g = df.groupby("month")
    out = pd.DataFrame({
        "pe_median": g["pe_ttm"].median(),
        "pb_median": g["pb"].median(),
        "ps_median": g["ps_ttm"].median(),
        "ey_median": g["earnings_yield"].median() * 100,
        "fcf_yield_median": g["fcf_yield"].median() * 100,
        "roe_median": g["roe_ttm"].median(),
        "nm_median": g["nm_ttm"].median(),
        "n_stocks": g["symbol"].nunique(),
        "mktcap_total": g["market_cap"].sum() / 1e8,
    })
    return out


@dataset("cn_factors", "A 股月频因子面板（原始）", "混合",
         "a_share_base.db: fact_factor_monthly", "M", min_obs=500)
def _cn_factors():
    df = sql("ashare", """
        SELECT symbol, month, price, ret1, ret20, ret60, ret120, ret250,
               vol20, vol60, ivol60, max5_20, skew60, turn_z20, amt_ratio20,
               high52_dist, limitup20, illiq20, listed_days, holder_count_log,
               fund_ratio, qfii_ratio, pe_ttm, pb, ps_ttm, market_cap,
               earnings_yield, fcf_yield, value_score, crowd_pct, flow_z
        FROM fact_factor_monthly
        WHERE symbol LIKE 'SH6%' OR symbol LIKE 'SZ0%'
           OR symbol LIKE 'SZ3%' OR symbol LIKE 'BJ%'
    """)
    if df.empty:
        return df
    df["month"] = pd.to_datetime(df["month"])
    df = df.dropna(subset=["ret20", "ret1"])
    return df.set_index("month")


@dataset("cn_industry_daily", "A 股行业日频动量", "%", "a_share_base.db: fact_industry_daily", "D")
def _cn_industry_daily():
    df = sql("ashare", "SELECT date, industry, ind_mom20, ind_vol20 FROM fact_industry_daily")
    if df.empty:
        return df
    df["date"] = pd.to_datetime(df["date"])
    return df.set_index("date").sort_index()


@dataset("cn_financials", "A 股财务指标（季度样本）", "% / 元",
         "a_share_base.db: fact_financial_indicator", "Q", min_obs=100)
def _cn_financials():
    df = sql("ashare", """
        SELECT report_date, publish_date, symbol, eps, bps, roe, ni_yoy,
               rev_yoy, gross_margin, debt_ratio, net_income, revenue,
               net_asset, total_asset
        FROM fact_financial_indicator
    """)
    if df.empty:
        return df
    df["report_date"] = pd.to_datetime(df["report_date"])
    df["publish_date"] = pd.to_datetime(df["publish_date"], errors="coerce")
    return df.set_index("report_date")


@dataset("cn_scores", "A 股六维评分（月频聚合）", "分", "a_share_base.db: fact_score_monthly", "M")
def _cn_scores():
    df = sql("ashare", """
        SELECT month, quality, growth, value, balance, momentum, stability, total_score
        FROM fact_score_monthly
    """)
    if df.empty:
        return df
    df["month"] = pd.to_datetime(df["month"])
    return df.groupby("month").mean(numeric_only=True)


@dataset("cn_dividend", "A 股分红与股息率（年度聚合）", "% / 元",
         "a_share_base.db: fact_dividend", "A", min_obs=10)
def _cn_dividend():
    df = sql("ashare", """
        SELECT period, symbol, dividend_yield, cash_div_per10, eps
        FROM fact_dividend WHERE period IS NOT NULL
    """)
    if df.empty:
        return df
    df["period"] = pd.to_datetime(df["period"], errors="coerce")
    df = df.dropna(subset=["period"])
    df["year"] = df["period"].dt.year
    g = df.groupby("year")
    out = pd.DataFrame({
        "n_companies": g["symbol"].nunique(),
        "dy_median": g["dividend_yield"].median(),
        "dy_mean": g["dividend_yield"].mean(),
        "cash_per10_median": g["cash_div_per10"].median(),
    })
    out.index = pd.to_datetime(out.index.astype(str) + "-12-31")
    return out


# ------------------------------------------------ 公司与行业领头羊（最新截面）

def _adjust_split(s: pd.Series) -> pd.Series:
    """按月度价格的异常跳变近似修复拆股（月频无法拿到精确拆股日）。"""
    s = s.dropna().astype(float)
    if len(s) < 3:
        return s
    v = s.values.copy()
    for i in range(1, len(v)):
        if v[i - 1] > 0 and v[i] > 0:
            ratio = v[i - 1] / v[i]
            if ratio >= 1.8:
                snap = min((2, 3, 4, 5, 10, 20),
                           key=lambda x: abs(x - ratio))
                if abs(snap - ratio) / snap < 0.35:
                    v[:i] = v[:i] / snap
    return pd.Series(v, index=s.index)


def _mdd_series(s: pd.Series) -> float:
    s = _adjust_split(s)
    if len(s) < 3:
        return np.nan
    return float((s / s.cummax() - 1).min() * 100)


@dataset("cn_industry_leaders", "A 股行业领头羊（最新截面）", "亿元 / 倍 / 分",
         "a_share_base.db: fact_factor_monthly + fact_financial_indicator + fact_score_monthly",
         "M", min_obs=100,
         note="按申万一级行业、最新月末总市值排名取前 3；财务为最近报告期累计值。")
def _cn_industry_leaders():
    df = sql("ashare", """
        WITH f AS (
            SELECT symbol, month, price, market_cap, pe_ttm, pb, ret20, ret250,
                   vol60, turn_z20, amount20
            FROM fact_factor_monthly
            WHERE month = (SELECT MAX(month) FROM fact_factor_monthly)
        ), v AS (
            SELECT symbol, pe_ttm AS pe_v, pb AS pb_v
            FROM fact_valuation_monthly
            WHERE month = (SELECT MAX(month) FROM fact_valuation_monthly)
        ), fi AS (
            SELECT symbol, report_date, roe, ni_yoy, rev_yoy, gross_margin,
                   debt_ratio, net_income, revenue
            FROM fact_financial_indicator
            WHERE report_date = (SELECT MAX(report_date) FROM fact_financial_indicator)
        ), sc AS (
            SELECT symbol, total_score, grade, quality, growth, value, balance,
                   momentum, stability
            FROM fact_score_monthly
            WHERE month = (SELECT MAX(month) FROM fact_score_monthly) AND method = 'v1.0'
        )
        SELECT s.industry_l1 AS industry, s.symbol, s.name, f.month,
               f.price, f.market_cap / 1e8 AS market_cap,
               COALESCE(v.pe_v, f.pe_ttm) AS pe_ttm, COALESCE(v.pb_v, f.pb) AS pb,
               f.ret20 * 100 AS ret20, f.ret250 * 100 AS ret250,
               f.vol60 * 100 AS vol60, f.turn_z20, f.amount20 / 1e8 AS amount20,
               sc.total_score, sc.grade, sc.quality, sc.growth, sc.value,
               sc.balance, sc.momentum, sc.stability,
               fi.report_date, fi.roe, fi.ni_yoy, fi.rev_yoy, fi.gross_margin,
               fi.debt_ratio, fi.net_income / 1e8 AS net_income,
               fi.revenue / 1e8 AS revenue
        FROM f
        JOIN dim_security s ON s.symbol = f.symbol
        LEFT JOIN v ON v.symbol = f.symbol
        LEFT JOIN fi ON fi.symbol = f.symbol
        LEFT JOIN sc ON sc.symbol = f.symbol
        WHERE s.industry_l1 IS NOT NULL AND s.industry_l1 <> ''
          AND f.market_cap > 0
    """)
    if df.empty:
        return df
    df["month"] = pd.to_datetime(df["month"])
    df["rank"] = (df.groupby("industry")["market_cap"]
                  .rank(method="first", ascending=False).astype(int))
    df = df[df["rank"] <= 3].copy()

    hist = sql("ashare", """
        SELECT symbol, month, price FROM fact_factor_monthly WHERE price > 0
    """)
    if not hist.empty:
        hist["month"] = pd.to_datetime(hist["month"])
        hist = hist.sort_values(["symbol", "month"])
        mdd = hist.groupby("symbol")["price"].apply(_mdd_series)
        df = df.merge(mdd.rename("mdd_5y"), left_on="symbol",
                      right_index=True, how="left")
    else:
        df["mdd_5y"] = np.nan
    return df.set_index("symbol").sort_values(
        ["industry", "rank"])


@dataset("cn_industry_summary", "A 股行业基本面与估值汇总（最新）", "亿元 / 倍 / % / 分",
         "a_share_base.db: fact_factor_monthly + fact_financial_indicator + fact_score_monthly",
         "M", min_obs=50,
         note="按申万一级行业聚合；PE/PB 取中位数，亏损占比按最近报告期净利润<0 计。")
def _cn_industry_summary():
    df = sql("ashare", """
        WITH f AS (
            SELECT symbol, market_cap, pe_ttm, pb, ret250
            FROM fact_factor_monthly
            WHERE month = (SELECT MAX(month) FROM fact_factor_monthly)
        ), fi AS (
            SELECT symbol, roe, ni_yoy, net_income
            FROM fact_financial_indicator
            WHERE report_date = (SELECT MAX(report_date) FROM fact_financial_indicator)
        ), sc AS (
            SELECT symbol, total_score FROM fact_score_monthly
            WHERE month = (SELECT MAX(month) FROM fact_score_monthly) AND method = 'v1.0'
        )
        SELECT s.industry_l1 AS industry, f.symbol, f.market_cap / 1e8 AS market_cap,
               f.pe_ttm, f.pb, f.ret250 * 100 AS ret250,
               fi.roe, fi.ni_yoy, fi.net_income, sc.total_score
        FROM f
        JOIN dim_security s ON s.symbol = f.symbol
        LEFT JOIN fi ON fi.symbol = f.symbol
        LEFT JOIN sc ON sc.symbol = f.symbol
        WHERE s.industry_l1 IS NOT NULL AND s.industry_l1 <> ''
    """)
    if df.empty:
        return df
    g = df.groupby("industry")
    out = pd.DataFrame({
        "n": g["symbol"].nunique(),
        "market_cap": g["market_cap"].sum(),
        "pe_median": g["pe_ttm"].median(),
        "pb_median": g["pb"].median(),
        "roe_median": g["roe"].median(),
        "ni_yoy_median": g["ni_yoy"].median(),
        "loss_share": g["net_income"].apply(
            lambda s: float((s < 0).mean() * 100) if s.notna().any() else np.nan),
        "ret250_median": g["ret250"].median(),
        "score_mean": g["total_score"].mean(),
    })
    return out.sort_values("market_cap", ascending=False)


@dataset("cn_leader_fundamentals", "A 股龙头年度基本面（近 6 年）", "亿元 / %",
         "a_share_base.db: fact_financial_indicator", "A", min_obs=20,
         note="取最新总市值前 6 的行业龙头；年报口径，净利润为归母/合并净利润。")
def _cn_leader_fundamentals():
    leaders = ds("cn_industry_leaders")
    sel = (leaders[leaders["rank"] == 1]
           .nlargest(6, "market_cap")[["name", "industry"]])
    symbols = sel.index.tolist()
    if not symbols:
        return pd.DataFrame()
    ph = ",".join("?" * len(symbols))
    df = sql("ashare", f"""
        SELECT symbol, report_date, revenue, net_income, roe, ni_yoy, rev_yoy,
               gross_margin, debt_ratio
        FROM fact_financial_indicator
        WHERE symbol IN ({ph})
          AND substr(report_date, 6, 2) = '12'
          AND substr(report_date, 1, 4) >= '2020'
        ORDER BY report_date
    """, symbols)
    if df.empty:
        return df
    df = df.merge(sel, left_on="symbol", right_index=True, how="left")
    df["report_date"] = pd.to_datetime(df["report_date"])
    df["year"] = df["report_date"].dt.year
    df["revenue"] = df["revenue"] / 1e8
    df["net_income"] = df["net_income"] / 1e8
    return df.set_index("report_date")


@dataset("cn_leader_price", "A 股龙头月度股价（归一化）", "2021-06=100",
         "a_share_base.db: fact_factor_monthly", "M", min_obs=30,
         note="最新总市值前 6 的行业龙头；月末收盘价，按首个有效月归一化。")
def _cn_leader_price():
    leaders = ds("cn_industry_leaders")
    sel = (leaders[leaders["rank"] == 1]
           .nlargest(6, "market_cap")[["name", "industry"]])
    symbols = sel.index.tolist()
    if not symbols:
        return pd.DataFrame()
    ph = ",".join("?" * len(symbols))
    df = sql("ashare", f"""
        SELECT symbol, month, price FROM fact_factor_monthly
        WHERE symbol IN ({ph}) AND price > 0
        ORDER BY month
    """, symbols)
    if df.empty:
        return df
    df["month"] = pd.to_datetime(df["month"])
    wide = df.pivot_table(index="month", columns="symbol", values="price",
                          aggfunc="last")
    wide = wide.rename(columns=sel["name"].to_dict())
    wide = wide.apply(_adjust_split)
    wide = wide.loc[wide.index >= wide.index.max() - pd.DateOffset(years=5)]
    wide = wide.dropna(how="all")
    base = wide.apply(lambda s: s.dropna().iloc[0] if s.notna().any() else np.nan)
    return wide.divide(base, axis=1) * 100


@dataset("us_mega_leaders", "美股科技与平台龙头（最新截面）", "十亿美元 / 倍 / 分",
         "company_intel.db: v_latest_score + fact_valuation_monthly + fact_metric_monthly",
         "M", min_obs=10,
         note="company_intel 覆盖的 20 家美股/中概 ADR 龙头；不是美股全市场。")
def _us_mega_leaders():
    val = sql("company", """
        SELECT company_id, market_cap / 1e9 AS market_cap, pe_ttm, pb
        FROM fact_valuation_monthly
        WHERE month = (SELECT MAX(month) FROM fact_valuation_monthly)
    """)
    score = sql("company", """
        SELECT company_id, total_score, grade, coverage_pct, rank_market, n_market,
               name_cn, name_en, sector
        FROM v_latest_score WHERE market = 'US'
    """)
    met = sql("company", """
        SELECT company_id, month, metric, value FROM fact_metric_monthly
        WHERE month >= '2025-12'
          AND metric IN ('revenue_yoy','net_income_yoy','gross_margin','net_margin',
                         'roe','fcf_margin','ret_12m','vol_12m','max_dd_12m','beta_12m')
    """)
    if val.empty or score.empty:
        return pd.DataFrame()
    met["month"] = pd.to_datetime(met["month"])
    met = met.sort_values("month")
    met_w = (met.groupby(["company_id", "metric"])["value"].last()
             .unstack("metric"))
    df = (score.set_index("company_id")
          .join(val.set_index("company_id"), how="left")
          .join(met_w, how="left"))
    return df.sort_values("market_cap", ascending=False)


@dataset("us_mega_price", "美股龙头月度股价（归一化）", "2021-01=100",
         "company_intel.db: fact_price_monthly", "M", min_obs=30,
         note="最新市值前 6 的美股龙头；月末收盘价，按首个有效月归一化。")
def _us_mega_price():
    lead = ds("us_mega_leaders")
    if lead.empty:
        return pd.DataFrame()
    top = lead.sort_values("market_cap", ascending=False).head(6)
    symbols = top.index.tolist()
    ph = ",".join("?" * len(symbols))
    df = sql("company", f"""
        SELECT company_id, month, close FROM fact_price_monthly
        WHERE company_id IN ({ph}) AND close > 0
        ORDER BY month
    """, symbols)
    if df.empty:
        return df
    df["month"] = pd.to_datetime(df["month"])
    wide = df.pivot_table(index="month", columns="company_id", values="close",
                          aggfunc="last")
    wide = wide.rename(columns=top["name_cn"].to_dict())
    wide = wide.apply(_adjust_split)
    wide = wide.loc[wide.index >= "2021-01-01"]
    wide = wide.dropna(how="all")
    base = wide.apply(lambda s: s.dropna().iloc[0] if s.notna().any() else np.nan)
    return wide.divide(base, axis=1) * 100


@dataset("neg_events", "A 股负面事件与事件后收益", "%", "negative.db: fact_event_return", "事件",
         min_obs=50)
def _neg_events():
    df = sql("negative", """
        SELECT event_type, event_date, ret_1d, ret_5d, ret_20d, excess_1d, excess_5d, excess_20d
        FROM fact_event_return
    """)
    if df.empty:
        return df
    df["event_date"] = pd.to_datetime(df["event_date"], errors="coerce")
    return df.set_index("event_date")


@dataset("neg_events_daily", "负面事件累计异常收益（按事件日对齐）", "%",
         "negative.db: fact_event_return", "事件", min_obs=100)
def _neg_events_daily():
    df = sql("negative", """
        SELECT event_type, event_date, entry_date, ret_1d, ret_5d, ret_20d, excess_5d, excess_20d
        FROM fact_event_return
    """)
    if df.empty:
        return df
    df["event_date"] = pd.to_datetime(df["event_date"], errors="coerce")
    df["entry_date"] = pd.to_datetime(df["entry_date"], errors="coerce")
    return df.set_index("event_date")


@dataset("company_valuation", "全球公司月频估值（中位数）", "倍",
         "company_intel.db: fact_valuation_monthly", "M")
def _company_valuation():
    df = sql("company", """
        SELECT month, company_id, pe_ttm, pb, ps_ttm, ev_ebitda, fcf_yield, market_cap
        FROM fact_valuation_monthly
    """)
    if df.empty:
        return df
    df["month"] = pd.to_datetime(df["month"])
    df["pe_ttm"] = df["pe_ttm"].where(df["pe_ttm"] > 0)
    g = df.groupby("month")
    return pd.DataFrame({
        "pe_median": g["pe_ttm"].median(),
        "pb_median": g["pb"].median(),
        "ev_ebitda_median": g["ev_ebitda"].median(),
        "fcf_yield_median": g["fcf_yield"].median() * 100,
    })


# ================================================================ 元信息辅助

def catalog(db: str = "eco") -> pd.DataFrame:
    """序列目录（按 source/dataset 聚合），用于数据字典章节。"""
    return sql(db, """
        SELECT source, dataset, category, freq, COUNT(*) AS n_series,
               MIN(first_date) AS first_date, MAX(last_date) AS last_date,
               SUM(n_obs) AS n_obs
        FROM dim_series GROUP BY source, dataset, category, freq
    """)


def instrument_catalog(db: str = "eco") -> pd.DataFrame:
    return sql(db, """
        SELECT asset_class, COUNT(*) AS n, MIN(first_date) AS first_date,
               MAX(last_date) AS last_date, SUM(n_obs) AS n_obs
        FROM dim_instrument GROUP BY asset_class ORDER BY n DESC
    """)


# ================================================================ 月频一体化（data/ycz_invest.db）
#
# 这些数据集直接读取本项目自有的单库，覆盖全球公司、招投标与负面事件的月频面板，
# 用于 25 分册的「一体化仪表盘」。宏观与 A 股面板沿用上面的既有数据集。


@dataset("company_score_panel", "公司月频评分面板（A 股为主）", "分",
         "data/ycz_invest.db: company_score_total", "M",
         note="每月全样本评分的分位数；评分是横截面相对分。")
def _company_score_panel():
    df = sql("local", "SELECT month, total_score FROM company_score_total")
    if df.empty:
        return df
    df["month"] = pd.to_datetime(df["month"])
    g = df.groupby("month")["total_score"]
    return pd.DataFrame({
        "n": g.size(),
        "p25": g.quantile(0.25),
        "median": g.median(),
        "p75": g.quantile(0.75),
        "mean": g.mean(),
    })


@dataset("company_fundamental_panel", "公司月频基本面（A 股为主，截面中位数）", "%",
         "data/ycz_invest.db: company_metric_monthly", "M",
         note="逐月对全部公司取中位数，降低极端值影响。")
def _company_fundamental_panel():
    df = sql("local", """
        SELECT month, metric, value FROM company_metric_monthly
        WHERE metric IN ('revenue_yoy','net_income_yoy','roe','net_margin',
                         'gross_margin','debt_to_equity','ret_12m','vol_12m')
    """)
    if df.empty:
        return df
    df["month"] = pd.to_datetime(df["month"])
    return df.pivot_table(index="month", columns="metric", values="value",
                          aggfunc="median")


@dataset("company_valuation_panel", "公司月频估值（A 股为主，截面中位数）", "倍",
         "data/ycz_invest.db: company_valuation_monthly", "M",
         note="PE 仅取正盈利样本；FCF 收益率为中位数。")
def _company_valuation_panel():
    df = sql("local", """
        SELECT month, pe_ttm, pb, ps_ttm, ev_ebitda, fcf_yield
        FROM company_valuation_monthly
    """)
    if df.empty:
        return df
    df["month"] = pd.to_datetime(df["month"])
    df["pe_ttm"] = df["pe_ttm"].where(df["pe_ttm"] > 0)
    g = df.groupby("month")
    return pd.DataFrame({
        "pe_median": g["pe_ttm"].median(),
        "pb_median": g["pb"].median(),
        "ps_median": g["ps_ttm"].median(),
        "ev_ebitda_median": g["ev_ebitda"].median(),
        "fcf_yield_median": g["fcf_yield"].median(),
    })


@dataset("tender_monthly_panel", "招投标月度活动", "条 / 亿元",
         "data/ycz_invest.db: tender_tender_monthly", "M")
def _tender_monthly_panel():
    df = sql("local", """
        SELECT month, SUM(n) AS n, SUM(win_sum) AS win_sum,
               SUM(budget_sum) AS budget_sum, SUM(n_winner) AS n_winner
        FROM tender_tender_monthly GROUP BY month ORDER BY month
    """)
    if df.empty:
        return df
    df["month"] = pd.to_datetime(df["month"] + "-01", errors="coerce")
    df = df.dropna(subset=["month"]).set_index("month")
    df["win_yi"] = df["win_sum"] / 1e8
    df["budget_yi"] = df["budget_sum"] / 1e8
    return df[["n", "win_yi", "budget_yi", "n_winner"]]


@dataset("neg_monthly_panel", "负面事件月度密度", "条 / %",
         "data/ycz_invest.db: negative_industry_month", "M")
def _neg_monthly_panel():
    df = sql("local", """
        SELECT month, SUM(n_neg) AS n_neg, AVG(density) AS density,
               AVG(avg_severity) AS severity
        FROM negative_industry_month GROUP BY month ORDER BY month
    """)
    if df.empty:
        return df
    df["month"] = pd.to_datetime(df["month"] + "-01", errors="coerce")
    df = df.dropna(subset=["month"]).set_index("month")
    df["density"] = df["density"] * 100
    return df