"""站点生成：docs/*.md → site/*.html（扁平结构，离线可用）。

扁平化的原因：HTML 与 assets/、charts/、data/ 同级，相对路径不跨父目录，
既能用 file:// 双击打开，也能在桌面应用的隔离预览中正常加载。
"""
from __future__ import annotations

import html
import json
import re
import shutil
from pathlib import Path

import markdown

from . import config
from .expand import yaml_front

CSS = """
:root{--text:#1f2937;--muted:#6b7280;--line:#e5e7eb;--bg:#fff;--soft:#f8fafc;
--accent:#0f766e;--accent2:#1d4ed8;--topbar:rgba(255,255,255,.95);
--code-bg:#f1f5f9;--math-bg:#eef4ff;--math-text:#1e3a5f;--quote-text:#334155}
html[data-theme="dark"]{color-scheme:dark;--text:#e5e7eb;--muted:#9aa5b1;
--line:#2a3441;--bg:#0e141b;--soft:#151d27;--accent:#2dd4bf;--accent2:#93c5fd;
--topbar:rgba(14,20,27,.94);--code-bg:#1b2430;--math-bg:#12202e;--math-text:#d7e6f5;
--quote-text:#cbd5e1}
*{box-sizing:border-box}
html{scroll-behavior:smooth;color-scheme:light}
body{margin:0;background:var(--bg);color:var(--text);
font:16px/1.78 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif}
a{color:var(--accent2);text-decoration:none}
a:hover{text-decoration:underline}
.topbar{position:sticky;top:0;z-index:20;background:var(--topbar);
backdrop-filter:blur(8px);border-bottom:1px solid var(--line)}
.topbar-in{max-width:1320px;margin:0 auto;padding:9px 22px;display:flex;gap:8px;
align-items:center;font-size:13px;color:var(--muted);flex-wrap:wrap}
.topbar-in a{color:var(--accent);font-weight:600}
.topbar .grow{flex:1}
.theme-btn{margin-left:10px;border:1px solid var(--line);background:var(--soft);
color:var(--text);border-radius:999px;padding:4px 11px;font-size:12px;cursor:pointer;
font-family:inherit;line-height:1.4}
.theme-btn:hover{background:var(--bg)}
.layout{max-width:1320px;margin:0 auto;padding:0 22px;display:grid;
grid-template-columns:240px minmax(0,1fr);gap:34px;align-items:start}
nav.side{position:sticky;top:56px;max-height:calc(100vh - 70px);overflow:auto;
padding:22px 12px 60px 0;font-size:13px;border-right:1px solid var(--line)}
nav.side .grp{margin-bottom:14px}
nav.side .grp>a{display:block;font-weight:700;color:var(--text);padding:4px 0}
nav.side .grp ul{list-style:none;margin:0;padding:0 0 0 10px}
nav.side .grp li a{display:block;color:var(--muted);padding:3px 0;line-height:1.45}
nav.side .grp li a.cur{color:var(--accent);font-weight:600}
main{min-width:0;padding:30px 0 90px}
h1,h2,h3,h4{line-height:1.35;scroll-margin-top:64px}
h1{font-size:clamp(24px,3vw,34px);letter-spacing:-.02em;margin:0 0 8px}
h2{font-size:21px;margin:36px 0 12px;padding-bottom:7px;border-bottom:1px solid var(--line)}
h3{font-size:17px;margin:26px 0 8px}
h4{font-size:15px;margin:18px 0 6px}
p{margin:11px 0}
ul,ol{margin:11px 0 11px 24px;padding:0}
li{margin:5px 0}
blockquote{margin:16px 0;padding:10px 16px;border-left:3px solid var(--accent);
background:var(--soft);color:var(--quote-text);border-radius:0 6px 6px 0}
blockquote p{margin:5px 0}
code{font-family:ui-monospace,Consolas,monospace;font-size:.88em;
background:var(--code-bg);padding:1.5px 5px;border-radius:4px}
pre{background:#0f172a;color:#e2e8f0;padding:14px 16px;border-radius:8px;
overflow:auto;font-size:13px;line-height:1.6}
pre code{background:none;color:inherit;padding:0}
.mathblock{font-family:ui-monospace,Consolas,monospace;background:var(--soft);
border:1px solid var(--line);border-radius:8px;padding:10px 14px;margin:12px 0;
font-size:13.5px;overflow-x:auto;color:var(--math-text)}
code.math{font-family:ui-monospace,Consolas,monospace;background:var(--math-bg);
color:var(--math-text);padding:1px 5px}
.math-display{text-align:center;margin:22px 0 18px}
.math-display math{font-size:1.5em}
math{font-size:1.08em}
math[display="block"]{display:block;margin:0 auto}
table{border-collapse:collapse;width:max-content;min-width:100%;margin:14px 0;
font-size:13px;display:block;overflow-x:auto}
th,td{border-bottom:1px solid var(--line);padding:7px 10px;text-align:right;
vertical-align:top;white-space:normal;word-break:break-word;line-height:1.55;
min-width:5.5em}
th{background:var(--soft);font-weight:600}
th:first-child,td:first-child{text-align:left}
body.wiki th,body.wiki td{text-align:left;min-width:4.5em}
body.wiki table{font-size:12.5px;width:100%;min-width:0}
img{max-width:100%;height:auto;border:1px solid var(--line);border-radius:6px;
margin:10px 0 2px;background:#fff}
em{color:var(--muted);font-style:normal;font-size:13.5px}
hr{border:0;border-top:1px solid var(--line);margin:30px 0}
.meta{color:var(--muted);font-size:12.5px;margin-bottom:14px}
nav.side .cnt{display:block;color:#9aa5b1;font-size:11.5px;padding:2px 0 4px 2px}
.pager{display:flex;justify-content:space-between;gap:14px;margin-top:44px;
padding-top:16px;border-top:1px solid var(--line);font-size:14px}
.card{border:1px solid var(--line);border-radius:10px;padding:14px 16px;
margin:12px 0;background:var(--soft)}
.card h3{margin:0 0 6px;font-size:15px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}
.hero{padding:26px 0 6px}
.hero p{color:var(--muted)}
#q{width:100%;padding:9px 12px;border:1px solid var(--line);border-radius:8px;
font-size:14px;margin:10px 0;font-family:inherit;background:var(--bg);color:var(--text)}
.res{font-size:14px}
.res a{display:block;padding:4px 0}
@media(max-width:900px){.layout{grid-template-columns:1fr}nav.side{display:none}}
"""

