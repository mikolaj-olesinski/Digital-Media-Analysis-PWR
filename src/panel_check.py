"""E234 step 1: which X authors also have a YouTube channel (same @handle)? Local list, no names committed.

Reads the X authors with at least one post that has a re-read view count, takes the top 60 by posts, checks
youtube.com/@handle and writes data/manual/panel_candidates.csv (git-ignored).
"""
import sys, re, time, random, urllib.request, urllib.error
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import eda_utils as eu

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "manual" / "panel_candidates.csv"
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/140.0 Safari/537.36"


def main():
    raw = eu.load(ROOT).astype({"mention_id": str})
    rr = pd.read_csv(ROOT / "data" / "processed" / "x_full_fetched.csv", dtype={"mention_id": str})
    ok = set(rr[(rr.status == "ok") & (rr.views > 0)].mention_id)
    x = raw[(raw.platform == "twitter") & raw.mention_id.isin(ok) & raw.author_url.notna()].copy()
    x["handle"] = x.author_url.str.extract(r"twitter\.com/(?:@)?([^/?#]+)")[0].str.lower()
    x = x[x.handle.notna()]
    top = x.groupby("handle").size().sort_values(ascending=False).head(60)
    rows = []
    for h, n in top.items():
        try:
            req = urllib.request.Request(f"https://www.youtube.com/@{h}", headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=25) as r:
                html = r.read().decode("utf-8", "ignore")
            ok_yt = "channelId" in html
        except urllib.error.HTTPError:
            ok_yt = False
        except Exception:
            ok_yt = False
        rows.append({"handle": h, "x_posts_with_views": int(n), "youtube_channel": bool(ok_yt)})
        time.sleep(2 + random.random())
    pd.DataFrame(rows).to_csv(OUT, index=False)
    print("checked", len(rows), "with youtube", int(sum(r["youtube_channel"] for r in rows)))


if __name__ == "__main__":
    main()
