"""E242: Does cross-platform author history (YouTube -> X) reduce X view estimation error?

Uses the 51-author panel collected in E240 (`data/manual/panel_posts2.csv`, git-ignored, salted author hashes).
Evaluates author-grouped 5-fold CV on the X posts with views > 0, comparing:
1. Posting time (no reactions): panel median vs YouTube author median prior.
2. With likes + comments: ridge on X reactions alone vs ridge + YouTube author median prior (also tested with shares).
3. Transfer from Brand24 X+YT ridge: base prediction vs shrunk residual correction using YouTube author median.
All MAE differences carry paired author-bootstrap 95% CIs (2,000 draws).

Writes data/processed/panel_prior_numbers.json (anonymized aggregates + anonymized scatter coordinates only).
    .venv/bin/python src/panel_prior.py
"""
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
import extra_models as em, fb_extend as fe  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
L2 = np.log10(2)


def paired_author_ci(e_base, e_new, authors, seed=42, B=2000):
    """Paired bootstrap over authors for diff = MAE(new) - MAE(base) (negative = improvement)."""
    rng = np.random.default_rng(seed)
    uniq = np.unique(authors)
    idx_by_a = [np.where(authors == a)[0] for a in uniq]
    obs_base = float(np.abs(e_base).mean())
    obs_new = float(np.abs(e_new).mean())
    diffs = []
    for _ in range(B):
        pick = rng.integers(0, len(uniq), size=len(uniq))
        ii = np.concatenate([idx_by_a[k] for k in pick])
        diffs.append(np.abs(e_new[ii]).mean() - np.abs(e_base[ii]).mean())
    lo, hi = np.quantile(diffs, [0.025, 0.975])
    return {
        "mae_base": round(obs_base, 3),
        "factor_base": round(float(10 ** obs_base), 2),
        "mae_with_yt": round(obs_new, 3),
        "factor_with_yt": round(float(10 ** obs_new), 2),
        "delta_mae": round(obs_new - obs_base, 3),
        "delta_ci_95": [round(float(lo), 3), round(float(hi), 3)],
        "significant": bool(hi < 0 or lo > 0),
        "within_x2_base": round(float((np.abs(e_base) < L2).mean()), 3),
        "within_x2_with_yt": round(float((np.abs(e_new) < L2).mean()), 3),
    }


def cv_predict(df, cols, y, groups, alpha=10.0):
    pred = np.zeros(len(df))
    for tr, te in GroupKFold(5).split(df, y, groups):
        if not cols:
            pred[te] = np.median(y[tr])
        else:
            m = make_pipeline(StandardScaler(), Ridge(alpha=alpha)).fit(df.iloc[tr][cols], y[tr])
            pred[te] = m.predict(df.iloc[te][cols])
    return pred


def main():
    p = pd.read_csv(ROOT / "data/manual/panel_posts2.csv")
    yt = p[(p.platform == "youtube") & (p.views > 0)].copy()
    yt["y"] = np.log10(yt.views)
    yt_stats = yt.groupby("author_hash")["y"].agg(yt_med="median", yt_n="count")

    x = p[(p.platform == "twitter") & (p.views > 0)].copy()
    x["y"] = np.log10(x.views)
    x["log_likes"] = np.log1p(x.likes.fillna(0).clip(lower=0))
    x["log_comments"] = np.log1p(x.comments.fillna(0).clip(lower=0))
    x["log_shares"] = np.log1p(x.shares.fillna(0).clip(lower=0))
    x = x.merge(yt_stats, on="author_hash", how="inner").reset_index(drop=True)

    y = x.y.values
    g = x.author_hash.values

    # 1. Posting time (no reactions): median vs YouTube author median
    p_med = cv_predict(x, [], y, g)
    p_yt_only = cv_predict(x, ["yt_med"], y, g, alpha=1.0)

    # 2. With likes + comments: in-panel ridge vs + yt_med
    p_lc = cv_predict(x, ["log_likes", "log_comments"], y, g, alpha=1.0)
    p_lc_yt = cv_predict(x, ["log_likes", "log_comments", "yt_med"], y, g, alpha=1.0)

    # 3. With likes + comments + shares: in-panel ridge vs + yt_med
    p_lcs = cv_predict(x, ["log_likes", "log_comments", "log_shares"], y, g, alpha=1.0)
    p_lcs_yt = cv_predict(x, ["log_likes", "log_comments", "log_shares", "yt_med"], y, g, alpha=1.0)

    # 4. Transfer model trained on Brand24 export (X + YT ridge on likes + comments) + YouTube author prior
    f, meta = em.load(ROOT)
    m2 = meta.platform.isin(["twitter", "youtube"]).values
    src = fe.ridge().fit(f[m2][fe.C2].fillna(0), meta.y[m2])
    x["base_pred"] = src.predict(x[fe.C2])
    p_tr_base = x["base_pred"].values
    p_tr_cal = cv_predict(x, ["base_pred"], y, g, alpha=1.0)
    p_tr_yt = cv_predict(x, ["base_pred", "yt_med"], y, g, alpha=1.0)

    # Anonymized author-level summary coordinates for scatter plot (no hashes or handles)
    x_author = x.groupby("author_hash").agg(x_med=("y", "median"), x_n=("y", "count"), yt_med=("yt_med", "first"), yt_n=("yt_n", "first"))
    pts = [
        {"yt_med": round(float(r.yt_med), 3), "x_med": round(float(r.x_med), 3), "yt_n": int(r.yt_n), "x_n": int(r.x_n)}
        for r in x_author.sort_values("yt_med").itertuples()
    ]

    out = {
        "n_authors": int(x.author_hash.nunique()),
        "n_x_posts": int(len(x)),
        "n_yt_posts": int(yt[yt.author_hash.isin(x.author_hash)].shape[0]),
        "spearman_author_medians": round(float(x_author["yt_med"].corr(x_author["x_med"], method="spearman")), 3),
        "posting_time_no_reactions": paired_author_ci(y - p_med, y - p_yt_only, g),
        "with_likes_comments": paired_author_ci(y - p_lc, y - p_lc_yt, g),
        "with_likes_comments_shares": paired_author_ci(y - p_lcs, y - p_lcs_yt, g),
        "transfer_b24_ridge_raw_vs_yt_cal": paired_author_ci(y - p_tr_base, y - p_tr_yt, g),
        "transfer_b24_ridge_cal_vs_yt_cal": paired_author_ci(y - p_tr_cal, y - p_tr_yt, g),
        "anonymized_author_points": pts,
    }
    dest = ROOT / "data/processed/panel_prior_numbers.json"
    dest.write_text(json.dumps(out, indent=1))
    print("wrote", dest)
    summary = {k: v for k, v in out.items() if k != "anonymized_author_points"}
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