JS = """
(function(){
  var q=document.getElementById('q'); if(!q) return;
  var box=document.getElementById('results');
  var data=window.__INDEX__||[];
  function esc(s){return s.replace(/</g,'&lt;');}
  function snippet(text,v){
    var i=text.toLowerCase().indexOf(v);
    if(i<0) return text.slice(0,70);
    var a=Math.max(0,i-30), b=Math.min(text.length,i+50);
    return (a>0?'…':'')+text.slice(a,b)+(b<text.length?'…':'');
  }
  function render(list,v){
    if(!v){box.innerHTML='';return;}
    if(!list.length){box.innerHTML='<div class="res" style="color:#9aa5b1">没有匹配结果</div>';return;}
    box.innerHTML=list.slice(0,40).map(function(d){
      return '<div class="res"><a href="'+d.u+'">'+esc(d.t)+'</a> '+
      '<span style="color:#9aa5b1;font-size:12px">'+esc(d.p)+'</span>'+
      '<div style="color:#6b7280;font-size:12.5px">'+esc(snippet(d.x,v))+'</div></div>';
    }).join('');
  }
  q.addEventListener('input',function(){
    var v=q.value.trim().toLowerCase();
    render(data.filter(function(d){
      return (d.t+' '+d.h+' '+d.x).toLowerCase().indexOf(v)>=0;
    }),v);
  });
})();
"""

THEME_JS = """
(function(){
  var KEY='ycz-theme';
  function get(){try{return localStorage.getItem(KEY)}catch(e){return null}}
  function set(t){try{localStorage.setItem(KEY,t)}catch(e){}}
  function apply(t){
    document.documentElement.setAttribute('data-theme',t);
    var b=document.getElementById('theme-toggle');
    if(b){b.textContent=t==='dark'?'亮色':'暗色';
          b.setAttribute('aria-pressed',t==='dark'?'true':'false');}
  }
  var saved=get();
  var mq=window.matchMedia&&window.matchMedia('(prefers-color-scheme: dark)');
  var initial=saved||((mq&&mq.matches)?'dark':'light');
  apply(initial);
  function init(){
    var b=document.getElementById('theme-toggle');
    if(!b)return;
    apply(document.documentElement.getAttribute('data-theme')||initial);
    b.addEventListener('click',function(){
      var cur=document.documentElement.getAttribute('data-theme')==='dark'?'light':'dark';
      set(cur); apply(cur);
    });
  }
  if(document.readyState==='loading') document.addEventListener('DOMContentLoaded',init);
  else init();
})();
"""

