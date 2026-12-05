#!/usr/bin/env python
"""把 data/ 下的全部数据（CSV + JSON）整理进单个 SQLite 数据库。

产物：data/ycz_invest.db

表命名：
- eco_monthly                 所有 eco 月频序列（合并 51 个源，含 source 列）
- a_share_* / company_* / nonconsensus_* / negative_* / tender_*  ｜ month/ 下月频表
- catalog_*                   month/catalog 下的目录
- snap_*                      data/*.csv 快照表
- wiki_*                      data/wiki 下的 CSV
- stats / build_meta / month_* / wiki_top1000_4y_stats  ｜ JSON 元数据
- _tables                     全部表清单（表名、来源文件、行数、列）

用法：
    python tools/build_data_sqlite.py
"""
from __future__ import annotations

import json
import os
import sqlite3
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools import config  # noqa: E402

DATA = config.DATA_DIR
DB_PATH = DATA / "ycz_invest.db"
TMP_PATH = DATA / "ycz_invest.db.tmp"
CHUNK = 200_000
_BIG = 250_000_000  # 超过此大小分块读取

# SQLite 保留字作列名时需加引号，统一改成安全名，便于直接 SELECT。
_RESERVED = set("""
ABORT ACTION ADD AFTER ALL ALTER ALWAYS ANALYZE AND AS ASC ATTACH AUTOINCREMENT BEFORE BEGIN
BETWEEN BY CASCADE CASE CAST CHECK COLLATE COLUMN COMMIT CONFLICT CONSTRAINT CREATE CROSS
CURRENT CURRENT_DATE CURRENT_TIME CURRENT_TIMESTAMP DATABASE DEFAULT DEFERRABLE DEFERRED DELETE
DESC DETACH DISTINCT DO DROP EACH ELSE END ESCAPE EXCEPT EXCLUDE EXCLUSIVE EXISTS EXPLAIN FAIL
FILTER FIRST FOLLOWING FOR FOREIGN FROM FULL GENERATED GLOB GROUP GROUPS HAVING IF IGNORE
IMMEDIATE IN INDEX INDEXED INITIALLY INNER INSERT INSTEAD INTERSECT INTO IS ISNULL JOIN KEY LAST
LEFT LIKE LIMIT MATCH MATERIALIZED NATURAL NO NOT NOTHING NOTNULL NULL NULLS OF OFFSET ON OR
ORDER OTHERS OUTER OVER PARTITION PLAN PRAGMA PRECEDING PRIMARY QUERY RAISE RANGE RECURSIVE
REFERENCES REGEXP REINDEX RELEASE RENAME REPLACE RESTRICT RIGHT ROLLBACK ROW ROWS SAVEPOINT
SELECT SET TABLE TEMP TEMPORARY THEN TIES TO TRANSACTION TRIGGER UNBOUNDED UNION UNIQUE UPDATE
USING VACUUM VALUES VIEW VIRTUAL WHEN WHERE WINDOW WITH WITHOUT
""".split())
_RENAME = {"index": "row_no", "key": "key_name", "group": "group_name",
           "table": "source_table", "rows": "row_count", "end": "end_"}

# 维度表：让单库自带公司/证券名称、行业与指数成分，便于直接做筛选。
DIM_DBS = {
    "company_intel": config.DB_COMPANY,
    "a_share_base": config.DB_ASHARE,
}
DIM_EXPORTS = [
    ("company_intel", "dim_company"),
    ("company_intel", "dim_group"),
    ("company_intel", "dim_source"),
    ("a_share_base", "dim_security"),
    ("a_share_base", "dim_industry_member"),
    ("a_share_base", "dim_index_member"),
]


def safe_name(col: str) -> str:
    if str(col).upper() not in _RESERVED:
        return str(col)
    return _RENAME.get(str(col).lower(), f"{col}_")


def safe_df(df):
    mapping = {c: safe_name(c) for c in df.columns}
    # 避免改名后重名
    seen: set[str] = set()
    for old, new in list(mapping.items()):
        while new in seen:
            new = f"{new}_"
        mapping[old] = new
        seen.add(new)
    return df.rename(columns=mapping)


