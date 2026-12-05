#!/usr/bin/env python
"""把 ai_data_miner 的「月频」数据导出到 data/month（CSV + manifest）。

范围（按用户确认）：
- eco_miner.db：dim_series.freq == 'M' 的全部序列（约 2.5 万条 / 275 万点），
  按 source 拆成 long CSV：series_id,date,value,status,revision。
- 各 SQLite 库中天然为「月」粒度的表（列名 month / 月末 date），原样导出。
- 日/周/季/年频序列与日频表不导出（在 manifest.excluded 里列明）。

产物：
    data/month/
      README.md
      manifest.json
      catalog/eco_series_monthly.csv
      catalog/eco_monthly_by_source.csv
      catalog/tables_inventory.csv
      eco/<source>_monthly.csv
      a_share/*.csv
      company/*.csv
      nonconsensus/*.csv
      negative/*.csv
      tender/*.csv

用法：
    python tools/export_month.py
    python tools/export_month.py --skip-company   # 跳过最大的 company 表
"""
from __future__ import annotations

import argparse
import csv
import json
import sqlite3
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools import config  # noqa: E402

MINER = config.MINER_ROOT
DBDIR = MINER / "db"
OUT = config.DATA_DIR / "month"

DB_FILES = {
    "eco_miner": config.DB_ECO,
    "a_share_base": config.DB_ASHARE,
    "company_intel": config.DB_COMPANY,
    "nonconsensus": config.DB_MARKET,
    "negative": config.DB_NEGATIVE,
    "tender": DBDIR / "tender.db",
}

# (db_key, table, relative csv path, date column)
TABLE_EXPORTS = [
    ("a_share_base", "fact_factor_monthly", "a_share/factor_monthly.csv", "month"),
    ("a_share_base", "fact_monthly_features", "a_share/monthly_features.csv", "month"),
    ("a_share_base", "fact_ownership_monthly", "a_share/ownership_monthly.csv", "month"),
    ("a_share_base", "fact_score_monthly", "a_share/score_monthly.csv", "month"),
    ("a_share_base", "fact_valuation_monthly", "a_share/valuation_monthly.csv", "month"),
    ("a_share_base", "fact_ipo_supply", "a_share/ipo_supply.csv", "date"),
    ("company_intel", "fact_metric_monthly", "company/metric_monthly.csv", "month"),
    ("company_intel", "fact_price_monthly", "company/price_monthly.csv", "month"),
    ("company_intel", "fact_valuation_monthly", "company/valuation_monthly.csv", "month"),
    ("company_intel", "fact_macro_monthly", "company/macro_monthly.csv", "month"),
    ("company_intel", "fact_score", "company/score.csv", "month"),
    ("company_intel", "fact_score_metric", "company/score_metric.csv", "month"),
    ("company_intel", "fact_score_total", "company/score_total.csv", "month"),
    ("nonconsensus", "obs_factor_monthly", "nonconsensus/factor_monthly.csv", "date"),
    ("negative", "fact_industry_month", "negative/industry_month.csv", "month"),
    ("tender", "fact_tender_monthly", "tender/tender_monthly.csv", "month"),
    ("tender", "fact_winner_monthly", "tender/winner_monthly.csv", "month"),
    ("tender", "fact_contractor_score_monthly", "tender/contractor_score_monthly.csv", "month"),
    ("tender", "fact_discount_monthly", "tender/discount_monthly.csv", "month"),
    ("tender", "fact_listed_tender_monthly", "tender/listed_tender_monthly.csv", "month"),
    ("tender", "fact_market_concentration", "tender/market_concentration.csv", "month"),
]