MD_EXT = ["tables", "fenced_code", "attr_list", "sane_lists", "nl2br"]


def _md() -> markdown.Markdown:
    return markdown.Markdown(extensions=MD_EXT)


def _mathify(h: str) -> str:
    """把 LaTeX 转成 MathML（构建期完成，离线、无需 JS/CDN）。"""
    try:
        from latex2mathml.converter import convert
    except Exception:
        convert = None

    def disp(m):
        src = html.unescape(m.group(1)).strip()
        if convert:
            try:
                return f'<div class="math-display">{convert(src)}</div>'
            except Exception:
                pass
        return f'<div class="mathblock">{html.escape(src)}</div>'

    h = re.sub(r"\$\$(.+?)\$\$", disp, h, flags=re.S)

    def inline(m):
        src = html.unescape(m.group(1))
        if convert:
            try:
                return convert(src).replace('display="inline"', 'display="inline"')
            except Exception:
                pass
        return f'<code class="math">{html.escape(src)}</code>'

    h = re.sub(r"(?<!\$)\$([^$\n]{1,220}?)\$(?!\$)", inline, h)
    return h


def _page(title: str, body: str, side: str, crumbs: str = "", cls: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="zh-CN"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} · {config.PROJECT_NAME}</title>
<link rel="stylesheet" href="assets/style.css">
<script src="assets/theme.js"></script>
</head><body{f' class="{cls}"' if cls else ''}>
<div class="topbar"><div class="topbar-in">
<a href="index.html">{config.PROJECT_NAME}</a>
<span class="grow"></span>
{crumbs}
<button class="theme-btn" id="theme-toggle" type="button" aria-label="切换明暗主题">暗色</button>
</div></div>
<div class="layout">
<nav class="side">{side}</nav>
<main>{body}</main>
</div></body></html>"""


def _collect() -> list[dict]:
    pages = []
    for part_dir in sorted(config.DOCS_DIR.iterdir()):
        if not part_dir.is_dir():
            continue
        for f in sorted(part_dir.glob("*.md")):
            text = f.read_text(encoding="utf-8")
            meta = yaml_front(text)
            body = text
            if meta:
                end = text.find("\n---", 3)
                body = text[end + 4:]
            h1 = re.search(r"^#\s+(.+)$", body, re.M)
            num = re.match(r"^(\d+)", f.stem)
            slug = f"{part_dir.name}_{num.group(1) if num else 'x'}"
            pages.append({
                "part": part_dir.name,
                "file": f,
                "name": f.stem,
                "slug": slug,
                "title": meta.get("title") or (h1.group(1).strip() if h1 else f.stem),
                "order": int(meta.get("order", 999)),
                "desc": meta.get("desc", ""),
                "origin": meta.get("origin", ""),
                "body": body,
            })
    pages.sort(key=lambda d: (d["part"], d["order"], d["name"]))
    return pages


def _link_map(pages: list[dict]) -> dict[tuple[str, str], str]:
    return {(p["part"], p["name"]): p["slug"] for p in pages}


def _sidebar(pages: list[dict], cur_slug: str, cur_part: str) -> str:
    out = []
    for part, label in config.PARTS:
        items = [p for p in pages if p["part"] == part]
        if not items:
            continue
        out.append('<div class="grp">')
        out.append(f'<a href="{part}_index.html">{html.escape(label)}</a>')
        if part != cur_part:
            # 非当前部分只显示分册入口与篇数，避免专题文库 500+ 条把侧栏撑爆
            out.append(f'<span class="cnt">{len(items)} 篇</span></div>')
            continue
        out.append("<ul>")
        for p in items:
            cls = ' class="cur"' if p["slug"] == cur_slug else ""
            out.append(f'<li><a{cls} href="{p["slug"]}.html">'
                       f'{html.escape(p["title"])}</a></li>')
        out.append("</ul></div>")
    return "\n".join(out)


def build() -> dict:
    pages = _collect()
    if not pages:
        raise RuntimeError("docs/ 为空，请先展开文档")
    linkmap = _link_map(pages)
    if config.SITE_DIR.exists():
        shutil.rmtree(config.SITE_DIR)
    (config.SITE_DIR / "assets").mkdir(parents=True, exist_ok=True)
    (config.SITE_DIR / "assets" / "style.css").write_text(CSS, encoding="utf-8")
    (config.SITE_DIR / "assets" / "app.js").write_text(JS, encoding="utf-8")
    (config.SITE_DIR / "assets" / "theme.js").write_text(THEME_JS, encoding="utf-8")

    if config.CHARTS_DIR.exists():
        shutil.copytree(config.CHARTS_DIR, config.SITE_DIR / "charts")
    if config.DATA_DIR.exists():
        # 单库与月度大文件不随站点复制；站点只保留可下载的小型 CSV/JSON。
        shutil.copytree(
            config.DATA_DIR, config.SITE_DIR / "data",
            ignore=shutil.ignore_patterns("month", "*.db", "*.db-*"),
        )

    by_part: dict[str, list[dict]] = {}
    for p in pages:
        by_part.setdefault(p["part"], []).append(p)

    index_items = []
    for part, label in config.PARTS:
        items = by_part.get(part, [])
        if not items:
            continue
        cards = []
        for p in items:
            cards.append(
                f'<div class="card"><h3><a href="{p["slug"]}.html">'
                f'{html.escape(p["title"])}</a></h3>'
                f'<div style="color:#6b7280;font-size:13px">'
                f'{html.escape(str(p["desc"]))}</div></div>')
        side = _sidebar(pages, f"{part}_index", part)
        pdesc = config.PART_DESCS.get(part, "本部分按顺序阅读，或从下面的卡片进入。")
        if part == "16_wiki_guide":
            wiki_note = ("<blockquote><p><b>专题文库说明</b>：本部分为人工撰写的总览与阅读路径；"
                         "17–24 才由 <code>ai_invest_wiki</code> 原样导入。"
                         "专题文库原文的数字以各篇 <code>origin</code> 来源为准。</p></blockquote>")
        elif part in config.WIKI_PARTS:
            wiki_note = ("<blockquote><p><b>专题文库说明</b>：本部分由 "
                         "<code>ai_invest_wiki</code> 原样导入，属研究笔记与叙事资料；"
                         "数字以原文引用来源为准，不承诺可复现。需要本地数据验证时，"
                         "请回到前 16 个主库部分。</p></blockquote>")
        else:
            wiki_note = ""
        body = (f'<div class="hero"><h1>{html.escape(label)}</h1>'
                f'<p>{html.escape(pdesc)}</p>'
                f'<p>本部分共 {len(items)} 篇。</p></div>{wiki_note}'
                f'<div class="grid">{"".join(cards)}</div>')
        page = _page(label, body, side,
                     crumbs=f'<a href="index.html">首页</a><span>/</span>'
                            f'<span>{html.escape(label)}</span>')
        (config.SITE_DIR / f"{part}_index.html").write_text(page, encoding="utf-8")

        for i, p in enumerate(items):
            md = _md()
            body_html = md.convert(p["body"])
            body_html = _mathify(body_html)

            def _relink(m):
                part, name = m.group(1), m.group(2)
                slug = linkmap.get((part, name))
                return f'href="{slug}.html"' if slug else m.group(0)

            body_html = re.sub(r'href="\.\./([0-9]{2}_[^/"]+)/([^/"]+)\.md"',
                               _relink, body_html)

            def _relink_same(m):
                slug = linkmap.get((p["part"], m.group(1)))
                return f'href="{slug}.html"' if slug else m.group(0)

            body_html = re.sub(r'href="([0-9]{2}_[^/"]+)\.md"', _relink_same, body_html)
            body_html = body_html.replace('href="../../README.md"', 'href="index.html"')
            body_html = body_html.replace('src="../../charts/', 'src="charts/')
            body_html = body_html.replace('href="../../data/', 'href="data/')
            body_html = body_html.replace('href="../../', 'href="')
            prev = items[i - 1] if i > 0 else None
            nxt = items[i + 1] if i + 1 < len(items) else None
            prev_html = ('<a href="{}.html">← {}</a>'.format(prev["slug"], html.escape(prev["title"]))
                         if prev else "")
            next_html = ('<a href="{}.html">{} →</a>'.format(nxt["slug"], html.escape(nxt["title"]))
                         if nxt else "")
            pager = ['<div class="pager">',
                     f"<span>{prev_html}</span>", f"<span>{next_html}</span>",
                     "</div>"]
            meta_txt = f'{label}　·　第 {i+1}/{len(items)} 篇'
            if p.get("origin"):
                meta_txt += f'　·　专题文库：{p["origin"]}'
            body = (f'<div class="meta">{html.escape(meta_txt)}</div>'
                    + body_html + "".join(pager))
            side = _sidebar(pages, p["slug"], part)
            crumbs = (f'<a href="index.html">首页</a><span>/</span>'
                      f'<a href="{part}_index.html">{html.escape(label)}</a>')
            page = _page(p["title"], body, side, crumbs=crumbs,
                         cls="wiki" if part in config.WIKI_PARTS else "")
            (config.SITE_DIR / f'{p["slug"]}.html').write_text(page, encoding="utf-8")
            plain = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", p["body"])
            plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", plain)
            plain = re.sub(r"[#*`>|\-]", " ", plain)
            plain = re.sub(r"\s+", " ", plain).strip()
            index_items.append({
                "t": p["title"],
                "u": f'{p["slug"]}.html',
                "p": label,
                "h": " ".join(re.findall(r"^#{2,4}\s+(.+)$", p["body"], re.M))[:600],
                "x": plain[:2400],
            })

    cards = []
    for part, label in config.PARTS:
        items = by_part.get(part, [])
        if not items:
            continue
        desc = config.PART_DESCS.get(part)
        if not desc:
            desc = "、".join(p["title"] for p in items[:3]) + "…"
        cards.append(
            f'<div class="card"><h3><a href="{part}_index.html">{html.escape(label)}</a></h3>'
            f'<div style="color:#6b7280;font-size:13px">'
            f'{len(items)} 篇　·　{html.escape(desc)}'
            f'</div></div>')
    n_charts = len(list(config.CHARTS_DIR.rglob("*.png"))) if config.CHARTS_DIR.exists() else 0
    n_guide = sum(1 for p in pages if p["part"] == "16_wiki_guide")
    n_wiki = sum(1 for p in pages if p["part"] in config.WIKI_PARTS) - n_guide
    n_main = len(pages) - n_wiki - n_guide
    home_body = f"""