def _t(msg: str) -> None:
    print(f"[{datetime.now():%H:%M:%S}] {msg}", flush=True)


def new_conn(path: Path) -> sqlite3.Connection:
    if path.exists():
        path.unlink()
    con = sqlite3.connect(str(path))
    con.execute("PRAGMA page_size = 8192")
    con.execute("PRAGMA journal_mode = OFF")
    con.execute("PRAGMA synchronous = OFF")
    con.execute("PRAGMA cache_size = -262144")  # 256 MB
    con.execute("PRAGMA temp_store = MEMORY")
    return con


def _write_df(df, table: str, conn: sqlite3.Connection, mode: str = "replace") -> None:
    df = safe_df(df)
    ncol = max(1, len(df.columns))
    cs = max(1, 30000 // ncol)
    df.to_sql(table, conn, index=False, if_exists=mode, method="multi", chunksize=cs)


def load_csv(conn: sqlite3.Connection, path: Path, table: str,
             extra: dict | None = None, mode: str = "replace") -> tuple[int, list[str]]:
    """CSV → SQLite。大文件分块；extra 为附加常量列。"""
    rows = 0
    cols: list[str] = []
    use_chunks = path.stat().st_size > _BIG
    if not use_chunks:
        df = __import__("pandas").read_csv(path, low_memory=False, encoding="utf-8-sig")
        if extra:
            for k, v in extra.items():
                df[k] = v
        cols = [str(c) for c in df.columns]
        _write_df(df, table, conn, mode)
        rows = len(df)
    else:
        first = True
        for chunk in __import__("pandas").read_csv(
                path, low_memory=False, encoding="utf-8-sig", chunksize=CHUNK):
            if extra:
                for k, v in extra.items():
                    chunk[k] = v
            if first:
                cols = [str(c) for c in chunk.columns]
                _write_df(chunk, table, conn, mode)
                first = False
            else:
                _write_df(chunk, table, conn, "append")
            rows += len(chunk)
    return rows, cols


def load_source_table(conn: sqlite3.Connection, db_key: str, table: str) -> tuple[int, list[str]]:
    """从 ai_data_miner 源库读取一张维度表，写入单库。"""
    import pandas as pd

    src_path = DIM_DBS[db_key]
    src = sqlite3.connect(f"file:{src_path.as_posix()}?mode=ro", uri=True)
    try:
        df = pd.read_sql_query(f'SELECT * FROM "{table}"', src)
    finally:
        src.close()
    _write_df(df, table, conn, "replace")
    return len(df), [str(c) for c in df.columns]


def main() -> int:
    t0 = time.time()
    conn = new_conn(TMP_PATH)
    index: list[dict] = []

    def record(table, source, group, rows, cols):
        scols = [safe_name(c) for c in cols]
        src = str(source)
        if os.path.isabs(src):
            try:
                src = os.path.relpath(src, DATA)
            except Exception:
                pass
        src = src.replace("\\", "/")
        index.append({"table": table, "source": src, "group": group,
                      "rows": int(rows), "n_cols": len(scols),
                      "columns": "|".join(scols)})
        _t(f"  {table}: {rows:,} 行 / {len(scols)} 列")

    # ---------------------------------------------------------------- month/eco
    eco_files = sorted((DATA / "month" / "eco").glob("*_monthly.csv"))
    _t(f"合并 eco 月频序列：{len(eco_files)} 个源")
    total = 0
    first = True
    eco_cols: list[str] = []
    for i, p in enumerate(eco_files, 1):
        src = p.stem[:-len("_monthly")] if p.stem.endswith("_monthly") else p.stem
        n, cols = load_csv(conn, p, "eco_monthly", extra={"source": src},
                           mode="replace" if first else "append")
        first = False
        eco_cols = cols
        total += n
        if i % 10 == 0:
            _t(f"    eco {i}/{len(eco_files)} … {total:,} 行")
    record("eco_monthly", "data/month/eco/*_monthly.csv", "month/eco", total, eco_cols)

    # ---------------------------------------------------------------- month 其余
    _t("导入 month/ 下的月频表与目录")
    month_special = {
        "catalog/eco_series_monthly.csv": "catalog_eco_series",
        "catalog/eco_monthly_by_source.csv": "catalog_eco_by_source",
        "catalog/tables_inventory.csv": "catalog_file_inventory",
    }
    for rel, table in month_special.items():
        p = DATA / "month" / rel
        if p.exists():
            n, cols = load_csv(conn, p, table)
            record(table, p, "month/catalog", n, cols)

    for group in ["a_share", "company", "nonconsensus", "negative", "tender"]:
        for p in sorted((DATA / "month" / group).glob("*.csv")):
            table = f"{group}_{p.stem}"
            n, cols = load_csv(conn, p, table)
            record(table, p, f"month/{group}", n, cols)

    # ---------------------------------------------------------------- 顶层快照
    _t("导入 data/*.csv 快照")
    for p in sorted(DATA.glob("*.csv")):
        table = f"snap_{p.stem}"
        n, cols = load_csv(conn, p, table)
        record(table, p, "snapshot", n, cols)

    # ---------------------------------------------------------------- 维度表
    _t("导入维度表（名称 / 行业 / 指数成分）")
    for db_key, table in DIM_EXPORTS:
        n, cols = load_source_table(conn, db_key, table)
        record(table, f"{db_key}.{table}", "dim", n, cols)

    # ---------------------------------------------------------------- wiki
    _t("导入 data/wiki/*.csv")
    for p in sorted((DATA / "wiki").glob("*.csv")):
        table = f"wiki_{p.stem}"
        n, cols = load_csv(conn, p, table)
        record(table, p, "wiki", n, cols)

    # ---------------------------------------------------------------- JSON
    _t("导入 JSON 元数据")

    def put_json(table, rows, cols):
        import pandas as pd
        df = pd.DataFrame(rows, columns=cols)
        _write_df(df, table, conn, "replace")
        record(table, "json", "json", len(df), cols)

    # build-meta.json
    p = DATA / "build-meta.json"
    if p.exists():
        obj = json.loads(p.read_text(encoding="utf-8"))
        put_json("build_meta",
                 [(k, json.dumps(v, ensure_ascii=False)) for k, v in obj.items()],
                 ["key", "value_json"])

    # stats.json
    p = DATA / "stats.json"
    if p.exists():
        obj = json.loads(p.read_text(encoding="utf-8"))
        rows = []
        for k, v in obj.items():
            if isinstance(v, dict):
                rows.append((k, v.get("dataset"), v.get("formula"),
                             json.dumps(v.get("value"), ensure_ascii=False),
                             v.get("fmt"), v.get("n_obs"), v.get("as_of"),
                             json.dumps(v, ensure_ascii=False)))
            else:
                rows.append((k, None, None, json.dumps(v, ensure_ascii=False),
                             None, None, None, json.dumps(v, ensure_ascii=False)))
        put_json("stats", rows,
                 ["key", "dataset", "formula", "value_json", "fmt", "n_obs", "as_of", "raw_json"])

    # wiki/top1000_4y_stats.json
    p = DATA / "wiki" / "top1000_4y_stats.json"
    if p.exists():
        obj = json.loads(p.read_text(encoding="utf-8"))
        put_json("wiki_top1000_4y_stats",
                 [(k, json.dumps(v, ensure_ascii=False)) for k, v in obj.items()],
                 ["key", "value_json"])

    # month/manifest.json
    p = DATA / "month" / "manifest.json"
    if p.exists():
        obj = json.loads(p.read_text(encoding="utf-8"))
        files = obj.get("files", [])
        put_json("month_file_manifest",
                 [(f.get("path"), f.get("group"), f.get("kind"), f.get("source"),
                   f.get("table"), f.get("rows"), f.get("bytes"), f.get("date_col"),
                   f.get("date_min"), f.get("date_max"), f.get("series"),
                   f.get("catalog_n_obs"),
                   json.dumps(f.get("columns", []), ensure_ascii=False))
                  for f in files],
                 ["path", "group", "kind", "source", "table", "rows", "bytes",
                  "date_col", "date_min", "date_max", "series", "catalog_n_obs",
                  "columns_json"])
        put_json("month_excluded",
                 [(e.get("db"), e.get("tables"), e.get("reason"))
                  for e in obj.get("excluded", [])],
                 ["db", "tables", "reason"])
        meta_rows = [(k, json.dumps(v, ensure_ascii=False))
                     for k, v in obj.items() if k not in ("files", "excluded")]
        put_json("month_meta", meta_rows, ["key", "value_json"])

    # ---------------------------------------------------------------- 索引
    _t("建立索引…")
    idx = [
        ("eco_monthly", "series_id"), ("eco_monthly", "date"), ("eco_monthly", "source"),
        ("a_share_factor_monthly", "symbol"), ("a_share_factor_monthly", "month"),
        ("a_share_monthly_features", "symbol"), ("a_share_monthly_features", "month"),
        ("a_share_ownership_monthly", "symbol"), ("a_share_ownership_monthly", "month"),
        ("a_share_score_monthly", "symbol"), ("a_share_score_monthly", "month"),
        ("a_share_valuation_monthly", "symbol"), ("a_share_valuation_monthly", "month"),
        ("company_metric_monthly", "company_id"), ("company_metric_monthly", "month"),
        ("company_price_monthly", "company_id"), ("company_price_monthly", "month"),
        ("company_valuation_monthly", "company_id"), ("company_valuation_monthly", "month"),
        ("company_score", "company_id"), ("company_score", "month"),
        ("company_score_metric", "company_id"), ("company_score_metric", "month"),
        ("company_score_total", "company_id"), ("company_score_total", "month"),
        ("nonconsensus_factor_monthly", "code"), ("nonconsensus_factor_monthly", "date"),
        ("negative_industry_month", "month"),
        ("tender_tender_monthly", "month"), ("tender_winner_monthly", "month"),
        ("tender_contractor_score_monthly", "month"), ("tender_discount_monthly", "month"),
        ("tender_listed_tender_monthly", "month"), ("tender_market_concentration", "month"),
        ("catalog_eco_series", "series_id"), ("catalog_eco_series", "source"),
        ("catalog_eco_series", "category"),
    ]
    for table, col in idx:
        try:
            conn.execute(f'CREATE INDEX IF NOT EXISTS "idx_{table}_{col}" ON "{table}"("{col}")')
        except sqlite3.OperationalError as e:
            _t(f"  跳过索引 {table}.{col}: {e}")

    # ---------------------------------------------------------------- 表清单
    import pandas as pd
    conn.execute("DROP TABLE IF EXISTS _tables")
    tdf = pd.DataFrame(index)
    _write_df(tdf, "_tables", conn, "replace")
    _t(f"  _tables: {len(tdf)} 张表")

    db_meta = pd.DataFrame([{
        "built_at": datetime.now().isoformat(timespec="seconds"),
        "source_dir": str(DATA),
        "db_file": str(DB_PATH),
        "n_tables": len(index),
        "total_rows": int(sum(i["rows"] for i in index)),
    }])
    _write_df(db_meta, "db_meta", conn, "replace")

    # ---------------------------------------------------------------- 收尾
    conn.execute("PRAGMA optimize")
    conn.commit()
    conn.execute("PRAGMA journal_mode = DELETE")
    conn.close()

    if DB_PATH.exists():
        DB_PATH.unlink()
    os.replace(TMP_PATH, DB_PATH)
    # 清理可能残留的 sidecar
    for suf in ("-wal", "-shm", "-journal"):
        p = Path(str(DB_PATH) + suf)
        if p.exists():
            p.unlink()

    size = DB_PATH.stat().st_size
    _t(f"完成：{DB_PATH}  {size/1e6:.1f} MB  {len(index)} 张表  "
       f"{sum(i['rows'] for i in index):,} 行  用时 {time.time()-t0:.1f}s")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())