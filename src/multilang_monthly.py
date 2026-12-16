"""E243: Multi-language error check (B26) and monthly brand totals check (B25).

1. Multi-language (B26): compares MAE, factor, median bias and within-x2 between English (`en`) and non-English posts
   across all five platforms (plus Polish `pl` separately where n >= 20), using out-of-fold predictions (`results_preds.csv`
   for TT/YT/X and `results_b_preds.csv` for FB/IG).
2. Monthly brand totals (B25): aggregates post views by (brand, calendar month) for groups with >= 5 posts on TT/YT/X,
   evaluating uncalibrated and fold-calibrated sum error (MAE, factor, % within x2, Kendall tau within months) vs Brand24
   reach totals on X.

Writes data/processed/multilang_monthly_numbers.json.
    .venv/bin/python src/multilang_monthly.py
"""
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import kendalltau
from sklearn.model_selection import GroupKFold

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eda_utils as eu, extra_models as em, fb_extend as fe, ig_transfer as ig, validation as va  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
L2 = np.log10(2)


def group_stats(y, p, brands):
    e = np.asarray(y) - np.asarray(p)
    mae, lo, hi = va.mae_ci(e, brands)
    return {
        "posts": int(len(y)),
        "brands": int(len(set(brands))),
        "MAE": round(float(mae), 3),
        "CI": [round(float(lo), 3), round(float(hi), 3)],
        "factor": round(float(10 ** mae), 2),
        "median_bias_under_pos": round(float(np.median(e)), 3),
        "within_x2": round(float((np.abs(e) < L2).mean()), 3),
    }


