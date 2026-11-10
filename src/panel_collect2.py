"""E234 step 3: collect paired posts for YouTube authors that link X in their /about.

For each matched channel: the last 20 YouTube videos (yt-dlp flat playlist: views, likes, comments, date) and up to 15
recent X posts (`from:<handle>` recent search, public_metrics). Writes data/manual/panel_posts2.csv (git-ignored); keys are
salted hashes of the handle. Budget guard: at most 300 X posts and $2.
"""
import hashlib, json, random, re, secrets, subprocess, sys, time, urllib.parse, urllib.request
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import eda_utils as eu

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "manual" / "panel_posts2.csv"
SALT = ROOT / "data" / "manual" / ".salt"
COLS = ["author_hash", "platform", "views", "likes", "comments", "shares", "posted_at", "source_field"]
MAX_X_POSTS = 400


def salt():
    if not SALT.exists():
        SALT.write_text(secrets.token_hex(16)); SALT.chmod(0o600)
    return SALT.read_text().strip()


def hkey(s):
    return hashlib.sha256(f"{salt()}:{s}".encode()).hexdigest()[:16]


def yt_videos(cid, n=20):
    out = subprocess.run([sys.executable, "-m", "yt_dlp", "--flat-playlist", "--dump-json",
                          f"https://www.youtube.com/channel/{cid}/videos", "--playlist-end", str(n)],
                         capture_output=True, text=True, timeout=600)
    rows = []
    for line in out.stdout.splitlines():
        try:
            j = json.loads(line)
        except Exception:
            continue
        rows.append({"views": j.get("view_count"), "likes": j.get("like_count"),
                     "comments": j.get("comment_count"), "shares": None,
                     "posted_at": j.get("upload_date") or j.get("timestamp"),
                     "source_field": "yt-dlp.view_count"})
    return rows


def x_posts(handle, limit, token, budget):
    q = urllib.parse.urlencode({"query": f"from:{handle} -is:retweet", "max_results": min(100, limit),
                                "tweet.fields": "public_metrics,created_at"})
    req = urllib.request.Request(f"https://api.x.com/2/tweets/search/recent?{q}",
                                 headers={"Authorization": f"Bearer {token}"})
    with urllib.request.urlopen(req, timeout=60) as r:
        d = json.load(r)
    rows = []
    for t in d.get("data", []):
        m = t.get("public_metrics", {})
        rows.append({"views": m.get("impression_count"), "likes": m.get("like_count"),
                     "comments": m.get("reply_count"), "shares": m.get("retweet_count"),
                     "posted_at": t.get("created_at"), "source_field": "public_metrics.impression_count"})
    budget.append(len(rows) * 0.005)
    return rows


def main():
    panel = pd.read_csv(ROOT / "data" / "manual" / "panel_candidates_yt2.csv", dtype=str)
    panel = panel[panel.x_link.fillna("").str.len() > 0]
    token = (ROOT / ".tools" / "x_token.txt").read_text().strip()
    buf, budget = [], []
    for r in panel.itertuples():
        m = re.search(r"(?:x|twitter)\.com/(?:#!/)?@?([A-Za-z0-9_]{2,30})", r.x_link)
        if not m:
            continue
        handle = m.group(1)
        key = hkey(handle)
        for row in yt_videos(r.channel_id):
            buf.append({"author_hash": key, "platform": "youtube", **row})
        time.sleep(1 + random.random())
        if sum(budget) < 2.2 and sum(1 for b in buf if b["platform"] == "twitter") < MAX_X_POSTS:
            try:
                for row in x_posts(handle, 10, token, budget):
                    buf.append({"author_hash": key, "platform": "twitter", **row})
            except Exception as e:  # noqa: BLE001
                print("x error", type(e).__name__, flush=True)
        pd.DataFrame(buf, columns=COLS).to_csv(OUT, index=False)
        print("author done, rows", len(buf), "x_spend", round(sum(budget), 2), flush=True)
        time.sleep(1 + random.random() * 2)
    pd.DataFrame(buf, columns=COLS).to_csv(OUT, index=False)
    print("finished rows", len(buf), "x_spend", round(sum(budget), 2))


if __name__ == "__main__":
    main()