# 有日期列、但不是月粒度（或只是单日快照）的表，明确不导出。
EXCLUDED = [
    ("eco_miner", "dim_series 中 freq != 'M' 的序列", "A/Q/W/D/H/I 频率，非月频"),
    ("a_share_base", "fact_financial_indicator", "季报（report_date）"),
    ("a_share_base", "fact_dividend", "分红事件（period），非月频面板"),
    ("a_share_base", "fact_market_valuation", "日频/快照（date）"),
    ("a_share_base", "fact_market_sentiment", "日频（date）"),
    ("a_share_base", "fact_industry_daily", "日频（date）"),
    ("a_share_base", "fact_announcement", "公告事件，非月频"),
    ("a_share_base", "fact_forecast / fact_repurchase", "事件表，非月频"),
    ("company_intel", "fact_fundamental", "原始财报/日频，非月频"),
    ("company_intel", "fact_quote_snapshot", "单日快照"),
    ("nonconsensus", "obs_market_daily", "日频（date）"),
    ("negative", "fact_industry_density", "单日快照（as_of）"),
    ("negative", "fact_event_return / fact_neg_event / fact_notice", "事件级，非月频"),
    ("decision", "fact_org_metric / fact_org_feature", "日频 as_of（约 3,671 天）"),
    ("policy_cn", "fact_policy_index", "日频（date）"),
    ("policy_cn", "fact_week_gap / fact_weekday_profile", "周频"),
    ("state_backed", "fact_holder_quarter / fact_etf_holder", "季频（period）"),
    ("relation_graph", "fact_pledge_panel / fact_entity_metric", "季频/单日快照"),
    ("entity_quant", "fact_entity_risk / fact_cluster", "单日快照"),
    ("risk_watch", "*", "日频/单日快照"),
]


def _t(msg: str) -> None:
    print(f"[{datetime.now():%H:%M:%S}] {msg}", flush=True)


def connect(path: Path) -> sqlite3.Connection:
    con = sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True)
    con.execute("PRAGMA query_only = ON")
    return con


def _win(rel_path: str) -> str:
    return str(OUT / rel_path)


