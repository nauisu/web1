"""조용한 페이지 블로그 생성기 — python3 blog/_build.py (저장소 루트에서)
원고: blog/_src/<YYYY-MM-DD>.json  →  결과: blog/index.html, blog/posts/<날짜>.html, blog/feed.xml, blog/sitemap.xml
(밑줄로 시작하는 파일·폴더는 GitHub Pages에 공개되지 않는다.)

원고 형식:
{"date":"2026-12-07","title":"검색 키워드가 앞에 오는 제목 30자 안팎","description":"검색 결과에 보일 요약 80~120자",
 "tags":["태그",...], "cover":"quietpage/2026-12-07/post_009_01.jpg (저장소 루트 기준, 선택)",
 "blocks":[ {"part":"scene","text":"도입 장면 한 문단"},
            {"part":"text","paras":["문단","문단"]},
            {"part":"h","text":"소제목"},
            {"part":"quote","text":"글귀 한 줄\n두 줄","by":"(선택)"},
            {"part":"card","src":"quietpage/…jpg","alt":"이미지 설명"},
            {"part":"cards","srcs":["quietpage/…_01.jpg",...],"alt":"카드 묶음 설명"},
            {"part":"list","title":"(선택)","items":["항목",...]},
            {"part":"letter","to":"받는 사람","text":"건네는 말"},
            {"part":"ask","text":"마무리 질문 한 줄"} ]}
"""
import json, os, glob, html, datetime, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BLOG = os.path.join(ROOT, "blog")
SITE = "https://nauisu.github.io/web1"
BASE = SITE + "/blog"
NAME = "조용한 페이지"
TAGLINE = "일상 장면으로 쓰는 짧은 에세이"
INSTA = "https://www.instagram.com/thequietpage.kr/"
PARTS = {"scene", "text", "h", "quote", "card", "cards", "list", "letter", "ask"}

e = lambda s: html.escape(str(s or ""))
br = lambda s: "<br>".join(e(x) for x in str(s or "").split("\n"))

def img(src, alt, rel="../../"):
    return f'<img src="{rel}{e(src)}" alt="{e(alt)}" loading="lazy" width="1080" height="1350">'

def block(b):
    p = b.get("part")
    if p == "scene": return f'<p class="scene">{br(b["text"])}</p>'
    if p == "text": return "".join(f"<p>{br(t)}</p>" for t in b["paras"])
    if p == "h": return f'<h2>{e(b["text"])}</h2>'
    if p == "quote":
        cite = "<cite>— " + e(b.get("by")) + "</cite>" if b.get("by") else ""
        return f'<blockquote><p>{br(b["text"])}</p>{cite}</blockquote>'
    if p == "card": return f'<figure class="card">{img(b["src"], b.get("alt"))}</figure>'
    if p == "cards": return f'<div class="cards" role="group" aria-label="{e(b.get("alt"))}">{"".join(img(s, b.get("alt")) for s in b["srcs"])}</div><p class="hint">옆으로 넘겨 보세요</p>'
    if p == "list": return (f'<h3>{e(b["title"])}</h3>' if b.get("title") else "") + "<ul>" + "".join(f"<li>{e(i)}</li>" for i in b["items"]) + "</ul>"
    if p == "letter": return f'<aside class="letter"><b>{e(b.get("to"))}에게</b><p>{br(b["text"])}</p></aside>'
    if p == "ask": return f'<p class="ask">{br(b["text"])}</p>'
    raise SystemExit(f"모르는 부품: {p}")

