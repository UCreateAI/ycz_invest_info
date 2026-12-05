#!/usr/bin/env python
"""构建入口。

用法：
    python tools/build.py                 # 全量
    python tools/build.py --part 04_rates_bonds
    python tools/build.py --charts-only
    python tools/build.py --check
    python tools/build.py --list-datasets
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools import config  # noqa: E402


def _t(msg: str) -> None:
    print(f"[{datetime.now():%H:%M:%S}] {msg}", flush=True)


def stage_stats() -> dict:
    from tools import stats as S
    from tools.datasets import DATASETS, ds

    _t(f"加载 {len(DATASETS)} 个数据集…")
    t = time.time()
    bad = []
    for k in DATASETS:
        try:
            ds(k)
        except Exception as e:
            bad.append((k, str(e)[:160]))
    _t(f"数据集就绪，用时 {time.time()-t:.1f}s" + (f"，失败 {len(bad)}" if bad else ""))
    for k, e in bad:
        print(f"   ✗ {k}: {e}")
    _t("计算统计量…")
    st = S.compute_all()
    S.save(st)
    _t(f"统计量 {len(st)} 项 → data/stats.json")
    return st


def stage_charts(parts: list[str] | None) -> tuple[int, int]:
    from tools.charts import CHARTS, TITLE_MISMATCH, build

    keys = [k for k, s in CHARTS.items() if not parts or s.part in parts]
    _t(f"生成图表 {len(keys)} 张…")
    ok = fail = 0
    t = time.time()
    for i, k in enumerate(sorted(keys), 1):
        spec, err = build(k)
        if err:
            fail += 1
            print(f"   ✗ {k}: {err.splitlines()[-1][:180]}")
        else:
            ok += 1
        if i % 20 == 0:
            _t(f"  … {i}/{len(keys)}")
    if TITLE_MISMATCH:
        for m in TITLE_MISMATCH:
            print(f"   ⚠ 标题不一致 {m}")
    _t(f"图表完成：成功 {ok}，失败 {fail}，用时 {time.time()-t:.1f}s")
    return ok, fail


def stage_tables() -> int:
    from tools.tablelib import TABLES, save_csv

    _t(f"生成数据表 {len(TABLES)} 张…")
    ok = 0
    for k, spec in TABLES.items():
        try:
            df = spec.fn()
            save_csv(k, df)
            ok += 1
        except Exception as e:
            print(f"   ✗ 表 {k}: {str(e)[:160]}")
    _t(f"数据表完成：{ok}/{len(TABLES)}")
    return ok


def stage_docs(parts: list[str] | None) -> dict:
    from tools import expand

    _t("展开文档…")
    rep = expand.expand_all(parts)
    _t(f"文档 {rep['docs']} 篇，图 {rep['figures']} 处，表 {rep['tables']} 处")
    if expand.ERRORS:
        for e in expand.ERRORS[:20]:
            print(f"   ✗ {e}")
    if expand.WARNINGS:
        for w in expand.WARNINGS[:20]:
            print(f"   ⚠ {w}")
    return rep


def stage_site() -> dict:
    from tools import site

    _t("生成站点…")
    rep = site.build()
    _t(f"站点 {rep['html']} 个页面 → site/")
    return rep


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", action="append", help="只构建某部分（可多次）")
    ap.add_argument("--charts-only", action="store_true")
    ap.add_argument("--docs-only", action="store_true")
    ap.add_argument("--check", action="store_true", help="只校验")
    ap.add_argument("--strict", action="store_true", help="数据不足即失败")
    ap.add_argument("--list-datasets", action="store_true")
    ap.add_argument("--list-charts", action="store_true")
    args = ap.parse_args()

    if args.list_datasets:
        from tools.datasets import DATASETS, ds

        print(f"{'key':32} {'行数':>8} {'起始':>12} {'截止':>12}  名称")
        for k, d in DATASETS.items():
            try:
                df = ds(k)
                n, f, l = len(df), str(df.index.min())[:10], str(df.index.max())[:10]
            except Exception:
                n, f, l = 0, "-", "-"
            print(f"{k:32} {n:8d} {f:>12} {l:>12}  {d.title}")
        return 0

    if args.list_charts:
        from tools.charts import CHARTS

        for k, s in CHARTS.items():
            print(f"{s.part:24} {k:28} {s.title}")
        return 0

    t0 = time.time()
    parts = args.part or None

    from tools.validate import run as validate, write_report

    if args.check:
        res = validate(strict=args.strict)
        write_report(res, config.ROOT / "build-report.md")
        _t(f"校验完成：错误 {len(res['errors'])}，警告 {len(res['warnings'])}")
        return 1 if res["errors"] else 0

    if not args.charts_only and not args.docs_only:
        stage_stats()
    if not args.docs_only:
        stage_charts(parts)
        stage_tables()
    if not args.charts_only:
        stage_docs(parts)
        stage_site()

    res = validate(strict=args.strict)
    write_report(res, config.ROOT / "build-report.md")
    meta = {
        "built_at": datetime.now().isoformat(timespec="seconds"),
        "as_of": config.latest_as_of(),
        "docs": res["stats"]["docs"],
        "charts": res["stats"]["charts"],
        "errors": len(res["errors"]),
        "warnings": len(res["warnings"]),
    }
    (config.DATA_DIR / "build-meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")

    _t(f"完成：{res['stats']['docs']} 篇 / {res['stats']['charts']} 图 / "
       f"错误 {len(res['errors'])} / 警告 {len(res['warnings'])} / "
       f"总耗时 {time.time()-t0:.1f}s")
    return 1 if res["errors"] else 0


if __name__ == "__main__":
    raise SystemExit(main())