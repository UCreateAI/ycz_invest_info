"""指令展开：content/*.md → docs/*.md。"""
from __future__ import annotations

import json
import re
from pathlib import Path

from . import config
from .charts import CHARTS
from .datasets import catalog
from .stats import load as load_stats
from .tablelib import TABLES, get as get_table, save_csv, to_markdown

RE_DIRECTIVE = re.compile(r"\{\{\s*([^{}]+?)\s*\}\}")

ERRORS: list[str] = []
WARNINGS: list[str] = []


class Ctx:
    def __init__(self, src: Path, stats: dict):
        self.src = src
        self.stats = stats
        self.rel = None  # 文档相对 content 的路径
        self.fig_no = 0
        self.tab_no = 0
        self.used_charts: set[str] = set()
        self.used_tables: set[str] = set()


def _fmt_value(value, fmt: str) -> str:
    if value is None:
        return "—"
    if fmt == "s":
        return str(value)
    try:
        if fmt in (",.0f", ",.1f", ",.2f", ".0f", ".1f", ".2f", ".3f", ".0%"):
            return format(float(value), fmt)
        return format(float(value), fmt)
    except Exception:
        try:
            return f"{float(value):,.2f}"
        except Exception:
            return str(value)


def _chart(key: str, ctx: Ctx, cap: str | None) -> str:
    if key not in CHARTS:
        ERRORS.append(f"{ctx.rel}: 图表不存在 {key}")
        return f"> ⚠️ 图表缺失：`{key}`"
    spec = CHARTS[key]
    ctx.fig_no += 1
    ctx.used_charts.add(key)
    rel = f"../../charts/{spec.part}/{key}.png"
    alt = cap or spec.title
    note = f"。{spec.note}" if spec.note else ""
    return (f"![{alt}]({rel})\n\n"
            f"*图 {ctx.fig_no}　{spec.title}{note}*\n")


def _table(key: str, ctx: Ctx, opts: dict) -> str:
    if key not in TABLES:
        ERRORS.append(f"{ctx.rel}: 表格不存在 {key}")
        return f"> ⚠️ 表格缺失：`{key}`"
    spec = TABLES[key]
    try:
        df = get_table(key)
    except Exception as e:
        ERRORS.append(f"{ctx.rel}: 表格 {key} 计算失败：{e}")
        return f"> ⚠️ 表格计算失败：`{key}`"
    cols = opts.get("cols")
    if cols:
        want = [c.strip() for c in cols.split(",")]
        have = [c for c in df.columns if str(c) in want]
        if have:
            df = df[have]
    limit = opts.get("limit")
    save_csv(key, df)
    ctx.tab_no += 1
    ctx.used_tables.add(key)
    md = to_markdown(df, int(limit) if limit else None)
    note = f"。{spec.note}" if spec.note else ""
    return (f"{md}\n\n"
            f"*表 {ctx.tab_no}　{spec.title}{note}"
            f"　[下载 CSV](../../data/{key}.csv)*\n")


def _stat(expr: str, ctx: Ctx) -> str:
    fmt = None
    if "|" in expr:
        expr, meta = expr.split("|", 1)
        for kv in meta.split("|"):
            if kv.startswith("fmt="):
                fmt = kv[4:]
    rec = ctx.stats.get(expr.strip())
    if rec is None:
        WARNINGS.append(f"{ctx.rel}: 统计量缺失 {expr}")
        return "—"
    return _fmt_value(rec.get("value"), fmt or rec.get("fmt", ",.2f"))


def _catalog(cat: str, ctx: Ctx) -> str:
    df = catalog()
    sub = df[df["category"] == cat]
    if sub.empty:
        return f"> ⚠️ 无类别 `{cat}`"
    g = (sub.groupby(["source", "dataset"])
         .agg(序列数=("n_series", "sum"), 频率=("freq", "first"),
              最新=("last_date", "max"))
         .sort_values("序列数", ascending=False).head(20).reset_index())
    g.columns = ["来源", "数据集", "序列数", "频率", "最新"]
    ctx.tab_no += 1
    return (f"{to_markdown(g)}\n\n"
            f"*表 {ctx.tab_no}　类别 `{cat}` 下的数据集（前 20）*\n")


def expand_text(text: str, ctx: Ctx) -> str:
    def repl(m):
        raw = m.group(1).strip()
        if raw == "latest":
            return config.latest_as_of()
        if ":" not in raw:
            return m.group(0)
        kind, rest = raw.split(":", 1)
        kind = kind.strip()
        opts: dict = {}
        if "|" in rest:
            rest, meta = rest.split("|", 1)
            for kv in meta.split("|"):
                if "=" in kv:
                    k, v = kv.split("=", 1)
                    opts[k.strip()] = v.strip()
        rest = rest.strip()
        if kind == "chart":
            return _chart(rest, ctx, opts.get("cap"))
        if kind == "table":
            return _table(rest, ctx, opts)
        if kind == "stat":
            return _stat(rest + ("|" + "|".join(f"{k}={v}" for k, v in opts.items()) if opts else ""), ctx)
        if kind == "catalog":
            return _catalog(rest, ctx)
        WARNINGS.append(f"{ctx.rel}: 未知指令 {kind}")
        return m.group(0)

    return RE_DIRECTIVE.sub(repl, text)


def expand_all(parts: list[str] | None = None) -> dict:
    stats = load_stats()
    if not stats:
        raise RuntimeError("stats.json 为空，请先运行 stats 阶段")
    config.DOCS_DIR.mkdir(parents=True, exist_ok=True)
    report = {"docs": 0, "chars": 0, "figures": 0, "tables": 0}
    for part_dir in sorted(config.CONTENT_DIR.iterdir()):
        if not part_dir.is_dir():
            continue
        if parts and part_dir.name not in parts:
            continue
        out_dir = config.DOCS_DIR / part_dir.name
        out_dir.mkdir(parents=True, exist_ok=True)
        for src in sorted(part_dir.glob("*.md")):
            ctx = Ctx(src, stats)
            ctx.rel = f"{part_dir.name}/{src.name}"
            text = src.read_text(encoding="utf-8")
            out = expand_text(text, ctx)
            is_wiki = "source: wiki" in text[:600]
            is_guide = "part: 16_wiki_guide" in text[:400]
            if is_wiki:
                if "本文来自专题文库" not in out:
                    out = (out.rstrip()
                           + "\n\n---\n\n> 本文来自专题文库 `ai_invest_wiki`，属研究笔记与叙事资料；"
                             "数字以原文引用来源为准，不承诺可复现。主库的数据驱动章节见 `docs/` 前 16 部分。\n")
            elif is_guide:
                if "本文为专题文库总览" not in out:
                    out = (out.rstrip()
                           + "\n\n---\n\n> 本文为专题文库总览，由本项目编写；"
                             "17–24 的原文数字以各篇 `origin` 来源为准。\n")
            elif "数据截止" not in out:
                out = out.rstrip() + f"\n\n---\n\n> 数据截止：{config.latest_as_of()}　｜　图表由 `tools/charts` 自动生成，数值可复现。\n"
            (out_dir / src.name).write_text(out, encoding="utf-8")
            report["docs"] += 1
            report["chars"] += len(out)
            report["figures"] += ctx.fig_no
            report["tables"] += ctx.tab_no
    return report


def yaml_front(text: str) -> dict:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    block = text[3:end]
    meta = {}
    for line in block.splitlines():
        if ":" in line and not line.strip().startswith("#"):
            k, v = line.split(":", 1)
            val = v.strip().strip('"').strip("'")
            if val.isdigit():
                val = int(val)
            meta[k.strip()] = val
    return meta