CSS = """:root{color-scheme:light dark;--bg:#f7f4ee;--ink:#1d1b18;--sub:#6b665e;--line:#e3ddd2;--card:#efe9df;--acc:#1e4d3b}
@media (prefers-color-scheme:dark){:root{--bg:#141412;--ink:#ebe8e1;--sub:#a29d93;--line:#2a2925;--card:#1d1c19;--acc:#8fcbb0}}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:18px/1.9 'Noto Serif KR',serif;word-break:keep-all;overflow-wrap:break-word}
a{color:var(--acc)}
.wrap{max-width:680px;margin:0 auto;padding:0 20px}
header.top{border-bottom:1px solid var(--line);padding:22px 0}
header.top a{color:inherit;text-decoration:none;font-weight:700;font-size:19px}
header.top span{display:block;font:14px/1.5 'Noto Sans KR',sans-serif;color:var(--sub)}
article{padding:44px 0 24px}
.date{font:14px 'Noto Sans KR',sans-serif;color:var(--sub)}
h1{font-size:clamp(26px,6vw,34px);line-height:1.4;margin:8px 0 28px;text-wrap:balance}
h2{font-size:22px;line-height:1.5;margin:44px 0 12px}
h3{font:700 17px 'Noto Sans KR',sans-serif;margin:28px 0 6px}
p{margin:0 0 22px}
.scene{font-size:20px;line-height:1.85}
blockquote{margin:34px 0;padding:26px 24px;background:var(--card);border-radius:4px;font-size:21px;line-height:1.75;font-weight:700}
blockquote p{margin:0}blockquote cite{display:block;margin-top:10px;font:400 14px 'Noto Sans KR',sans-serif;color:var(--sub);font-style:normal}
figure{margin:30px 0}img{width:100%;height:auto;display:block;border-radius:4px;background:var(--card)}
.cards{display:flex;gap:10px;overflow-x:auto;scroll-snap-type:x mandatory;margin:30px 0 4px}
.cards img{flex:0 0 82%;width:82%;min-width:0;scroll-snap-align:start}.hint{font:13px 'Noto Sans KR',sans-serif;color:var(--sub)}
ul{padding-left:22px;margin:0 0 22px}li{margin:4px 0}
.letter{margin:34px 0;padding:22px 24px;border-left:3px solid var(--acc);background:var(--card)}
.letter b{font:700 15px 'Noto Sans KR',sans-serif;color:var(--acc)}.letter p{margin:8px 0 0}
.ask{margin-top:36px;font-weight:700}
.tags{font:14px 'Noto Sans KR',sans-serif;color:var(--sub)}
.more{border-top:1px solid var(--line);margin-top:36px;padding-top:22px;font-family:'Noto Sans KR',sans-serif}
.more h2{font-size:16px;margin:0 0 10px;color:var(--sub)}
.list a{display:grid;grid-template-columns:96px 1fr;gap:16px;padding:18px 0;border-bottom:1px solid var(--line);color:inherit;text-decoration:none}
.list a img{aspect-ratio:4/5;object-fit:cover}.list b{display:block;font-size:18px;line-height:1.5}
.list span{font:14px/1.6 'Noto Sans KR',sans-serif;color:var(--sub)}
footer{padding:36px 0 56px;font:14px/1.7 'Noto Sans KR',sans-serif;color:var(--sub)}
"""

def page(title, desc, body, canon, rel, og_img=None, ld=None, kind="website"):
    return f"""<!DOCTYPE html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}"><link rel="canonical" href="{canon}">
<meta property="og:type" content="{kind}"><meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}"><meta property="og:url" content="{canon}">{f'<meta property="og:image" content="{og_img}">' if og_img else ''}
<meta property="og:site_name" content="{NAME}"><link rel="alternate" type="application/rss+xml" title="{NAME}" href="{BASE}/feed.xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Noto+Sans+KR:wght@400;700&family=Noto+Serif+KR:wght@400;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{rel}style.css">{f'<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>' if ld else ''}</head>
<body><div class="wrap"><header class="top"><a href="{rel}">{NAME}</a><span>{TAGLINE}</span></header>{body}
<footer>매일 짧은 글귀는 인스타그램 <a href="{INSTA}">@thequietpage.kr</a>에 올라옵니다.<br>© {NAME}</footer></div></body></html>"""

