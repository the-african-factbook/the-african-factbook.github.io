"""Build the static site (GitHub Pages) from content/site.json and content/stories/*.json.
Run: ..\\history_econ_channel\\.venv\\Scripts\\python.exe tools/02_build_site.py
Add a story: drop a JSON in content/stories/ (same fields), its images in assets/img/<slug>/, re-run."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = json.loads((ROOT / "content" / "site.json").read_text(encoding="utf-8"))
STORIES = sorted((json.loads(p.read_text(encoding="utf-8")) for p in (ROOT / "content" / "stories").glob("*.json")),
                 key=lambda s: s["date"], reverse=True)
MARK = (ROOT / "assets" / "brand" / "mark_rust.svg").read_text(encoding="utf-8")
MARK = MARK[MARK.index("<svg"):].replace("<svg", '<svg class="mark" aria-hidden="true" focusable="false"', 1)
e = html.escape

ICONS = {
 "youtube": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M23 7.2a3 3 0 0 0-2.1-2.1C19 4.6 12 4.6 12 4.6s-7 0-8.9.5A3 3 0 0 0 1 7.2 31 31 0 0 0 .5 12a31 31 0 0 0 .5 4.8 3 3 0 0 0 2.1 2.1c1.9.5 8.9.5 8.9.5s7 0 8.9-.5a3 3 0 0 0 2.1-2.1 31 31 0 0 0 .5-4.8 31 31 0 0 0-.5-4.8zM9.7 15.1V8.9l5.8 3.1z"/></svg>',
 "facebook": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M13.5 22v-8.2h2.8l.4-3.2h-3.2V8.6c0-.9.3-1.6 1.6-1.6h1.7V4.1a23 23 0 0 0-2.5-.1c-2.5 0-4.2 1.5-4.2 4.3v2.3H7.3v3.2h2.8V22z"/></svg>',
 "x": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M17.8 3h3.2l-7 8 8.2 10h-6.4l-5-6.5L5 21H1.8l7.5-8.6L1.4 3H8l4.5 5.9zm-1.1 16.1h1.8L7.4 4.8H5.5z"/></svg>',
}


def social(cls=""):
    items = []
    for key, label in [("youtube", "YouTube"), ("facebook", "Facebook"), ("x", "X")]:
        s = SITE["social"][key]
        items.append(f'<a class="soc {cls}" href="{e(s["url"])}" rel="me noopener" target="_blank" aria-label="{label} {e(s["handle"])}">{ICONS[key]}<span>{e(s["handle"])}</span></a>')
    return "".join(items)


def page(title, body, rel="", desc=None, og_img="assets/brand/og_1200x630.png"):
    desc = desc or SITE["tagline"]
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{e(SITE['base_url'] + og_img)}">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{rel}assets/brand/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="{rel}assets/brand/favicon.png">
<link rel="stylesheet" href="{rel}assets/css/site.css">
</head>
<body>
<header class="top">
  <a class="brand" href="{rel}index.html" aria-label="The African Factbook, home">{MARK}<span class="word"><small>THE AFRICAN</small>FACTBOOK</span></a>
  <nav><a href="{rel}index.html#stories">Stories</a><a href="{rel}about.html">About</a><span class="nav-soc">{social("mini")}</span></nav>
</header>
<main>
{body}
</main>
<footer class="foot">
  <div class="foot-in">
    <div><strong>The African Factbook</strong><br>{e(SITE['tagline'])}</div>
    <div class="foot-soc">{social()}</div>
    <div class="fine">Maps and charts use open data: Natural Earth, Copernicus DEM and Sentinel-2 (© Copernicus), OCHA COD-AB, © OpenStreetMap contributors, World Bank WDI, FAO. Photos: Wikimedia Commons, credited where shown. © {SITE['year']} The African Factbook.</div>
  </div>
</footer>
</body>
</html>
"""


def story_card(s):
    return f"""<article class="card">
  <a href="stories/{s['slug']}.html" class="card-img"><img src="assets/img/{s['slug']}/thumb.png" alt="{e(s['title'])}" loading="lazy" width="1280" height="720"></a>
  <div class="card-body">
    <p class="kicker">{e(s['kicker'])}</p>
    <h3><a href="stories/{s['slug']}.html">{e(s['title'])}</a></h3>
    <p>{e(s['summary'])}</p>
    <p class="meta">Video {e(s['length'])} · Reel {e(s['reel_length'])} · {len(s['sources'])} sources</p>
  </div>
</article>"""


def build_index():
    cards = "\n".join(story_card(s) for s in STORIES)
    body = f"""
<section class="hero">
  <div class="hero-text">
    <p class="kicker">History · Economics · Data</p>
    <h1>{e(SITE['tagline'])}.</h1>
    <p class="lead">{e(SITE['intro'])}</p>
    <div class="cta">{social("btn")}</div>
  </div>
  <div class="hero-art"><img src="assets/brand/hero_africa.png" alt="Map of Africa" width="900" height="900"></div>
</section>
<section id="stories" class="wrap">
  <h2 class="sec">Stories</h2>
  <div class="grid">{cards}</div>
</section>
<section class="wrap how">
  <h2 class="sec">How we work</h2>
  <div class="three">
    <div><h3>Real data</h3><p>Every chart and map is drawn from published datasets: elevation models, satellite images, government and international statistics.</p></div>
    <div><h3>Sources on screen</h3><p>Each claim carries its source in the video and on this site. Where sources disagree or a document cannot be verified, we say so.</p></div>
    <div><h3>Made in code</h3><p>Animations are built in Python, so every number on screen comes straight from the data, not from a designer's guess.</p></div>
  </div>
</section>"""
    (ROOT / "index.html").write_text(page(SITE["name"] + " · " + SITE["tagline"], body), encoding="utf-8")