<div class="hero">
<h1>{config.PROJECT_NAME}</h1>
<p>{config.PROJECT_SUBTITLE}</p>
<p>主库 {n_main} 篇 · 专题文库 {n_wiki} 篇 · 总览 {n_guide} 篇 · {n_charts} 张图表 · 数据截止 {config.latest_as_of()}</p>
<input id="q" placeholder="搜索标题、小节或正文关键词…">
<div id="results"></div>
</div>
<h2>目录</h2>
<div class="grid">{''.join(cards)}</div>
<h2>怎么用</h2>
<ul>
<li><b>想建立全景框架</b>：按 01 → 02 → 04 → 05 → 11 → 12 顺序读。</li>
<li><b>想动手做量化</b>：从 07 量化投资开始，配合 14 数据字典。</li>
<li><b>想查某个数字</b>：首页搜索，或直接看 15 速查。</li>
<li><b>想复现图表</b>：见 <code>tools/</code>，每张图都对应一个数据集与一段绘图代码。</li>
</ul>
<div class="card"><h3>免责声明</h3>
<p style="margin:0;font-size:13.5px;color:#6b7280">
本资料库为方法论与历史数据描述，不构成任何投资建议。历史表现不代表未来收益。
所有数据来自公开来源，口径与截止日见各章节脚注。</p></div>
"""
    side = _sidebar(pages, "", "")
    page = _page(config.PROJECT_NAME, home_body, side)
    page = page.replace("</body>", f"<script>window.__INDEX__={json.dumps(index_items, ensure_ascii=False)};</script>"
                                    f"<script src=\"assets/app.js\"></script></body>")
    (config.SITE_DIR / "index.html").write_text(page, encoding="utf-8")

    (config.SITE_DIR / "search-index.json").write_text(
        json.dumps(index_items, ensure_ascii=False, indent=1), encoding="utf-8")
    return {"pages": len(pages), "html": len(pages) + len(by_part) + 1}