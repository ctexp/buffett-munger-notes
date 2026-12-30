#!/usr/bin/env python3
"""Build static site from episodes.json + notes markdown. Output: dist/"""
import json, shutil, sys
from pathlib import Path
sys.path.insert(0, str(Path.home() / "workspace/advantageousdivergence-work/pylibs"))
import markdown

ROOT = Path(__file__).parent
DIST = ROOT / "dist"
eps = json.loads((ROOT / "episodes.json").read_text(encoding="utf-8"))
eps.sort(key=lambda e: e.get("slug", e["date"]), reverse=True)

CSS = """
:root{--bg:#faf8f4;--fg:#22201c;--muted:#6b665c;--accent:#8a5a2b;--card:#fff;--border:#e5ded2}
@media(prefers-color-scheme:dark){:root{--bg:#16140f;--fg:#ece7dc;--muted:#a39a89;--accent:#d9a45b;--card:#201d16;--border:#38332a}}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--fg);font-family:Georgia,'Noto Serif SC','Songti SC',serif;line-height:1.75}
.wrap{max-width:820px;margin:0 auto;padding:24px 20px 80px}
header h1{font-size:2rem;margin:.4em 0 .1em}header p{color:var(--muted)}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
.card{background:var(--card);border:1px solid var(--border);border-radius:12px;padding:20px 22px;margin:18px 0}
.meta{color:var(--muted);font-size:.9rem}.tag{display:inline-block;border:1px solid var(--border);border-radius:999px;padding:0 .7em;margin-right:.4em;font-size:.85rem}
input[type=search]{width:100%;padding:12px 16px;border:1px solid var(--border);border-radius:10px;background:var(--card);color:var(--fg);font-size:1rem;font-family:inherit}
article h1{font-size:1.7rem}article h2{margin-top:1.8em;border-bottom:1px solid var(--border);padding-bottom:.3em}
table{border-collapse:collapse;width:100%;font-size:.95rem}th,td{border:1px solid var(--border);padding:6px 10px;text-align:left}
blockquote{border-left:3px solid var(--accent);margin-left:0;padding-left:1em;color:var(--muted)}
audio{width:100%;margin:10px 0}footer{color:var(--muted);font-size:.9rem;margin-top:60px}
"""

def page(title, body):
    return f"<!DOCTYPE html><html lang='zh-CN'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>{title}</title><style>{CSS}</style></head><body><div class='wrap'>{body}</div></body></html>"

if DIST.exists(): shutil.rmtree(DIST)
(DIST / "episodes").mkdir(parents=True)
(DIST / "audio").mkdir()

search_index = []
cards = []
for e in eps:
    notes_md = (ROOT / e["notes"]).read_text(encoding="utf-8")
    html = markdown.markdown(notes_md, extensions=["tables", "toc"])
    audio_html = ""
    if e.get("audio"):
        shutil.copy(ROOT / e["audio"], DIST / e["audio"])
        audio_html = f"<div class='card'><div class='meta'>音频导读 · {e.get('audio_title','')}</div><audio controls preload='metadata' src='../{e['audio']}'></audio></div>"
    docs = "".join(f"<li><a href='{d['url']}'>{d['title']}</a>（{d['year']}，{d['words']:,} 词）</li>" for d in e["docs"])
    body = f"<p><a href='../index.html'>← 全部期数</a></p><header><h1>{e['title']}</h1><p class='meta'>{e['date']} · {e['theme']}</p></header>{audio_html}<div class='card'><div class='meta'>本期原文</div><ul>{docs}</ul></div><article>{html}</article><footer>笔记为中文概括与拆解，原文版权归作者与出版方所有，请通过上方链接阅读全文。</footer>"
    slug = e.get("slug", e["date"])
    (DIST / "episodes" / f"{slug}.html").write_text(page(e["title"], body), encoding="utf-8")
    tags = "".join(f"<span class='tag'>{a}</span>" for a in e["authors"]) + f"<span class='tag'>{e['theme']}</span>"
    cards.append(f"<div class='card' data-search='{e['title']} {e['theme']} {' '.join(d['title'] for d in e['docs'])}'><div class='meta'>{e['date']}</div><h2 style='margin:.2em 0'><a href='episodes/{slug}.html'>{e['title']}</a></h2><p>{e['summary']}</p><p>{tags}</p></div>")
    search_index.append({"date": e["date"], "title": e["title"], "text": notes_md})

index_body = f"""<header><h1>芒格巴菲特精读库</h1><p>每天晨读、晚读各精选 3 篇 Buffett / Munger，详细中文精读笔记 + 音频导读。原文来自 <a href='https://advantageousdivergence.com/'>advantageousdivergence.com</a>。</p></header>
<input type='search' id='q' placeholder='搜索期数、主题、篇名…'>
<div id='list'>{''.join(cards)}</div>
<footer>笔记为中文概括与拆解，只引用少量短句；原文版权归作者与出版方所有。</footer>
<script>
const q=document.getElementById('q');q.addEventListener('input',()=>{{const v=q.value.trim().toLowerCase();
document.querySelectorAll('#list .card').forEach(c=>c.style.display=c.dataset.search.toLowerCase().includes(v)?'':'none');}});
</script>"""
(DIST / "index.html").write_text(page("芒格巴菲特精读库", index_body), encoding="utf-8")
(DIST / "search-index.json").write_text(json.dumps(search_index, ensure_ascii=False), encoding="utf-8")
print(f"built {len(eps)} episode(s) -> {DIST}")