def build_story(s):
    rel = "../"
    yt = s.get("youtube_id")
    if yt:
        player = f'<div class="yt"><iframe src="https://www.youtube-nocookie.com/embed/{e(yt)}" title="{e(s["title"])}" allow="accelerometer; encrypted-media; picture-in-picture" allowfullscreen loading="lazy"></iframe></div>'
        chap_link = lambda c: f'https://www.youtube.com/watch?v={yt}&t={sum(int(x) * 60 ** i for i, x in enumerate(reversed(c["t"].split(":"))))}s'
    else:
        player = f'<div class="soon"><p>The full {e(s["length"])} video is coming to YouTube.</p><a class="soc btn" href="{e(SITE["social"]["youtube"]["url"])}" target="_blank" rel="noopener">{ICONS["youtube"]}<span>Subscribe {e(SITE["social"]["youtube"]["handle"])}</span></a></div>'
        chap_link = None
    chaps = "".join(f'<li><span class="t">{e(c["t"])}</span> ' + (f'<a href="{e(chap_link(c))}" target="_blank" rel="noopener">{e(c["title"])}</a>' if chap_link else e(c["title"])) + "</li>" for c in s["chapters"])
    facts = "".join(f'<div class="fact"><b>{e(a)}</b><span>{e(b)}</span></div>' for a, b in s["facts"])
    stills = sorted((ROOT / "assets" / "img" / s["slug"]).glob("still_*.jpg"))
    gallery = "".join(f'<a href="{rel}assets/img/{s["slug"]}/{p.name}" target="_blank"><img src="{rel}assets/img/{s["slug"]}/{p.name}" alt="Frame from the video" loading="lazy" width="1280" height="720"></a>' for p in stills)
    srcs = "".join(f'<li>{e(x["text"])}' + (f' <a href="{e(x["url"])}" target="_blank" rel="noopener">link</a>' if x["url"] else "") + "</li>" for x in s["sources"])
    body = f"""
<article class="story wrap">
  <header class="story-head">
    <p class="kicker">{e(s['kicker'])} · {e(s['date'])}</p>
    <h1>{e(s['title'])}</h1>
    <p class="lead">{e(s['summary'])}</p>
  </header>
  <section class="watch">
    <div class="reel"><video controls preload="metadata" playsinline poster="{rel}assets/img/{s['slug']}/reel_poster.jpg"><source src="{rel}{e(s['reel'])}" type="video/mp4"></video><p class="meta">Reel · {e(s['reel_length'])}</p></div>
    <div class="facts">{facts}</div>
  </section>
  <section><h2 class="sec">Full video</h2>{player}</section>
  <section><h2 class="sec">Chapters</h2><ol class="chapters">{chaps}</ol></section>
  <section><h2 class="sec">From the video</h2><div class="gallery">{gallery}</div></section>
  <section><h2 class="sec">Sources</h2><ol class="sources">{srcs}</ol>
  <p class="note">Spotted an error? Tell us through any of our pages and we will correct it and note the change here.</p></section>
</article>"""
    (ROOT / "stories" / f"{s['slug']}.html").write_text(page(s["title"] + " · " + SITE["name"], body, rel=rel, desc=s["summary"],
                                                                og_img=f"assets/img/{s['slug']}/thumb.png"), encoding="utf-8")


def build_about():
    body = f"""
<article class="wrap prose">
  <p class="kicker">About</p>
  <h1>{e(SITE['name'])}</h1>
  <p class="lead">{e(SITE['about'])}</p>
  <h2 class="sec">What we publish</h2>
  <p>Each story comes as a short reel for Facebook and a longer documentary on YouTube, with chapters and a full source list here.</p>
  <h2 class="sec">Standards</h2>
  <ul>
    <li>Only claims we can source. The source is on screen and listed on the story page.</li>
    <li>Where sources conflict, we give the range or say which source we follow.</li>
    <li>Documents we cannot verify are labelled as such.</li>
    <li>Corrections are made openly and noted on the story page.</li>
  </ul>
  <h2 class="sec">How the visuals are made</h2>
  <p>Maps, charts and animations are generated in Python from open data: Natural Earth boundaries, the Copernicus elevation model, Sentinel-2 satellite images, OpenStreetMap, World Bank and FAO statistics. Photos come from Wikimedia Commons under open licences and are credited.</p>
  <h2 class="sec">Follow</h2>
  <div class="cta">{social("btn")}</div>
</article>"""
    (ROOT / "about.html").write_text(page("About · " + SITE["name"], body), encoding="utf-8")


(ROOT / "stories").mkdir(exist_ok=True)
build_index()
for s in STORIES:
    build_story(s)
build_about()
(ROOT / ".nojekyll").write_text("", encoding="utf-8")
print("built:", ["index.html", "about.html"] + [f"stories/{s['slug']}.html" for s in STORIES])
