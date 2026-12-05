"""质量校验：链接、图片、指令残留、样本量、数值合理性。"""
from __future__ import annotations

import re
from pathlib import Path

import pandas as pd

from . import config
from .charts import CHARTS
from .datasets import DATASETS, ds
from .tablelib import TABLES

RE_IMG = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
RE_LINK = re.compile(r"(?<!!)\[[^\]]*\]\(([^)#]+)(?:#[^)]*)?\)")


def run(strict: bool = False) -> dict:
    errors: list[str] = []
    warnings: list[str] = []
    stats = {"docs": 0, "images": 0, "chars": 0, "charts": 0, "tables": 0, "wiki_docs": 0}

    # 1. 数据集健康
    for k, d in DATASETS.items():
        try:
            df = ds(k)
        except Exception as e:
            errors.append(f"数据集 {k} 加载失败：{e}")
            continue
        if len(df) < d.min_obs:
            msg = f"数据集 {k} 样本不足：{len(df)} < {d.min_obs}"
            (errors if strict else warnings).append(msg)
            continue
        last = str(df.index.max())[:10]
        if last < "2025-01-01":
            warnings.append(f"数据集 {k} 较旧：最新 {last}")

    # 2. 图表
    used = set()
    for p in config.DOCS_DIR.rglob("*.md"):
        text = p.read_text(encoding="utf-8")
        is_wiki = "source: wiki" in text[:600]
        stats["docs"] += 1
        stats["wiki_docs"] += int(is_wiki)
        stats["chars"] += len(re.findall(r"[\u4e00-\u9fff]", text))
        if "{{" in text:
            errors.append(f"{p.relative_to(config.DOCS_DIR)} 存在未展开指令")
        if not text.startswith("---"):
            warnings.append(f"{p.relative_to(config.DOCS_DIR)} 缺少 front-matter")
        for src in RE_IMG.findall(text):
            stats["images"] += 1
            target = (p.parent / src).resolve()
            if not target.exists():
                errors.append(f"{p.relative_to(config.DOCS_DIR)} 图片缺失：{src}")
            m = re.search(r"charts/([^/]+)/([^/]+)\.png", src)
            if m:
                used.add(m.group(2))
        scan = re.sub(r"```.*?```", "", text, flags=re.S)
        scan = re.sub(r"`[^`\n]*`", "", scan)
        for link in RE_LINK.findall(scan):
            if link.startswith("http") or link.startswith("mailto"):
                continue
            target = (p.parent / link).resolve()
            if not target.exists():
                errors.append(f"{p.relative_to(config.DOCS_DIR)} 链接失效：{link}")
        n_fig = len(re.findall(r"^!\[", text, re.M))
        n_tab = len(re.findall(r"^\*表 \d+", text, re.M))
        n_md_tab = len(re.findall(r"^\|[\s\-:|]+\|$", text, re.M))
        if not is_wiki and n_fig == 0 and n_tab == 0 and n_md_tab == 0:
            warnings.append(f"{p.relative_to(config.DOCS_DIR)} 无图无表")
        han = len(re.findall(r"[\u4e00-\u9fff]", text))
        if not is_wiki and han < 600:
            warnings.append(f"{p.relative_to(config.DOCS_DIR)} 正文偏短（{han} 汉字）")

    stats["charts"] = len(list(config.CHARTS_DIR.rglob("*.png"))) if config.CHARTS_DIR.exists() else 0
    for k in CHARTS:
        if k not in used:
            warnings.append(f"图表未被引用：{k}")
    stats["tables"] = len(TABLES)

    # 3. 数值合理性
    for k in ("asset_performance", "equity_index_performance"):
        if k in TABLES:
            try:
                df = TABLES[k].fn()
                for c in df.columns:
                    if "年化收益" in str(c):
                        v = pd.to_numeric(df[c], errors="coerce")
                        if ((v < -60) | (v > 80)).any():
                            warnings.append(f"表 {k} 年化收益超出合理区间：{c}")
            except Exception as e:
                warnings.append(f"表 {k} 计算失败：{e}")

    # 4. 站点链接完整性
    if config.SITE_DIR.exists():
        import collections

        site_missing = collections.Counter()
        n_ref = 0
        for html_file in config.SITE_DIR.glob("*.html"):
            txt = html_file.read_text(encoding="utf-8")
            for m in re.finditer(r'(?:href|src)="([^"]+)"', txt):
                u = m.group(1)
                if u.startswith(("http", "mailto:", "#", "data:")):
                    continue
                u = u.split("#")[0]
                if not u:
                    continue
                n_ref += 1
                if not (config.SITE_DIR / u.replace("/", "\\")).exists():
                    site_missing[(html_file.name, u)] += 1
        stats["site_refs"] = n_ref
        for (f, u), _ in list(site_missing.items())[:30]:
            errors.append(f"站点断链：{f} → {u}")
        if len(site_missing) > 30:
            errors.append(f"站点断链共 {len(site_missing)} 处（仅列前 30）")

    return {"errors": errors, "warnings": warnings, "stats": stats}


def write_report(result: dict, out: Path) -> None:
    s = result["stats"]
    lines = [
        "# 构建报告", "",
        f"- 文档：{s['docs']} 篇（其中专题文库 {s.get('wiki_docs', 0)} 篇；{s['chars']:,} 汉字）",
        f"- 图表：{s['charts']} 张（引用 {s['images']} 次）",
        f"- 表格：{s['tables']} 张",
        f"- 站点引用：{s.get('site_refs', 0):,} 个链接/资源",
        f"- 数据截止：{config.latest_as_of()}", "",
        f"## 错误（{len(result['errors'])}）", "",
    ]
    if result["errors"]:
        lines += [f"- ❌ {e}" for e in result["errors"]]
    else:
        lines.append("无")
    lines += ["", f"## 警告（{len(result['warnings'])}）", ""]
    if result["warnings"]:
        lines += [f"- ⚠️ {w}" for w in result["warnings"]]
    else:
        lines.append("无")
    out.write_text("\n".join(lines), encoding="utf-8")