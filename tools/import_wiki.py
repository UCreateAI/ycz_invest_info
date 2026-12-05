"""把 ai_invest_wiki 的原始 Markdown 导入 content/ 的专题文库部分（16–24）。

设计目标
--------
1. **原样保留正文**：只做 front-matter 补齐、链接改写、编号排序，不改写观点与数字。
2. **可重复执行**：每次运行重建 17–24 这 8 个目录；16_wiki_guide 是人工总览，不覆盖。
3. **链接可点**：wiki 内部的相对 `.md` 链接统一改写为本项目 docs 的相对路径；
   被引用的 CSV/JSON 复制到 `data/wiki/`；指向 wiki 之外的链接降级为纯文本。
4. **诚实标注**：每篇 front-matter 记录 `origin` 与 `source: wiki`，
   构建时据此使用不同的脚注与校验规则（叙事型资料，数字以原文来源为准）。

用法：
    python tools/import_wiki.py            # 导入
    python tools/import_wiki.py --dry-run  # 只统计，不写文件
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from tools import config  # noqa: E402

# 源目录 → (目标部分, 标签)
AREAS = [
    ("ai_quant_fund_know", "17_quant_wiki", "17 · 量化基金知识库"),
    ("ai_quant_fund_lifetime", "18_fund_life", "18 · 量化基金的一生"),
    ("ai_model_ops", "19_model_ops", "19 · 模型运维"),
    ("ai_trading_strategy", "20_trading_lab", "20 · 策略与失败档案"),
    ("ai_trading_fail_exp", "20_trading_lab", "20 · 策略与失败档案"),
    ("financial_org", "21_org_wiki", "21 · 金融机构图谱"),
    ("financial_celebrities", "22_people_wiki", "22 · 投资人物志"),
    ("invest_examples", "23_history_wiki", "23 · 投资史案例"),
    ("ai_future", "24_future_wiki", "24 · AI 与未来"),
]

# ai_future 的一级目录顺序（其余按目录名排序）
SUBDIR_ORDER = {
    "ai_future": [
        "connect_platform_universal",
        "connect_platform_equal",
        "connect_platform_efficiency",
        "value_create",
        "notable",
    ],
}

RE_LINK = re.compile(r"(?<!!)\[([^\]]+)\]\(([^)\s]+)((?:\s+\"[^\"]*\")?)\)")


def _file_rank(stem: str) -> tuple[int, int, str]:
    low = stem.lower()
    if low.startswith("readme"):
        return (-1, 0, low)
    m = re.match(r"^(\d+)", stem)
    if m:
        return (0, int(m.group(1)), low)
    return (1, 0, low)


def _dir_rank(area: str, parts: tuple[str, ...]) -> tuple:
    order = SUBDIR_ORDER.get(area)
    key = []
    for seg in parts:
        if order and seg in order:
            key.append((0, order.index(seg), seg))
        else:
            m = re.match(r"^(\d+)", seg)
            key.append((0, int(m.group(1)) if m else 500, seg))
    return tuple(key)


def _sort_key(area: str, path: Path) -> tuple:
    rel = path.relative_to(config.WIKI_ROOT / area)
    return (_dir_rank(area, rel.parts[:-1]), _file_rank(rel.stem))


def _clean(s: str) -> str:
    s = re.sub(r"[`*_]", "", s)
    s = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", s)
    return re.sub(r"\s+", " ", s).strip()


def _title_desc(body: str, stem: str) -> tuple[str, str]:
    h1 = re.search(r"^#\s+(.+)$", body, re.M)
    if not h1:
        h1 = re.search(r"^##\s+(.+)$", body, re.M)
    title = _clean(h1.group(1)) if h1 else stem

    quote = ""
    for line in body.splitlines():
        s = line.strip()
        if not s or s.startswith("#") or s.startswith("|") or s.startswith("```"):
            continue
        if s.startswith(">"):
            quote = _clean(re.sub(r"^[>\s]+", "", s))
            if quote:
                break
        elif not quote and not s.startswith(("-", "*", "1.", "2.")):
            quote = _clean(s)
            break
    if len(quote) > 90:
        quote = quote[:88].rstrip() + "…"
    return title[:80], quote


class Importer:
    def __init__(self, dry: bool = False):
        self.dry = dry
        self.map: dict[str, tuple[str, str]] = {}
        self.files: list[tuple[Path, str, str, str]] = []  # src, part, fname, origin
        self.data_map: dict[Path, Path] = {}
        self.unresolved: list[tuple[str, str]] = []
        self.stats: dict[str, int] = {}

    # ---------------------------------------------------------- 数据文件
    def _copy_data(self, src: Path) -> str:
        if src in self.data_map:
            return self.data_map[src].name
        dest_dir = config.DATA_DIR / "wiki"
        dest = dest_dir / src.name
        if dest.exists() and dest.read_bytes() != src.read_bytes():
            dest = dest_dir / f"{src.parent.parent.name}_{src.name}"
        self.data_map[src] = dest
        if not self.dry:
            dest_dir.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest)
        return dest.name

    # ---------------------------------------------------------- 链接改写
    def _rewrite_target(self, raw: str, src: Path) -> str | None:
        if raw.startswith(("http://", "https://", "mailto:", "data:", "#")):
            return raw
        target = raw
        if target.startswith("<") and target.endswith(">"):
            target = target[1:-1]
        path, _, anchor = target.partition("#")
        path = path.strip()
        if not path:
            return raw
        try:
            resolved = (src.parent / path).resolve()
        except Exception:
            return None
        if resolved.is_dir():
            return None
        if resolved.suffix.lower() == ".html":
            alt = resolved.with_suffix(".md")
            if alt.exists():
                resolved = alt
        try:
            rel = resolved.relative_to(config.WIKI_ROOT.resolve()).as_posix().lower()
        except ValueError:
            rel = ""
        if rel in self.map:
            part, fname = self.map[rel]
            return f"../{part}/{fname}" + (f"#{anchor}" if anchor else "")
        if resolved.suffix.lower() in (".csv", ".json", ".txt") and resolved.exists():
            name = self._copy_data(resolved)
            return f"../../data/wiki/{name}" + (f"#{anchor}" if anchor else "")
        self.unresolved.append((src.relative_to(config.WIKI_ROOT).as_posix(), raw))
        return None

    def _rewrite_line(self, line: str, src: Path) -> str:
        spans = [(m.start(), m.end()) for m in re.finditer(r"`[^`\n]*`", line)]

        def in_code(pos: int) -> bool:
            return any(a <= pos < b for a, b in spans)

        out = []
        last = 0
        for m in RE_LINK.finditer(line):
            if in_code(m.start()):
                continue
            text, target, title = m.group(1), m.group(2), m.group(3) or ""
            new = self._rewrite_target(target, src)
            out.append(line[last:m.start()])
            out.append(text if new is None else f"[{text}]({new}{title})")
            last = m.end()
        out.append(line[last:])
        return "".join(out)

    def rewrite(self, text: str, src: Path) -> str:
        out = []
        in_fence = False
        for line in text.splitlines(keepends=True):
            if line.lstrip().startswith("```"):
                in_fence = not in_fence
                out.append(line)
                continue
            out.append(line if in_fence else self._rewrite_line(line, src))
        return "".join(out)

    # ---------------------------------------------------------- 主流程
    def run(self) -> dict:
        counters: dict[str, int] = {}
        for area, part, _label in AREAS:
            root = config.WIKI_ROOT / area
            if not root.exists():
                raise SystemExit(f"源目录不存在：{root}")
            files = sorted(root.rglob("*.md"), key=lambda p: _sort_key(area, p))
            for src in files:
                i = counters.get(part, 0)
                counters[part] = i + 1
                rel = src.relative_to(config.WIKI_ROOT).as_posix()
                self.map[rel.lower()] = (part, f"{i:03d}_{src.stem}.md")
                self.files.append((src, part, f"{i:03d}_{src.stem}.md", rel))
            self.stats[part] = self.stats.get(part, 0) + len(files)

        # 先建映射，再改写（跨目录链接才找得到）
        written = 0
        for src, part, fname, origin in self.files:
            text = src.read_text(encoding="utf-8")
            if text.startswith("---"):
                end = text.find("\n---", 3)
                if end >= 0:
                    text = text[end + 4:]
            body = self.rewrite(text, src).strip() + "\n"
            title, desc = _title_desc(body, src.stem)
            meta = [
                "---",
                f"title: {title}",
                f"part: {part}",
                f"order: {int(fname[:3])}",
                f"desc: {desc}",
                f"origin: {origin}",
                "source: wiki",
                "---",
                "",
            ]
            out_dir = config.CONTENT_DIR / part
            if not self.dry:
                out_dir.mkdir(parents=True, exist_ok=True)
                (out_dir / fname).write_text("\n".join(meta) + body, encoding="utf-8")
            written += 1

        return {
            "written": written,
            "by_part": self.stats,
            "data_files": len(self.data_map),
            "unresolved": len(self.unresolved),
        }


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()
    imp = Importer(dry=args.dry_run)

    if not args.dry_run:
        # 只清理 17–24，保留 16_wiki_guide（人工总览）
        for _area, part, _label in AREAS:
            d = config.CONTENT_DIR / part
            if d.exists():
                shutil.rmtree(d)

    rep = imp.run()
    print(json.dumps(rep, ensure_ascii=False, indent=2))
    for where, target in imp.unresolved[:40]:
        print("  unresolved:", where, "->", target)
    if len(imp.unresolved) > 40:
        print(f"  … 另有 {len(imp.unresolved) - 40} 条未解析链接")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())