def stream_csv(cur: sqlite3.Cursor, out_path: Path) -> tuple[int, int, list[str]]:
    """把游标结果流式写成 CSV（utf-8-sig）。返回 (行数, 字节数, 列名)。"""
    out_path.parent.mkdir(parents=True, exist_ok=True)
    cols = [d[0] for d in cur.description]
    n = 0
    with open(out_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(cols)
        while True:
            batch = cur.fetchmany(20000)
            if not batch:
                break
            w.writerows(batch)
            n += len(batch)
    return n, out_path.stat().st_size, cols


def date_range(sql_con: sqlite3.Connection, table: str, date_col: str) -> tuple[str | None, str | None]:
    try:
        row = sql_con.execute(
            f'SELECT MIN("{date_col}"), MAX("{date_col}") FROM "{table}"'
        ).fetchone()
        return (str(row[0]) if row[0] is not None else None,
                str(row[1]) if row[1] is not None else None)
    except Exception:
        return (None, None)


def export_table(db_key: str, table: str, rel: str, date_col: str) -> dict:
    con = connect(DB_FILES[db_key])
    try:
        dmin, dmax = date_range(con, table, date_col)
        cur = con.execute(f'SELECT * FROM "{table}"')
        n, nbytes, cols = stream_csv(cur, OUT / rel)
    finally:
        con.close()
    return {
        "path": rel, "group": db_key, "kind": "table", "table": table,
        "rows": n, "bytes": nbytes, "columns": cols,
        "date_col": date_col, "date_min": dmin, "date_max": dmax,
    }


def export_eco(skip: set[str]) -> list[dict]:
    con = connect(config.DB_ECO)
    try:
        sources = [r[0] for r in con.execute(
            "SELECT source FROM dim_series WHERE freq='M' GROUP BY source ORDER BY source"
        ).fetchall()]
        files: list[dict] = []
        by_source: list[dict] = []
        for i, src in enumerate(sources, 1):
            if src in skip:
                continue
            fname = f"eco/{src}_monthly.csv"
            cur = con.execute(
                """SELECT o.series_id, o.date, o.value, o.status, o.revision
                   FROM obs_series o
                   JOIN dim_series s ON s.series_id = o.series_id
                   WHERE s.freq = 'M' AND s.source = ?
                   ORDER BY o.series_id, o.date""",
                (src,),
            )
            n, nbytes, cols = stream_csv(cur, OUT / fname)
            meta = con.execute(
                """SELECT COUNT(*), COALESCE(SUM(n_obs),0)
                   FROM dim_series WHERE freq='M' AND source=?""", (src,)
            ).fetchone()
            dmin, dmax = con.execute(
                """SELECT MIN(o.date), MAX(o.date)
                   FROM obs_series o JOIN dim_series s ON s.series_id=o.series_id
                   WHERE s.freq='M' AND s.source=?""", (src,)
            ).fetchone()
            files.append({
                "path": fname, "group": "eco", "kind": "series_long",
                "source": src, "table": "obs_series+dim_series",
                "rows": n, "bytes": nbytes, "columns": cols,
                "date_col": "date",
                "date_min": dmin, "date_max": dmax,
                "series": int(meta[0]), "catalog_n_obs": int(meta[1]),
            })
            by_source.append({
                "source": src, "series": int(meta[0]), "catalog_n_obs": int(meta[1]),
                "exported_rows": n, "file": fname,
            })
            _t(f"  eco [{i}/{len(sources)}] {src}: {n:,} 行 / {meta[0]} 条序列")

        # 月频序列总目录
        cat = con.execute(
            """SELECT series_id, source, dataset, code, name, freq, unit, currency,
                      country, region, category, seasonal_adj, aggregation, license,
                      source_url, pit_lag_days, first_date, last_date, n_obs, fetched_at
               FROM dim_series WHERE freq='M'
               ORDER BY source, dataset, series_id"""
        )
        n, nbytes, cols = stream_csv(cat, OUT / "catalog/eco_series_monthly.csv")
        files.append({
            "path": "catalog/eco_series_monthly.csv", "group": "catalog",
            "kind": "catalog", "table": "dim_series(freq=M)",
            "rows": n, "bytes": nbytes, "columns": cols,
            "date_col": "last_date", "date_min": None, "date_max": None,
        })

        # 按 source 汇总
        p = OUT / "catalog/eco_monthly_by_source.csv"
        p.parent.mkdir(parents=True, exist_ok=True)
        with open(p, "w", newline="", encoding="utf-8-sig") as f:
            w = csv.DictWriter(f, fieldnames=["source", "series", "catalog_n_obs", "exported_rows", "file"])
            w.writeheader()
            w.writerows(by_source)
        files.append({
            "path": "catalog/eco_monthly_by_source.csv", "group": "catalog",
            "kind": "summary", "table": "derived",
            "rows": len(by_source), "bytes": p.stat().st_size,
            "columns": ["source", "series", "catalog_n_obs", "exported_rows", "file"],
            "date_col": None, "date_min": None, "date_max": None,
        })
        return files
    finally:
        con.close()


def write_readme(manifest: dict) -> None:
    s = manifest["summary"]
    lines = [
        "# 月频数据（data/month）",
        "",
        f"> 由 `ai_invest/ai_data_miner` 自动导出 · 生成时间 {manifest['generated_at']} · 数据截止 {manifest['as_of']}",
        "",
        "本目录只包含**月频**数据：",
        "",
        "- `eco/`：`eco_miner.db` 中 `freq='M'` 的全部序列，按数据源拆分，长表格式 "
        "`series_id,date,value,status,revision`。",
        "- `a_share/`：A 股月频因子、月特征、持仓、评分、估值、IPO 供给。",
        "- `company/`：全球公司月频指标、价格、估值、评分。",
        "- `nonconsensus/`：A 股月频情绪因子。",
        "- `negative/`：负面事件行业月度密度。",
        "- `tender/`：招投标月度统计。",
        "- `catalog/`：序列目录、按源汇总、表清单。",
        "- `manifest.json`：每个文件的行数、列、日期范围与来源。",
        "",
        "## 汇总",
        "",
        f"- 文件：**{s['files']:,}** 个",
        f"- 数据行：**{s['rows']:,}** 行",
        f"- 体积：**{s['bytes'] / 1e6:.1f} MB**",
        f"- 月频序列（eco）：**{s['eco_series']:,}** 条",
        "",
        "## 读取示例",
        "",
        "```python",
        "import pandas as pd, glob",
        "df = pd.concat([pd.read_csv(p) for p in glob.glob('data/month/eco/*_monthly.csv')])",
        "panel = df.pivot_table(index='date', columns='series_id', values='value', aggfunc='last')",
        "```",
        "",
        "## 口径提示",
        "",
        "- `company/`、`tender/`、`negative/` 的 `month` 为 `YYYY-MM`；",
        "- `a_share/` 的 `month` 为月末日期 `YYYY-MM-DD`；",
        "- `eco/` 的 `date` 由数据源决定（月初/月末不一），序列元信息见 `catalog/eco_series_monthly.csv`；",
        "- `nonconsensus/factor_monthly.csv` 与 `a_share/factor_monthly.csv` 同源同量（前者字段为 `date/code`，后者为 `month/symbol`）。",
        "",
        "## 说明",
        "",
        "- CSV 均为 `utf-8-sig`（Excel 直接打开不乱码），长表未做宽表化，便于保留完整元信息。",
        "- 日/周/季/年频数据未导出，原因见 `manifest.json` 的 `excluded`。",
        "- `eco_miner.db`、`a_share_base.db` 等为只读源，导出过程不写入源库。",
        "- 注意：`python tools/build.py` 会把整个 `data/` 复制到 `site/data/`（含本目录，约 2.3GB）；"
        "如不希望复制，可在 `tools/site.py` 的 `copytree` 中排除 `month`。",
        "- 重新生成：`python tools/export_month.py`（约 3 分钟；`--skip-company` 可跳过最大的公司表）。",
        "",
    ]
    (OUT / "README.md").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-company", action="store_true", help="跳过 company_intel 的大表")
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "catalog").mkdir(exist_ok=True)
    t0 = time.time()

    files: list[dict] = []

    _t("导出 eco_miner 月频序列…")
    files += export_eco(skip=set())

    _t("导出各库月频表…")
    for db_key, table, rel, date_col in TABLE_EXPORTS:
        if args.skip_company and db_key == "company_intel":
            continue
        _t(f"  {db_key}.{table} …")
        files.append(export_table(db_key, table, rel, date_col))

    # 表清单
    inv_path = OUT / "catalog/tables_inventory.csv"
    with open(inv_path, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["path", "group", "kind", "table", "rows", "bytes", "date_col", "date_min", "date_max", "columns"])
        for it in files:
            w.writerow([it["path"], it["group"], it["kind"], it.get("table", ""),
                        it["rows"], it["bytes"], it.get("date_col") or "",
                        it.get("date_min") or "", it.get("date_max") or "",
                        "|".join(it.get("columns", []))])
    files.append({
        "path": "catalog/tables_inventory.csv", "group": "catalog", "kind": "summary",
        "table": "derived", "rows": len(files), "bytes": inv_path.stat().st_size,
        "columns": ["path", "group", "kind", "table", "rows", "bytes", "date_col", "date_min", "date_max", "columns"],
        "date_col": None, "date_min": None, "date_max": None,
    })

    as_of = max((it.get("date_max") or "" for it in files), default="")[:10]
    eco_series = sum(it.get("series", 0) for it in files if it.get("kind") == "series_long")
    summary = {
        "files": len(files),
        "rows": sum(it["rows"] for it in files),
        "bytes": sum(it["bytes"] for it in files),
        "eco_series": eco_series,
    }
    manifest = {
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "as_of": as_of,
        "source_root": str(MINER),
        "scope": "monthly frequency only (eco_miner dim_series.freq='M'; monthly-grained tables elsewhere)",
        "summary": summary,
        "files": files,
        "excluded": [{"db": d, "tables": t, "reason": r} for d, t, r in EXCLUDED],
    }
    (OUT / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    write_readme(manifest)

    _t(f"完成：{summary['files']} 个文件，{summary['rows']:,} 行，{summary['bytes']/1e6:.1f} MB，用时 {time.time()-t0:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())