"""全局配置：路径、主题、格式常量。

本模块不含任何业务逻辑，只提供常量与少量工具函数。
"""
from __future__ import annotations

import os
from pathlib import Path

# ---------------------------------------------------------------- 路径

ROOT = Path(__file__).resolve().parent.parent
DESIGN_DIR = ROOT / "design"
CONTENT_DIR = ROOT / "content"
DOCS_DIR = ROOT / "docs"
CHARTS_DIR = ROOT / "charts"
DATA_DIR = ROOT / "data"
SITE_DIR = ROOT / "site"

# 只读数据源（ai_data_miner 维护）
MINER_ROOT = Path(r"F:\ProjectsAI\projects\ycz_ai_platform\ai_invest\ai_data_miner")
WIKI_ROOT = Path(r"F:\ProjectsAI\projects\ycz_ai_platform\ai_invest_wiki")
DB_ECO = MINER_ROOT / "db" / "eco_miner.db"
DB_ASHARE = MINER_ROOT / "db" / "a_share_base.db"
DB_COMPANY = MINER_ROOT / "db" / "company_intel.db"
DB_MARKET = MINER_ROOT / "db" / "nonconsensus.db"
DB_NEGATIVE = MINER_ROOT / "db" / "negative.db"
# 本项目自有的单库（data/ 下 CSV+JSON 的合并副本 + 月频表 + 维度表）
DB_LOCAL = DATA_DIR / "ycz_invest.db"

# ---------------------------------------------------------------- 主题

FONT_CANDIDATES = [
    "Microsoft YaHei",
    "Noto Sans SC",
    "Source Han Sans SC",
    "SimHei",
    "DengXian",
    "SimSun",
]

PALETTE = [
    "#1f77b4",  # 蓝
    "#d65f5f",  # 红
    "#2ca02c",  # 绿
    "#ff9f40",  # 橙
    "#7b6fd0",  # 紫
    "#8c564b",  # 棕
    "#17a2b8",  # 青
    "#7f7f7f",  # 灰
]

ASSET_COLORS = {
    "美股": "#1f77b4",
    "美债": "#2ca02c",
    "A股": "#d65f5f",
    "中债": "#17a2b8",
    "港股": "#7b6fd0",
    "黄金": "#c9a227",
    "原油": "#4b4b4b",
    "美元": "#5b8def",
    "加密": "#f2a900",
    "商品": "#8c564b",
    "现金": "#9aa5b1",
}

GRID_COLOR = "#eeeeee"
SPINE_COLOR = "#d0d0d0"
TEXT_COLOR = "#1f2937"
MUTED_COLOR = "#6b7280"
UP_COLOR = "#d65f5f"    # 中国习惯：红涨
DOWN_COLOR = "#2ca02c"  # 绿跌

FIGSIZE = (7.2, 3.8)
FIGSIZE_TALL = (7.2, 4.6)
FIGSIZE_WIDE = (7.2, 4.2)
DPI = 150

# ---------------------------------------------------------------- 元信息

PROJECT_NAME = "投资资料库"
PROJECT_SUBTITLE = "经济 · 金融 · 资产 · 策略 · 风险 · 组合"

PARTS = [
    ("00_intro", "00 · 导览"),
    ("01_foundation", "01 · 投资学基础"),
    ("02_macro", "02 · 宏观经济"),
    ("03_financial_system", "03 · 金融体系"),
    ("04_rates_bonds", "04 · 利率与债券"),
    ("05_equity", "05 · 股票"),
    ("06_technical", "06 · 技术分析"),
    ("07_quant", "07 · 量化投资"),
    ("08_derivatives", "08 · 衍生品"),
    ("09_commodities_alts", "09 · 商品与另类"),
    ("10_global", "10 · 全球宏观与资金流"),
    ("11_risk", "11 · 风险管理"),
    ("12_portfolio", "12 · 组合管理"),
    ("13_cases", "13 · 案例复盘"),
    ("14_data", "14 · 数据字典"),
    ("15_reference", "15 · 速查"),
    # 专题文库：由 ai_invest_wiki 原样导入，叙事型资料
    ("16_wiki_guide", "16 · 专题文库总览"),
    ("17_quant_wiki", "17 · 量化基金知识库"),
    ("18_fund_life", "18 · 量化基金的一生"),
    ("19_model_ops", "19 · 模型运维"),
    ("20_trading_lab", "20 · 策略与失败档案"),
    ("21_org_wiki", "21 · 金融机构图谱"),
    ("22_people_wiki", "22 · 投资人物志"),
    ("23_history_wiki", "23 · 投资史案例"),
    ("24_future_wiki", "24 · AI 与未来"),
    ("25_monthly_dashboard", "25 · 月频投资仪表盘"),
]

PART_TITLES = dict(PARTS)

PART_DESCS = {
    "16_wiki_guide": "专题文库的读法、来源与数据契约差异。建议先读这一部分，再进入 17–24。",
    "17_quant_wiki": "从全球宏观到策略、组合、评估、AI 组织的量化基金知识体系（101 篇）。",
    "18_fund_life": "一只量化对冲基金从 0 到 10 亿的完整生命周期与运营节奏（23 篇）。",
    "19_model_ops": "实盘模型的选择、监控、归因、停用与复活（14 篇）。",
    "20_trading_lab": "4 年 TOP1000 策略回测画像，以及付出过学费的失败档案（21 篇）。",
    "21_org_wiki": "全球与中国金融机构的商业模式、组织与深度档案（135 篇）。",
    "22_people_wiki": "投资大师、量化先驱、做市商与中国金融人物的可迁移经验（68 篇）。",
    "23_history_wiki": "1602–2026 的四百年投资史、成功/失败案例与共同规律（23 篇）。",
    "24_future_wiki": "AI 原生平台、AI 与就业/分配、值得关注的人与技术路线（187 篇）。",
    "25_monthly_dashboard": "基于 data/ycz_invest.db 的月频一体化仪表盘：宏观、A 股、全球公司与实体信号。",
}

WIKI_PARTS = {p for p, _ in PARTS if p[:2].isdigit() and int(p[:2]) >= 16}

# ---------------------------------------------------------------- 工具函数

_FALLBACK_AS_OF = "2026-11-17"


def latest_as_of() -> str:
    """全局数据截止日：本地行情库的最后一个交易日。"""
    if os.environ.get("INVEST_AS_OF"):
        return os.environ["INVEST_AS_OF"]
    try:
        from tools.datasource import sql

        df = sql("eco", "SELECT MAX(date) AS d FROM obs_price")
        v = str(df["d"].iloc[0])[:10]
        if v and v > "2000-01-01":
            return v
    except Exception:
        pass
    return _FALLBACK_AS_OF


def rel(path: Path) -> str:
    """相对项目根的 POSIX 路径，用于 Markdown 链接。"""
    return path.resolve().relative_to(ROOT).as_posix()


def cn_date(d) -> str:
    """2026-11-17 → 2026-11-17（保持原样，统一接口）。"""
    s = str(d)
    return s[:10]