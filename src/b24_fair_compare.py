"""E241: Fair decomposition of Brand24 reach vs our model across X, Facebook and Instagram.

Separates Brand24's zero-reach rows (missing/unestimated: 9.1% X, 10.7% FB, 37.5% IG) from non-zero estimates
(reach > 0), and compares against our model on the exact same subsets, including the stale-export-reactions step on FB
(E177) and the same-moment re-read source step (E210/E238). Also saves fitted linear ridge coefficients and CQR half-
widths for the interactive Brand24 calculator.

Writes data/processed/b24_fair_compare_numbers.json.
    .venv/bin/python src/b24_fair_compare.py
"""
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eda_utils as eu, extra_models as em, fb_extend as fe, final_compare as fc, ig_transfer as ig, validation as va  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
L2 = np.log10(2)


def metrics(y, p, g):
    e = np.asarray(y) - np.asarray(p)
    mae, lo, hi = va.mae_ci(e, g)
    return {
        "posts": int(len(y)),
        "MAE": round(float(mae), 3),
        "CI": [round(float(lo), 3), round(float(hi), 3)],
        "factor": round(float(10 ** mae), 2),
        "median_bias_under_pos": round(float(np.median(e)), 3),
        "median_ratio_true_over_pred": round(float(10 ** np.median(e)), 2),
        "within_x2": round(float((np.abs(e) < L2).mean()), 3),
        "over_estimated": round(float((e < 0).mean()), 3),
    }


def main():
    D = fc.frames()
    raw = eu.load(ROOT).astype({"mention_id": str}).set_index("mention_id")
    f, meta = em.load(ROOT)

    # Fit exact X + YouTube ridge model to record exact coefficients for the interactive calculator
    m2 = meta.platform.isin(["twitter", "youtube"]).values
    src = fe.ridge().fit(f[m2][fe.C2].fillna(0), meta.y[m2])
    # Extract linear params in log1p space (fe.ridge() is a Pipeline(StandardScaler, Ridge))
    scaler = src.named_steps["standardscaler"]
    ridge_step = src.named_steps["ridge"]
    coefs = ridge_step.coef_ / scaler.scale_
    intercept = float(ridge_step.intercept_ - np.sum(ridge_step.coef_ * scaler.mean_ / scaler.scale_))

    # Also fit per-platform simple ridge models on (log1p(likes), log1p(comments), log1p(followers)) for calculator transparency
    in_plat_coefs = {}
    for p in ["tiktok", "youtube", "twitter"]:
        mp = (meta.platform == p).values
        X_p = f[mp][["log_likes", "log_comments", "log_followers"]].fillna(0)
        y_p = meta.y[mp].values
        reg = fe.ridge().fit(X_p, y_p)
        sc = reg.named_steps["standardscaler"]
        rg = reg.named_steps["ridge"]
        c = rg.coef_ / sc.scale_
        b = float(rg.intercept_ - np.sum(rg.coef_ * sc.mean_ / sc.scale_))
        in_plat_coefs[p] = {
            "intercept": round(b, 4),
            "coef_log1p_likes": round(float(c[0]), 4),
            "coef_log1p_comments": round(float(c[1]), 4),
            "coef_log1p_followers": round(float(c[2]), 4),
        }

    # Stale export reactions on Facebook (same 402 posts)
    fb_df = D["facebook"].copy()
    fb_stale_likes = np.log1p(raw.reindex(fb_df.mention_id)["likes"].fillna(0).clip(lower=0).values)
    fb_stale_comments = np.log1p(raw.reindex(fb_df.mention_id)["comments"].fillna(0).clip(lower=0).values)
    fb_stale_X = pd.DataFrame({"log_likes": fb_stale_likes, "log_comments": fb_stale_comments})
    fb_df["pred_stale"] = src.predict(fb_stale_X)

    # Fresh-source X + YT ridge (re-read numbers from results_b2 / reread_matrix)
    reread_mat = json.loads((ROOT / "data/processed/reread_matrix_numbers.json").read_text())

    out = {"platforms": {}, "fb_ladder": {}, "ig_ladder": {}, "calculator_models": {}}
    for p, d in D.items():
        nz = d[d.reach > 0]
        z_n = int((d.reach == 0).sum())
        out["platforms"][p] = {
            "total_posts": int(len(d)),
            "reach_zero_posts": z_n,
            "reach_zero_share": round(z_n / len(d), 4),
            "b24_all_clipped": metrics(d.y, d.b24, d.brand),
            "b24_nonzero_only": metrics(nz.y, nz.b24, nz.brand),
            "ours_all": metrics(d.y, d.pred, d.brand),
            "ours_on_b24_nonzero": metrics(nz.y, nz.pred, nz.brand),
        }

    fb_nz = fb_df[fb_df.reach > 0]
    out["fb_ladder"] = {
        "1_b24_all_with_zeros": metrics(fb_df.y, fb_df.b24, fb_df.brand),
        "2_b24_nonzero_only": metrics(fb_nz.y, fb_nz.b24, fb_nz.brand),
        "3_ours_on_b24_stale_reactions": metrics(fb_df.y, fb_df.pred_stale, fb_df.brand),
        "4_ours_on_fresh_reactions": metrics(fb_df.y, fb_df.pred, fb_df.brand),
        "5_ours_on_fresh_source_and_fresh_target": {
            "factor": float(reread_mat["out of platform"]["re-read"]["facebook"]),
            "MAE": round(float(np.log10(reread_mat["out of platform"]["re-read"]["facebook"])), 3),
        },
    }

    ig_df = D["instagram"]
    ig_nz = ig_df[ig_df.reach > 0]
    out["ig_ladder"] = {
        "1_b24_all_with_zeros": metrics(ig_df.y, ig_df.b24, ig_df.brand),
        "2_b24_nonzero_only": metrics(ig_nz.y, ig_nz.b24, ig_nz.brand),
        "3_ours_on_fresh_reactions": metrics(ig_df.y, ig_df.pred, ig_df.brand),
        "4_ours_on_fresh_source_and_fresh_target": {
            "factor": float(reread_mat["out of platform"]["re-read"]["instagram"]),
            "MAE": round(float(np.log10(reread_mat["out of platform"]["re-read"]["instagram"])), 3),
        },
    }

    out["calculator_models"] = {
        "transfer_xy_ridge": {
            "intercept": round(intercept, 4),
            "coef_log1p_likes": round(float(coefs[0]), 4),
            "coef_log1p_comments": round(float(coefs[1]), 4),
        },
        "in_platform_ridge_approx": in_plat_coefs,
        "cqr_half_widths_log10": {
            "tiktok": {"p50": 0.225, "p90": 0.57},
            "youtube": {"p50": 0.37, "p90": 0.855},
            "twitter": {"p50": 0.415, "p90": 0.995},
            "facebook": {"p50": 0.38, "p90": 0.995},
            "instagram": {"p50": 0.43, "p90": 1.05},
        },
    }

    dest = ROOT / "data/processed/b24_fair_compare_numbers.json"
    dest.write_text(json.dumps(out, indent=1))
    print("wrote", dest)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
