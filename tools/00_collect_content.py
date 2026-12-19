"""Collect story content for the website from the video project (chapters, sources, captions)."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
CH = ROOT.parent / "history_econ_channel"


def sources(md_path, start="SOURCES"):
    txt = (CH / md_path).read_text(encoding="utf-8")
    sec = txt.split(start, 1)[1]
    out = []
    for line in sec.splitlines():
        line = line.strip()
        if line.startswith("#"):
            if out:
                break
            continue
        if line.startswith("- "):
            item = line[2:]
            m = re.search(r"(https?://\S+)", item)
            url = m.group(1) if m else None
            text = re.sub(r"\s*[–-]\s*https?://\S+", "", item).strip() if url else item
            out.append({"text": text, "url": url})
        elif out and not line:
            continue
        elif out and line and not line.startswith("-"):
            break
    return out


def chapters(key, fname="chapters.txt"):
    out = []
    for line in (CH / "output" / key / fname).read_text(encoding="utf-8").splitlines():
        if line.strip():
            t, title = line.split(" ", 1)
            out.append({"t": t, "title": title})
    return out


stories = [
 {"slug": "lake-malawi", "date": "2026-12-18", "kicker": "Geography · Economy",
  "title": "Lake Malawi: the lake that breaks records",
  "summary": "Shared by three countries, 706 metres deep with a floor below sea level, up to a thousand fish species, and a border still in dispute. Every number comes from published data.",
  "youtube_id": "EKkGxV7Dq9g", "facebook_url": None, "reel": "assets/video/lake-malawi-reel.mp4",
  "length": "11:55", "reel_length": "1:18",
  "facts": [["29,600 km²", "surface area, larger than Rwanda"], ["706 m", "deep; the floor lies 232 m below sea level"],
            ["8,400 km³", "about 3× the water of Lake Victoria"], ["~1,000", "fish species (upper estimate)"],
            ["≥95%", "of its water lost in megadroughts 135,000–75,000 years ago"], ["70%+", "of the animal protein Malawians eat comes from lake fish"]],
  "chapters": chapters("lake_malawi_long"),
  "sources": sources("output/lake_malawi_long/upload_youtube.md")},
 {"slug": "kamuzu-banda", "date": "2026-12-18", "kicker": "History · Wealth",
  "title": "Kamuzu Banda's will: who got what?",
  "summary": "Malawi's first president left an estate valued at US$319.5 million in 1999. The will, the beneficiaries, the state lodges he willed away, and a farm the Supreme Court returned to the family who lost it, mapped.",
  "youtube_id": "4y_T1hGQWhE", "facebook_url": "https://www.facebook.com/reel/1113034598448241",
  "reel": "assets/video/kamuzu-banda-reel.mp4",
  "length": "10:41", "reel_length": "1:26",
  "facts": [["$319.5m", "estate value, 31 Aug 1999 (≈ $645m in 2026 dollars)"], ["12%", "of Malawi's GDP in 1999"],
            ["499,999", "of 500,000 Press Holdings shares held by Banda in 1970"], ["42.48%", "of Press Corporation owned by Press Trust (2025)"],
            ["35 / 20 / 17 / 10 / 18", "% split of business capital in the will copy"], ["5 Nov 2026", "Supreme Court: Tichitenji farm belongs to the Kaphwiti family"]],
  "chapters": chapters("banda_long", "chapters_smooth.txt"),
  "sources": sources("output/banda_long/upload_youtube_smooth.md")},
]
for s in stories:
    (ROOT / "content" / "stories" / f"{s['slug']}.json").write_text(json.dumps(s, indent=1, ensure_ascii=False), encoding="utf-8")
    print(s["slug"], len(s["chapters"]), "chapters,", len(s["sources"]), "sources")