def load():
    posts = []
    for f in sorted(glob.glob(os.path.join(BLOG, "_src", "*.json"))):
        p = json.load(open(f, encoding="utf-8"))
        p["slug"] = os.path.splitext(os.path.basename(f))[0]
        for k in ("date", "title", "description", "blocks"):
            if not p.get(k): raise SystemExit(f"{f}: {k} 없음")
        bad = [b.get("part") for b in p["blocks"] if b.get("part") not in PARTS]
        if bad: raise SystemExit(f"{f}: 모르는 부품 {bad}")
        for b in p["blocks"]:
            for s in ([b["src"]] if b.get("src") else []) + b.get("srcs", []):
                if not os.path.exists(os.path.join(ROOT, s)): raise SystemExit(f"{f}: 이미지 없음 {s}")
        posts.append(p)
    return sorted(posts, key=lambda p: (p["date"], p["slug"]), reverse=True)

def main():
    posts = load(); os.makedirs(os.path.join(BLOG, "posts"), exist_ok=True)
    open(os.path.join(BLOG, "style.css"), "w", encoding="utf-8").write(CSS)
    for i, p in enumerate(posts):
        url = f"{BASE}/posts/{p['slug']}.html"
        og = f"{SITE}/{p['cover']}" if p.get("cover") else None
        others = [q for q in posts if q is not p][:3]
        more = ('<nav class="more"><h2>다른 글</h2>' + "".join(f'<p><a href="{e(q["slug"])}.html">{e(q["title"])}</a></p>' for q in others) + "</nav>") if others else ""
        tags = f'<p class="tags">{" ".join("#" + e(t) for t in p.get("tags", []))}</p>' if p.get("tags") else ""
        body = f'<article><div class="date">{e(p["date"].replace("-", ". "))}</div><h1>{e(p["title"])}</h1>{"".join(block(b) for b in p["blocks"])}{tags}</article>{more}'
        ld = {"@context": "https://schema.org", "@type": "BlogPosting", "headline": p["title"], "description": p["description"], "datePublished": p["date"], "inLanguage": "ko", "url": url, "author": {"@type": "Organization", "name": NAME}, **({"image": og} if og else {})}
        open(os.path.join(BLOG, "posts", p["slug"] + ".html"), "w", encoding="utf-8").write(page(f'{p["title"]} | {NAME}', p["description"], body, url, "../", og, ld, "article"))
    items = "".join(f'<a href="posts/{e(p["slug"])}.html">{img(p["cover"], p["title"], "../") if p.get("cover") else "<span></span>"}<div><span>{e(p["date"].replace("-", ". "))}</span><b>{e(p["title"])}</b><span>{e(p["description"])}</span></div></a>' for p in posts)
    open(os.path.join(BLOG, "index.html"), "w", encoding="utf-8").write(page(f"{NAME} — {TAGLINE}", f"{TAGLINE}. 지친 하루 끝에 꺼내 읽는 글.", f'<div class="list">{items or "<p>첫 글을 준비하고 있습니다.</p>"}</div>', f"{BASE}/", ""))
    now = datetime.datetime.now(datetime.timezone.utc).strftime("%a, %d %b %Y %H:%M:%S +0000")
    rss = "".join(f'<item><title>{e(p["title"])}</title><link>{BASE}/posts/{p["slug"]}.html</link><guid>{BASE}/posts/{p["slug"]}.html</guid><pubDate>{datetime.datetime.strptime(p["date"], "%Y-%m-%d").strftime("%a, %d %b %Y 00:00:00 +0900")}</pubDate><description>{e(p["description"])}</description></item>' for p in posts[:30])
    open(os.path.join(BLOG, "feed.xml"), "w", encoding="utf-8").write(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{NAME}</title><link>{BASE}/</link><description>{TAGLINE}</description><language>ko</language><lastBuildDate>{now}</lastBuildDate>{rss}</channel></rss>')
    sm = f"<url><loc>{BASE}/</loc></url>" + "".join(f'<url><loc>{BASE}/posts/{p["slug"]}.html</loc><lastmod>{p["date"]}</lastmod></url>' for p in posts)
    open(os.path.join(BLOG, "sitemap.xml"), "w", encoding="utf-8").write(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{sm}</urlset>')
    print(f"블로그 {len(posts)}편 생성: {BASE}/")

if __name__ == "__main__":
    main()
