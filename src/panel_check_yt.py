"""E234 step 2: which YouTube authors (brand mentions) link an X account in their channel /about?

Top 60 YouTube authors by number of scored posts with views; reads the public /about page, extracts x.com/twitter.com
links. Writes data/manual/panel_candidates_yt2.csv (git-ignored).
"""
import sys, re, time, random, urllib.request, urllib.error
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import eda_utils as eu

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "manual" / "panel_candidates_yt2.csv"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"


def main():
    raw = eu.load(ROOT).astype({"mention_id": str})
    rr = pd.read_csv(ROOT / "data" / "processed" / "youtube_full_fetched.csv", dtype={"mention_id": str})
    ok = set(rr[(rr.status == "ok") & (rr.views > 0)].mention_id)
    y = raw[(raw.platform == "youtube") & raw.mention_id.isin(ok) & raw.author_url.notna()].copy()
    y["cid"] = y.author_url.str.extract(r"channel/([^/?#]+)")[0]
    top = y[y.cid.notna()].groupby("cid").size().sort_values(ascending=False).head(200)
    rows = []
    for cid, n in top.items():
        links = []
        try:
            req = urllib.request.Request(f"https://www.youtube.com/channel/{cid}/about",
                                         headers={"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})
            with urllib.request.urlopen(req, timeout=25) as r:
                html = r.read().decode("utf-8", "ignore")
            for m in re.finditer(r"https?://(?:www\.)?(?:x|twitter)\.com/[A-Za-z0-9_./?=&%-]+", html):
                links.append(m.group(0))
        except Exception:  # noqa: BLE001
            pass
        rows.append({"channel_id": cid, "yt_posts_with_views": int(n), "x_link": links[0] if links else ""})
        time.sleep(2 + random.random())
    pd.DataFrame(rows).to_csv(OUT, index=False)
    print("checked", len(rows), "with x link", int(sum(1 for r in rows if r["x_link"])))


if __name__ == "__main__":
    main()