def main():
    raw = eu.load(ROOT).astype({"mention_id": str})
    f, meta = em.load(ROOT)
    r_idx = raw.loc[meta.index].reset_index(drop=True)
    pr_a = pd.read_csv(ROOT / "data/processed/results_preds.csv")
    pr_b = pd.read_csv(ROOT / "data/processed/results_b_preds.csv")

    # Align TT/YT/X predictions with raw metadata (exact row order in results_a.py)
    frames = {}
    for p in ["tiktok", "youtube", "twitter"]:
        sub_raw = r_idx[r_idx.platform == p].reset_index(drop=True)
        sub_pr = pr_a[pr_a.platform == p].reset_index(drop=True)
        assert len(sub_raw) == len(sub_pr)
        sub_raw["y"] = sub_pr["y"].values
        sub_raw["pred"] = sub_pr["pred"].values
        frames[p] = sub_raw

    # Align FB & IG predictions with raw language via mention_id
    lang_map = raw.set_index("mention_id")["language"]
    fb = fe.fb_frame(ROOT)
    fb = fb[fb.status == "ok"].dropna(subset=["y"]).reset_index(drop=True)
    fb_pr = pr_b[pr_b.platform == "facebook"].reset_index(drop=True)
    assert len(fb) == len(fb_pr)
    fb["pred"] = fb_pr["pred"].values
    fb["language"] = lang_map.reindex(fb.mention_id.astype(str)).values
    frames["facebook"] = fb

    r = ig.frame()
    r = r[(r.status == "ok") & r.views.notna() & r.likes.notna()].reset_index(drop=True)
    ig_pr = pr_b[pr_b.platform == "instagram"].reset_index(drop=True)
    assert len(r) == len(ig_pr)
    r["y"] = ig_pr["y"].values
    r["pred"] = ig_pr["pred"].values
    r["language"] = lang_map.reindex(r.mention_id.astype(str)).values
    frames["instagram"] = r

    # 1. Multi-language breakdown (B26)
    lang_out = {}
    for p, df in frames.items():
        df = df.copy()
        df["lang_norm"] = df["language"].fillna("unknown").astype(str).str.lower()
        en = df[df.lang_norm == "en"]
        non_en = df[df.lang_norm != "en"]
        pl = df[df.lang_norm == "pl"]
        rec = {
            "en": group_stats(en.y, en.pred, en.brand.values),
            "non_en": group_stats(non_en.y, non_en.pred, non_en.brand.values) if len(non_en) >= 10 else {"posts": int(len(non_en))},
            "non_en_share": round(float(len(non_en) / len(df)), 3),
        }
        if len(pl) >= 15:
            rec["polish_pl"] = group_stats(pl.y, pl.pred, pl.brand.values)
        lang_out[p] = rec

    # 2. Monthly brand totals (B25) on TT / YT / X
    monthly_out = {}
    for p in ["tiktok", "youtube", "twitter"]:
        df = frames[p].copy()
        df["month"] = pd.to_datetime(df["created_at"], errors="coerce", utc=True).dt.strftime("%Y-%m")
        df["true_views"] = 10.0 ** df["y"]
        df["pred_views"] = 10.0 ** df["pred"]
        df["b24_reach"] = df["b24_estimated_reach"].fillna(0).clip(lower=0)
        g = df.groupby(["brand", "month"]).agg(
            n=("y", "count"),
            true_sum=("true_views", "sum"),
            pred_sum=("pred_views", "sum"),
            b24_sum=("b24_reach", "sum"),
        ).reset_index()
        g = g[g.n >= 5].reset_index(drop=True)
        g["log_true"] = np.log10(g["true_sum"].clip(lower=1))
        g["log_pred"] = np.log10(g["pred_sum"].clip(lower=1))
        g["log_b24"] = np.log10(g["b24_sum"].clip(lower=1))

        # Brand-grouped 5-fold CV for single-scalar calibration shift + 80% conformal brand-month interval
        cal_pred = np.zeros(len(g))
        covered_80 = np.zeros(len(g), dtype=bool)
        half_widths = []
        for tr, te in GroupKFold(5).split(g, g["log_true"], g["brand"]):
            shift = float(np.median(g.iloc[tr]["log_true"] - g.iloc[tr]["log_pred"]))
            tr_res = np.abs((g.iloc[tr]["log_true"] - (g.iloc[tr]["log_pred"] + shift)).values)
            q80 = float(np.quantile(tr_res, 0.80))
            half_widths.append(q80)
            cal_pred[te] = g.iloc[te]["log_pred"].values + shift
            covered_80[te] = np.abs(g.iloc[te]["log_true"].values - cal_pred[te]) <= q80

        e_raw = g["log_true"].values - g["log_pred"].values
        e_cal = g["log_true"].values - cal_pred
        taus = []
        for _, mdf in g.groupby("month"):
            if len(mdf) >= 5:
                t, _ = kendalltau(mdf["log_true"], mdf["log_pred"])
                if np.isfinite(t):
                    taus.append(float(t))

        rec = {
            "brand_months_ge5": int(len(g)),
            "unique_brands": int(g["brand"].nunique()),
            "median_posts_per_brand_month": int(g["n"].median()),
            "uncalibrated_MAE": round(float(np.abs(e_raw).mean()), 3),
            "uncalibrated_factor": round(float(10 ** np.abs(e_raw).mean()), 2),
            "uncalibrated_median_bias": round(float(np.median(e_raw)), 3),
            "calibrated_MAE": round(float(np.abs(e_cal).mean()), 3),
            "calibrated_factor": round(float(10 ** np.abs(e_cal).mean()), 2),
            "calibrated_within_x2": round(float((np.abs(e_cal) < L2).mean()), 3),
            "conformal_80_coverage": round(float(covered_80.mean()), 3),
            "conformal_80_half_width_factor": round(float(10 ** np.mean(half_widths)), 2),
            "mean_monthly_kendall_tau": round(float(np.mean(taus)), 3) if taus else None,
        }
        if p == "twitter":
            e_b24 = g["log_true"].values - g["log_b24"].values
            rec["b24_reach_MAE"] = round(float(np.abs(e_b24).mean()), 3)
            rec["b24_reach_factor"] = round(float(10 ** np.abs(e_b24).mean()), 2)
            rec["b24_reach_within_x2"] = round(float((np.abs(e_b24) < L2).mean()), 3)
            rec["b24_reach_median_ratio_b24_over_true"] = round(float(10 ** (-np.median(e_b24))), 2)
        monthly_out[p] = rec

    out = {"multilanguage_b26": lang_out, "monthly_brand_totals_b25": monthly_out}
    dest = ROOT / "data/processed/multilang_monthly_numbers.json"
    dest.write_text(json.dumps(out, indent=1))
    print("wrote", dest)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
