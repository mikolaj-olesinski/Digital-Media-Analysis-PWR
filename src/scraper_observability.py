"""E244: Data Observability — automatic scraper anomaly & silent-zero monitor + view-error impact.

Two modes:
  1. Experiment & figures (default):
       .venv/bin/python src/scraper_observability.py
     Writes:
       - data/processed/scraper_observability_numbers.json
       - figures/scraper_observability_en.png
       - figures/scraper_observability_pl.png

  2. Standalone CLI audit on any Brand24-like CSV export:
       .venv/bin/python src/scraper_observability.py --audit path/to/export.csv
     Prints instant PASS / WARN / ALERT diagnostics per platform.
"""
import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager as fm
from sklearn.linear_model import Ridge
from sklearn.model_selection import GroupKFold

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/reach_samples_students.csv"
OUT_JSON = ROOT / "data/processed/scraper_observability_numbers.json"

# Brand24 editorial palette
PAPER = "#EFEBE1"
CARD = "#FBFAF6"
INK = "#141414"
INK2 = "#4A4740"
BLUE = "#2337FF"
LIME = "#C8F028"
ALERT = "#C83E2B"
WARN = "#D97706"
OK = "#15803D"
LINE = "#D6D0C3"

PCOL = {
    "tiktok": "#2A78D6",
    "youtube": "#EB6834",
    "twitter": "#1BAF7A",
    "facebook": "#C98500",
    "instagram": "#D55181",
}
PLAB = {
    "tiktok": "TikTok",
    "youtube": "YouTube",
    "twitter": "X",
    "facebook": "Facebook",
    "instagram": "Instagram",
}


def audit_dataframe(df: pd.DataFrame) -> dict:
    """Compute platform-level scraper observability checks and PASS/WARN/ALERT statuses."""
    df = df.copy()
    df["dt"] = pd.to_datetime(df["created_at"], errors="coerce", utc=True)
    df["upd"] = pd.to_datetime(df["metrics_updated_at"], errors="coerce", utc=True)
    df["month"] = df["dt"].dt.strftime("%Y-%m")
    df["lag_days"] = (df["upd"] - df["dt"]).dt.total_seconds() / 86400.0

    platforms = {}
    alerts = []
    for p in ["tiktok", "youtube", "twitter", "facebook", "instagram"]:
        g = df[df["platform"] == p]
        if len(g) == 0:
            continue
        n = int(len(g))
        l0 = g["likes"] == 0
        c0 = g["comments"] == 0
        v1k = g["view_count"] >= 1000
        v10k = g["view_count"] >= 10000
        l100 = g["likes"] >= 100
        c_pos = g["comments"] > 0
        s_pos = g["shares"] > 0
        f10k = g["author_followers"] >= 10000
        r0 = g["b24_estimated_reach"] == 0

        rate_l0_v1k = float((l0 & v1k).sum() / v1k.sum()) if v1k.sum() >= 10 else None
        rate_l0_v10k = float((l0 & v10k).sum() / v10k.sum()) if v10k.sum() >= 10 else None
        rate_c0_l100 = float((c0 & l100).sum() / l100.sum()) if l100.sum() >= 10 else None
        rate_l0_cpos = float((l0 & c_pos).sum() / c_pos.sum()) if c_pos.sum() >= 10 else None
        rate_l0_spos = float((l0 & s_pos).sum() / s_pos.sum()) if s_pos.sum() >= 10 else None
        rate_l0_f10k = float((l0 & f10k).sum() / f10k.sum()) if f10k.sum() >= 10 else None
        rate_v_na = float(g["view_count"].isna().mean())
        rate_c_na = float(g["comments"].isna().mean())
        rate_f_na = float(g["author_followers"].isna().mean())
        rate_r0 = float(r0.mean())
        med_lag = float(g["lag_days"].median()) if g["lag_days"].notna().any() else None

        pos_vl = (g["view_count"] > 0) & (g["likes"] > 0)
        med_vpl = float((g.loc[pos_vl, "view_count"] / g.loc[pos_vl, "likes"]).median()) if pos_vl.sum() >= 10 else None

        # Rule-based severity engine
        checks = []
        if rate_l0_v1k is not None:
            st = "ALERT" if rate_l0_v1k >= 0.10 else ("WARN" if rate_l0_v1k >= 0.03 else "PASS")
            checks.append(("likes==0 | views>=1k", round(rate_l0_v1k, 4), int((l0 & v1k).sum()), int(v1k.sum()), st))
        if rate_c0_l100 is not None:
            st = "ALERT" if rate_c0_l100 >= 0.50 else ("WARN" if rate_c0_l100 >= 0.15 else "PASS")
            checks.append(("comments==0 | likes>=100", round(rate_c0_l100, 4), int((c0 & l100).sum()), int(l100.sum()), st))
        if rate_l0_cpos is not None:
            st = "ALERT" if rate_l0_cpos >= 0.10 else ("WARN" if rate_l0_cpos >= 0.03 else "PASS")
            checks.append(("likes==0 | comments>0", round(rate_l0_cpos, 4), int((l0 & c_pos).sum()), int(c_pos.sum()), st))
        if rate_r0 >= 0.25:
            checks.append(("b24_reach==0", round(rate_r0, 4), int(r0.sum()), n, "ALERT"))
        elif rate_r0 >= 0.08:
            checks.append(("b24_reach==0", round(rate_r0, 4), int(r0.sum()), n, "WARN"))
        else:
            checks.append(("b24_reach==0", round(rate_r0, 4), int(r0.sum()), n, "PASS"))

        if p in ("tiktok", "youtube", "twitter"):
            st = "ALERT" if rate_v_na >= 0.15 else ("WARN" if rate_v_na >= 0.03 else "PASS")
            checks.append(("view_count NaN", round(rate_v_na, 4), int(g["view_count"].isna().sum()), n, st))

        overall = "ALERT" if any(c[4] == "ALERT" for c in checks) else ("WARN" if any(c[4] == "WARN" for c in checks) else "PASS")
        for c in checks:
            if c[4] in ("ALERT", "WARN"):
                alerts.append({"platform": p, "check": c[0], "rate": c[1], "count": c[2], "denom": c[3], "severity": c[4]})

        platforms[p] = {
            "n": n,
            "status": overall,
            "likes_zero_rate": round(float(l0.mean()), 4),
            "likes_zero_given_views_1k": round(rate_l0_v1k, 4) if rate_l0_v1k is not None else None,
            "likes_zero_given_views_1k_counts": [int((l0 & v1k).sum()), int(v1k.sum())],
            "likes_zero_given_views_10k": round(rate_l0_v10k, 4) if rate_l0_v10k is not None else None,
            "likes_zero_given_views_10k_counts": [int((l0 & v10k).sum()), int(v10k.sum())],
            "comments_zero_given_likes_100": round(rate_c0_l100, 4) if rate_c0_l100 is not None else None,
            "comments_zero_given_likes_100_counts": [int((c0 & l100).sum()), int(l100.sum())],
            "likes_zero_given_comments_pos": round(rate_l0_cpos, 4) if rate_l0_cpos is not None else None,
            "likes_zero_given_comments_pos_counts": [int((l0 & c_pos).sum()), int(c_pos.sum())],
            "likes_zero_given_shares_pos": round(rate_l0_spos, 4) if rate_l0_spos is not None else None,
            "likes_zero_given_followers_10k": round(rate_l0_f10k, 4) if rate_l0_f10k is not None else None,
            "view_count_na_rate": round(rate_v_na, 4),
            "comments_na_rate": round(rate_c_na, 4),
            "followers_na_rate": round(rate_f_na, 4),
            "reach_zero_rate": round(rate_r0, 4),
            "median_crawl_lag_days": round(med_lag, 1) if med_lag is not None else None,
            "median_views_per_like": round(med_vpl, 1) if med_vpl is not None else None,
            "checks": [
                {"rule": r, "rate": rt, "flagged": fl, "denom": dn, "severity": sv}
                for (r, rt, fl, dn, sv) in checks
            ],
        }

    # Monthly incident timeline (2026-04 to 2026-08 main volume window)
    months = ["2026-04", "2026-05", "2026-06", "2026-07", "2026-08"]
    timeline = {}
    for p in ["youtube", "twitter", "tiktok", "facebook", "instagram"]:
        rows = []
        for m in months:
            gm = df[(df["platform"] == p) & (df["month"] == m)]
            v1k = gm["view_count"] >= 1000
            l0_v1k = float(((gm["likes"] == 0) & v1k).sum() / v1k.sum()) if v1k.sum() >= 10 else None
            pos_vl = (gm["view_count"] > 0) & (gm["likes"] > 0)
            vpl = float((gm.loc[pos_vl, "view_count"] / gm.loc[pos_vl, "likes"]).median()) if pos_vl.sum() >= 10 else None
            rows.append({
                "month": m,
                "n": int(len(gm)),
                "view_na_rate": round(float(gm["view_count"].isna().mean()), 4),
                "likes_zero_rate": round(float((gm["likes"] == 0).mean()), 4),
                "likes_zero_given_v1k": round(l0_v1k, 4) if l0_v1k is not None else None,
                "comments_zero_rate": round(float((gm["comments"] == 0).mean()), 4),
                "comments_na_rate": round(float(gm["comments"].isna().mean()), 4),
                "reach_zero_rate": round(float((gm["b24_estimated_reach"] == 0).mean()), 4),
                "median_vpl": round(vpl, 1) if vpl is not None else None,
            })
        timeline[p] = rows

    return {"platforms": platforms, "timeline_2026_04_to_08": timeline, "alerts": alerts}


def verify_and_quantify_impact(raw: pd.DataFrame) -> dict:
    """Verify silent zeros against fresh page reads and quantify view-estimation error impact."""
    yt_f = pd.read_csv(ROOT / "data/processed/youtube_full_fetched.csv")
    yt = raw[raw["platform"] == "youtube"].merge(
        yt_f[yt_f["status"] == "ok"], on="mention_id", suffixes=("_exp", "_fresh")
    )
    fb_f = pd.read_csv(ROOT / "data/processed/fb_all_fetched.csv")
    fb = raw[raw["platform"] == "facebook"].merge(
        fb_f[fb_f["status"] == "ok"], on="mention_id", suffixes=("_exp", "_fresh")
    )
    x_f = pd.read_csv(ROOT / "data/processed/x_full_fetched.csv")
    xdf = raw[raw["platform"] == "twitter"].merge(
        x_f[x_f["status"] == "ok"], on="mention_id", suffixes=("_exp", "_fresh")
    )

    # 1. Ground-truth verification of silent zeros (honest denominator = all ok fetched)
    yt_l0 = yt[yt["likes_exp"] == 0]
    yt_v1k_l0 = yt[(yt["view_count"] >= 1000) & (yt["likes_exp"] == 0)]
    yt_f10k_l0 = yt[(yt["author_followers"] >= 10000) & (yt["likes_exp"] == 0)]
    fb_l0 = fb[fb["likes_exp"] == 0]
    fb_c0 = fb[fb["comments_exp"] == 0]
    x_l0 = xdf[xdf["likes_exp"] == 0]

    verified = {
        "youtube_all_likes_zero": {
            "n_export_zero_ok": int(len(yt_l0)),
            "n_proven_positive_fresh": int((yt_l0["likes_fresh"] > 0).sum()),
            "false_zero_rate": round(float((yt_l0["likes_fresh"] > 0).mean()), 4),
            "median_fresh_likes_when_pos": round(float(yt_l0.loc[yt_l0["likes_fresh"] > 0, "likes_fresh"].median()), 1),
        },
        "youtube_views_ge_1k_likes_zero": {
            "n_export_zero_ok": int(len(yt_v1k_l0)),
            "n_proven_positive_fresh": int((yt_v1k_l0["likes_fresh"] > 0).sum()),
            "false_zero_rate": round(float((yt_v1k_l0["likes_fresh"] > 0).mean()), 4),
            "median_fresh_likes_when_pos": round(float(yt_v1k_l0.loc[yt_v1k_l0["likes_fresh"] > 0, "likes_fresh"].median()), 1),
        },
        "youtube_followers_ge_10k_likes_zero": {
            "n_export_zero_ok": int(len(yt_f10k_l0)),
            "n_proven_positive_fresh": int((yt_f10k_l0["likes_fresh"] > 0).sum()),
            "false_zero_rate": round(float((yt_f10k_l0["likes_fresh"] > 0).mean()), 4),
        },
        "facebook_likes_zero": {
            "n_export_zero_ok": int(len(fb_l0)),
            "n_proven_positive_fresh": int((fb_l0["likes_fresh"] > 0).sum()),
            "false_zero_rate": round(float((fb_l0["likes_fresh"] > 0).mean()), 4),
            "median_fresh_likes_when_pos": round(float(fb_l0.loc[fb_l0["likes_fresh"] > 0, "likes_fresh"].median()), 1),
        },
        "facebook_comments_zero": {
            "n_export_zero_ok": int(len(fb_c0)),
            "n_proven_positive_fresh": int((fb_c0["comments_fresh"] > 0).sum()),
            "false_zero_rate": round(float((fb_c0["comments_fresh"] > 0).mean()), 4),
            "median_fresh_comments_when_pos": round(float(fb_c0.loc[fb_c0["comments_fresh"] > 0, "comments_fresh"].median()), 1),
        },
        "x_likes_zero": {
            "n_export_zero_ok": int(len(x_l0)),
            "n_proven_positive_fresh": int((x_l0["likes_fresh"] > 0).sum()),
            "false_zero_rate": round(float((x_l0["likes_fresh"] > 0).mean()), 4),
        },
    }

    # 2. YouTube view-estimation recovery ladder (brand-grouped 5-fold CV, n=2249)
    yt_ev = yt[yt["view_count"].notna() & (yt["view_count"] > 0)].copy().reset_index(drop=True)
    yt_ev["y_exp"] = np.log10(yt_ev["view_count"])
    yt_ev["y_fresh"] = np.log10(yt_ev["views"].clip(1))

    flag_f10k = ((yt_ev["likes_exp"] == 0) & (yt_ev["author_followers"].fillna(0) >= 10000)).values
    flag_all0 = (yt_ev["likes_exp"] == 0).values

    X_exp = np.column_stack([np.log1p(yt_ev["likes_exp"].fillna(0)), np.log1p(yt_ev["comments_exp"].fillna(0))])
    X_fb = np.column_stack([np.log1p(yt_ev["comments_exp"].fillna(0)), np.log1p(yt_ev["author_followers"].fillna(0))])

    likes_sel16 = yt_ev["likes_exp"].fillna(0).copy()
    likes_sel16.loc[flag_f10k] = yt_ev.loc[flag_f10k, "likes_fresh"].fillna(0).values
    X_sel16 = np.column_stack([np.log1p(likes_sel16), np.log1p(yt_ev["comments_exp"].fillna(0))])

    likes_sel24 = yt_ev["likes_exp"].fillna(0).copy()
    likes_sel24.loc[flag_all0] = yt_ev.loc[flag_all0, "likes_fresh"].fillna(0).values
    X_sel24 = np.column_stack([np.log1p(likes_sel24), np.log1p(yt_ev["comments_exp"].fillna(0))])

    X_full = np.column_stack([np.log1p(yt_ev["likes_fresh"].fillna(0)), np.log1p(yt_ev["comments_fresh"].fillna(0))])

    gkf = GroupKFold(n_splits=5)
    preds = {k: np.zeros(len(yt_ev)) for k in ["naive", "route_f10k", "route_all0", "refetch_16", "refetch_24", "refetch_100"]}
    for tr, te in gkf.split(yt_ev, yt_ev["y_exp"], yt_ev["brand"]):
        tr_pos = tr[yt_ev["likes_exp"].iloc[tr].values > 0]
        m_naive = Ridge(1.0).fit(X_exp[tr], yt_ev["y_exp"].iloc[tr])
        m_clean = Ridge(1.0).fit(X_exp[tr_pos], yt_ev["y_exp"].iloc[tr_pos])
        m_fb = Ridge(1.0).fit(X_fb[tr], yt_ev["y_exp"].iloc[tr])
        m_s16 = Ridge(1.0).fit(X_sel16[tr], yt_ev["y_exp"].iloc[tr])
        m_s24 = Ridge(1.0).fit(X_sel24[tr], yt_ev["y_exp"].iloc[tr])
        m_full = Ridge(1.0).fit(X_full[tr], yt_ev["y_fresh"].iloc[tr])

        preds["naive"][te] = m_naive.predict(X_exp[te])
        preds["route_f10k"][te] = np.where(flag_f10k[te], m_fb.predict(X_fb[te]), m_naive.predict(X_exp[te]))
        preds["route_all0"][te] = np.where(flag_all0[te], m_fb.predict(X_fb[te]), m_clean.predict(X_exp[te]))
        preds["refetch_16"][te] = m_s16.predict(X_sel16[te])
        preds["refetch_24"][te] = m_s24.predict(X_sel24[te])
        preds["refetch_100"][te] = m_full.predict(X_full[te])

    # Brand-cluster bootstrap 95% CI helper
    rng = np.random.default_rng(42)
    brands_arr = yt_ev["brand"].values
    uniq_b = np.unique(brands_arr)
    b_idx = [np.where(brands_arr == b)[0] for b in uniq_b]

    def stats_for(pr, y_arr):
        e = np.abs(pr - y_arr)
        boot = []
        for _ in range(400):
            pick = rng.integers(0, len(b_idx), size=len(b_idx))
            idx = np.concatenate([b_idx[i] for i in pick])
            boot.append(e[idx].mean())
        lo, hi = np.quantile(boot, [0.025, 0.975])
        return {
            "mae_all": round(float(e.mean()), 4),
            "factor_all": round(float(10 ** e.mean()), 2),
            "ci_95_factor": [round(float(10 ** lo), 2), round(float(10 ** hi), 2)],
            "mae_flagged_f10k": round(float(e[flag_f10k].mean()), 4),
            "factor_flagged_f10k": round(float(10 ** e[flag_f10k].mean()), 2),
            "mae_all_likes_zero": round(float(e[flag_all0].mean()), 4),
            "factor_all_likes_zero": round(float(10 ** e[flag_all0].mean()), 2),
            "within_x2_all": round(float((e <= np.log10(2)).mean()), 4),
        }

    yt_ladder = {
        "n_posts": int(len(yt_ev)),
        "n_brands": int(len(uniq_b)),
        "flagged_f10k_share": round(float(flag_f10k.mean()), 4),
        "all_likes_zero_share": round(float(flag_all0.mean()), 4),
        "stages": {
            "naive_export": {"scrape_cost_pct": 0.0, **stats_for(preds["naive"], yt_ev["y_exp"].values)},
            "null_route_flagged": {"scrape_cost_pct": 0.0, **stats_for(preds["route_f10k"], yt_ev["y_exp"].values)},
            "null_route_all_zeros": {"scrape_cost_pct": 0.0, **stats_for(preds["route_all0"], yt_ev["y_exp"].values)},
            "selective_refetch_flagged_16pct": {"scrape_cost_pct": round(float(flag_f10k.mean() * 100), 1), **stats_for(preds["refetch_16"], yt_ev["y_exp"].values)},
            "selective_refetch_all_zeros_24pct": {"scrape_cost_pct": round(float(flag_all0.mean() * 100), 1), **stats_for(preds["refetch_24"], yt_ev["y_exp"].values)},
            "full_same_moment_refetch_100pct": {"scrape_cost_pct": 100.0, **stats_for(preds["refetch_100"], yt_ev["y_fresh"].values)},
        },
    }

    # 3. Facebook selective re-fetch ladder using exact X+YT transfer ridge (fe.ridge + reactions, matching E95/E177/E241)
    import sys as _sys
    _sys.path.insert(0, str(ROOT / "src"))
    import extra_models as em, fb_extend as fe

    f_all, meta_all = em.load(ROOT)
    m2 = meta_all.platform.isin(["twitter", "youtube"]).values
    m_xyt = fe.ridge().fit(f_all[m2][fe.C2].fillna(0).values, meta_all.y[m2].values)

    fb_ok = fb.copy()
    fb_ok["react_fresh"] = pd.to_numeric(fb_ok["reactions"], errors="coerce").fillna(
        pd.to_numeric(fb_ok["likes_fresh"], errors="coerce")
    ).fillna(0)
    fb_ok["comm_fresh"] = pd.to_numeric(fb_ok["comments_fresh"], errors="coerce").fillna(0)
    y_fb = np.log10(fb_ok["views"].clip(1).values)
    fb_l0_mask = (fb_ok["likes_exp"] == 0).values

    fb_stale_e = np.abs(m_xyt.predict(np.column_stack([
        np.log1p(fb_ok["likes_exp"].fillna(0)), np.log1p(fb_ok["comments_exp"].fillna(0))
    ])) - y_fb)
    # Re-fetch ONLY export likes==0 (24.4% of FB videos)
    fb_sel_l = fb_ok["likes_exp"].fillna(0).copy()
    fb_sel_l.loc[fb_l0_mask] = fb_ok.loc[fb_l0_mask, "react_fresh"].values
    fb_sel_c = fb_ok["comments_exp"].fillna(0).copy()
    fb_sel_c.loc[fb_l0_mask] = fb_ok.loc[fb_l0_mask, "comm_fresh"].values
    fb_sel_e = np.abs(m_xyt.predict(np.column_stack([np.log1p(fb_sel_l), np.log1p(fb_sel_c)])) - y_fb)
    # Fresh reactions only (comments kept dead as in export)
    fb_likes_only_e = np.abs(m_xyt.predict(np.column_stack([
        np.log1p(fb_ok["react_fresh"]), np.log1p(fb_ok["comments_exp"].fillna(0))
    ])) - y_fb)
    # Full fresh reactions + comments (exact E95/E241)
    fb_fresh_e = np.abs(m_xyt.predict(np.column_stack([
        np.log1p(fb_ok["react_fresh"]), np.log1p(fb_ok["comm_fresh"])
    ])) - y_fb)

    fb_ladder = {
        "n_posts": int(len(fb_ok)),
        "likes_zero_share": round(float(fb_l0_mask.mean()), 4),
        "stale_export_all": {"mae": round(float(fb_stale_e.mean()), 4), "factor": round(float(10 ** fb_stale_e.mean()), 2)},
        "selective_refetch_zeros_24pct": {"mae": round(float(fb_sel_e.mean()), 4), "factor": round(float(10 ** fb_sel_e.mean()), 2)},
        "fresh_likes_dead_comments": {"mae": round(float(fb_likes_only_e.mean()), 4), "factor": round(float(10 ** fb_likes_only_e.mean()), 2)},
        "full_fresh_likes_and_comments": {"mae": round(float(fb_fresh_e.mean()), 4), "factor": round(float(10 ** fb_fresh_e.mean()), 2)},
    }

    return {"verified_false_zeros": verified, "youtube_recovery_ladder": yt_ladder, "facebook_transfer_ladder": fb_ladder}


def plot_dashboard(audit: dict, impact: dict):
    for f in Path("/usr/share/fonts/truetype/liberation").glob("LiberationSans-*.ttf"):
        fm.fontManager.addfont(str(f))
    plt.rcParams.update({
        "font.family": "Liberation Sans" if any(f.name == "Liberation Sans" for f in fm.fontManager.ttflist) else "DejaVu Sans",
        "axes.edgecolor": LINE,
        "axes.linewidth": 0.9,
    })

    yt_st = impact["youtube_recovery_ladder"]["stages"]
    fb_ld = impact["facebook_transfer_ladder"]
    tl = audit["timeline_2026_04_to_08"]
    months = [r["month"][2:] for r in tl["youtube"]]  # 26-04 .. 26-08

    for lang in ["en", "pl"]:
        dec = (lambda s: s.replace(".", ",")) if lang == "pl" else (lambda s: s)
        fig = plt.figure(figsize=(13.2, 8.2), facecolor=PAPER)
        gs = fig.add_gridspec(2, 2, height_ratios=[1.05, 1.0], hspace=0.42, wspace=0.25, left=0.105, right=0.97, top=0.86, bottom=0.09)

        ax1 = fig.add_subplot(gs[0, 0])
        ax2 = fig.add_subplot(gs[0, 1])
        ax3 = fig.add_subplot(gs[1, 0])
        ax4 = fig.add_subplot(gs[1, 1])

        for ax in (ax1, ax2, ax3, ax4):
            ax.set_facecolor(CARD)
            ax.spines["top"].set_visible(False)
            ax.spines["right"].set_visible(False)

        # ---- Panel A: Impossible silent-zero checks across platforms ----
        checks_a = [
            ("FB: comments=0\n(likes ≥ 100)" if lang == "en" else "FB: kom.=0\n(lajki ≥ 100)",
             audit["platforms"]["facebook"]["comments_zero_given_likes_100"] * 100, ALERT),
            ("IG: reach=0\n(all posts)" if lang == "en" else "IG: zasięg=0\n(wszystkie)",
             audit["platforms"]["instagram"]["reach_zero_rate"] * 100, ALERT),
            ("YT: likes=0\n(views ≥ 1k)" if lang == "en" else "YT: lajki=0\n(wyśw. ≥ 1k)",
             audit["platforms"]["youtube"]["likes_zero_given_views_1k"] * 100, ALERT),
            ("IG: likes=0\n(comments > 0)" if lang == "en" else "IG: lajki=0\n(kom. > 0)",
             audit["platforms"]["instagram"]["likes_zero_given_comments_pos"] * 100, WARN),
            ("X: likes=0\n(views ≥ 1k)" if lang == "en" else "X: lajki=0\n(wyśw. ≥ 1k)",
             audit["platforms"]["twitter"]["likes_zero_given_views_1k"] * 100, WARN),
            ("TT: likes=0\n(views ≥ 1k)" if lang == "en" else "TT: lajki=0\n(wyśw. ≥ 1k)",
             audit["platforms"]["tiktok"]["likes_zero_given_views_1k"] * 100, OK),
        ]
        y_pos = np.arange(len(checks_a))[::-1]
        vals = [c[1] for c in checks_a]
        cols = [c[2] for c in checks_a]
        ax1.barh(y_pos, vals, color=cols, height=0.62, edgecolor=INK, linewidth=0.7)
        ax1.set_yticks(y_pos)
        ax1.set_yticklabels([c[0] for c in checks_a], fontsize=8.8, color=INK)
        ax1.set_xlim(0, 114)
        ax1.set_xlabel("% of posts failing cross-field invariant" if lang == "en" else "% postów łamiących regułę spójności", fontsize=9, color=INK2)
        ax1.set_title("A. Silent-zero & parser-health alerts (12,500 posts)" if lang == "en" else "A. Alerty cichych zer i jakości parserów (12 500 postów)",
                      fontsize=10.5, fontweight="bold", color=INK, loc="left", pad=8)
        for yp, v in zip(y_pos, vals):
            tag = "OK" if v == 0 else dec(f"{v:.1f}%")
            ax1.text(v + 1.8, yp, tag, va="center", fontsize=8.8, fontweight="bold", color=OK if v == 0 else INK)

        # ---- Panel B: Monthly Scraper Incident Timeline (2026-04 to 2026-08) ----
        yt_v1k = [r["likes_zero_given_v1k"] * 100 for r in tl["youtube"]]
        x_vna = [r["view_na_rate"] * 100 for r in tl["twitter"]]
        fb_c0 = [r["comments_zero_rate"] * 100 for r in tl["facebook"]]
        tt_v1k = [r["likes_zero_given_v1k"] * 100 for r in tl["tiktok"]]
        xm = np.arange(len(months))

        ax2.plot(xm, fb_c0, marker="s", lw=2.2, color=PCOL["facebook"],
                 label="FB: comments=0 (chronically broken)" if lang == "en" else "FB: kom.=0 (stale zepsute)")
        ax2.plot(xm, x_vna, marker="^", lw=2.2, color=PCOL["twitter"],
                 label="X: missing view_count (76% → 4%)" if lang == "en" else "X: brak wyśw. (76% → 4%)")
        ax2.plot(xm, yt_v1k, marker="o", lw=2.6, color=ALERT,
                 label="YT: likes=0 at views≥1k (peak 32% → 6%)" if lang == "en" else "YT: lajki=0 przy wyśw.≥1k (szczyt 32% → 6%)")
        ax2.plot(xm, tt_v1k, marker="D", lw=1.8, ls="--", color=PCOL["tiktok"],
                 label="TikTok control (0.0% every month)" if lang == "en" else "TikTok kontrola (0,0% co miesiąc)")
        ax2.annotate(
            "YT outage peak\n32.1%" if lang == "en" else "szczyt awarii YT\n32,1%",
            xy=(2, yt_v1k[2]), xytext=(2.25, 48),
            arrowprops=dict(arrowstyle="->", color=ALERT, lw=1.2),
            fontsize=8.3, fontweight="bold", color=ALERT,
        )
        ax2.set_xticks(xm)
        ax2.set_xticklabels(months, fontsize=9, color=INK)
        ax2.set_ylim(-4, 108)
        ax2.set_ylabel("% of monthly mentions" if lang == "en" else "% wzmianek w miesiącu", fontsize=9, color=INK2)
        ax2.set_xlabel("month of post (2026)" if lang == "en" else "miesiąc publikacji (2026)", fontsize=9, color=INK2)
        ax2.set_title("B. Monthly incident timeline caught automatically" if lang == "en" else "B. Oś czasu wykrytych awarii scraperów",
                      fontsize=10.5, fontweight="bold", color=INK, loc="left", pad=8)
        ax2.legend(fontsize=7.7, frameon=True, facecolor=PAPER, edgecolor=LINE, loc="center right", bbox_to_anchor=(1.0, 0.72))

        # ---- Panel C: YouTube View-Estimation Recovery (0% -> 16% -> 24% -> 100% scrape cost) ----
        yt_bars = [
            ("Naive export\n(0% scrape)" if lang == "en" else "Surowy eksport\n(0% odpytań)",
             yt_st["naive_export"]["factor_all"], yt_st["naive_export"]["factor_flagged_f10k"], "#7A756A"),
            ("Null-aware route\n(0% scrape!)" if lang == "en" else "Routing null\n(0% odpytań!)",
             yt_st["null_route_all_zeros"]["factor_all"], yt_st["null_route_all_zeros"]["factor_flagged_f10k"], BLUE),
            ("Selective re-fetch\n(16% flagged)" if lang == "en" else "Selektywny odczyt\n(16% flag)",
             yt_st["selective_refetch_flagged_16pct"]["factor_all"], yt_st["selective_refetch_flagged_16pct"]["factor_flagged_f10k"], "#4F5FFF"),
            ("Selective re-fetch\n(24% zeros)" if lang == "en" else "Selektywny odczyt\n(24% zer)",
             yt_st["selective_refetch_all_zeros_24pct"]["factor_all"], yt_st["selective_refetch_all_zeros_24pct"]["factor_flagged_f10k"], LIME),
            ("Full fresh read\n(100% cost)" if lang == "en" else "Pełny świeży odczyt\n(100% kosztu)",
             yt_st["full_same_moment_refetch_100pct"]["factor_all"], yt_st["full_same_moment_refetch_100pct"]["factor_flagged_f10k"], INK),
        ]
        x3 = np.arange(len(yt_bars))
        w3 = 0.36
        all_v = [b[1] for b in yt_bars]
        flg_v = [b[2] for b in yt_bars]
        ax3.bar(x3 - w3 / 2, all_v, width=w3, color=[b[3] for b in yt_bars], edgecolor=INK, lw=0.7,
                label="All YT videos (n=2,249)" if lang == "en" else "Wszystkie filmy YT (n=2 249)")
        ax3.bar(x3 + w3 / 2, flg_v, width=w3, color=ALERT, alpha=0.82, edgecolor=INK, lw=0.7,
                label="Flagged silent-zero slice (n=359)" if lang == "en" else "Flagowane ciche zera (n=359)")
        for xi, av, fv in zip(x3, all_v, flg_v):
            ax3.text(xi - w3 / 2, av + 0.35, dec(f"×{av:.2f}"), ha="center", va="bottom", fontsize=8.0, fontweight="bold", color=INK)
            ax3.text(xi + w3 / 2, fv + 0.35, dec(f"×{fv:.1f}"), ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=ALERT)
        ax3.set_xticks(x3)
        ax3.set_xticklabels([b[0] for b in yt_bars], fontsize=8.0, color=INK)
        ax3.set_ylim(0, 16.5)
        ax3.set_ylabel("typical error (×, lower is better)" if lang == "en" else "typowy błąd (×, mniej = lepiej)", fontsize=9, color=INK2)
        ax3.set_title("C. YouTube: fixing silent zeros cuts flagged error ×14.2 → ×4.5" if lang == "en" else "C. YouTube: naprawa cichych zer zbija błąd flag ×14,2 → ×4,5",
                      fontsize=10.3, fontweight="bold", color=INK, loc="left", pad=8)
        ax3.legend(fontsize=8.0, frameon=True, facecolor=PAPER, edgecolor=LINE, loc="upper right")

        # ---- Panel D: Facebook transfer impact (zero FB views in training) ----
        fb_bars = [
            ("Stale export\n(likes+0 comm.)" if lang == "en" else "Stary eksport\n(lajki + 0 kom.)",
             fb_ld["stale_export_all"]["factor"], "#7A756A"),
            ("Re-fetch only\nlikes=0 (24%)" if lang == "en" else "Odczyt tylko\nlajki=0 (24%)",
             fb_ld["selective_refetch_zeros_24pct"]["factor"], WARN),
            ("Fresh likes +\ndead comments" if lang == "en" else "Świeże lajki +\n0 komentarzy",
             fb_ld["fresh_likes_dead_comments"]["factor"], BLUE),
            ("Fresh likes &\nfresh comments" if lang == "en" else "Świeże lajki\ni komentarze",
             fb_ld["full_fresh_likes_and_comments"]["factor"], LIME),
        ]
        x4 = np.arange(len(fb_bars))
        ax4.bar(x4, [b[1] for b in fb_bars], width=0.56, color=[b[2] for b in fb_bars], edgecolor=INK, lw=0.8)
        for xi, (_, fv, _) in enumerate(fb_bars):
            ax4.text(xi, fv + 0.18, dec(f"×{fv:.2f}"), ha="center", va="bottom", fontsize=9.2, fontweight="bold", color=INK)
        ax4.set_xticks(x4)
        ax4.set_xticklabels([b[0] for b in fb_bars], fontsize=8.4, color=INK)
        ax4.set_ylim(0, 8.2)
        ax4.set_ylabel("typical error (×, lower is better)" if lang == "en" else "typowy błąd (×, mniej = lepiej)", fontsize=9, color=INK2)
        ax4.set_title("D. Facebook (402 videos): silent zeros vs fresh reactions" if lang == "en" else "D. Facebook (402 filmy): wpływ cichych zer i świeżości",
                      fontsize=10.3, fontweight="bold", color=INK, loc="left", pad=8)

        # Super-title
        fig.text(
            0.03, 0.942,
            "Data Observability for Social Scrapers: Catching Silent Zeros & Recovering View Accuracy (E244)"
            if lang == "en"
            else "Data Observability dla scraperów: wykrywanie cichych zer i odzysk dokładności wyświetleń (E244)",
            fontsize=13.5, fontweight="bold", color=INK,
        )
        fig.text(
            0.03, 0.908,
            "Verified on 12,500 Brand24 mentions + 2,297 YT & 402 FB fresh page reads. 86.9% of YT videos with views≥1k & export likes=0 had positive likes (median 80)."
            if lang == "en"
            else "Zweryfikowano na 12 500 wzmiankach Brand24 + świeżych odczytach (2 297 YT, 402 FB). Aż 86,9% filmów YT z wyśw.≥1k i likes=0 miało dodatnie lajki (mediana 80).",
            fontsize=9.2, color=INK2,
        )
        out_png = ROOT / "figures" / f"scraper_observability_{lang}.png"
        fig.savefig(out_png, dpi=170, facecolor=PAPER)
        plt.close(fig)
        print(f"wrote {out_png}")


def print_cli_report(audit: dict, csv_path: Path):
    print(f"\n=== BRAND24 SCRAPER OBSERVABILITY AUDIT: {csv_path.name} ===")
    for p, info in audit["platforms"].items():
        print(f"\n[{PLAB[p]:9s}] n={info['n']:4d} | OVERALL={info['status']:5s} | lag={info['median_crawl_lag_days']}d | vpl={info['median_views_per_like']}")
        for c in info["checks"]:
            print(f"  {c['severity']:5s} | {c['rule']:26s} = {c['rate']*100:5.1f}% ({c['flagged']}/{c['denom']})")
    print(f"\nTotal alerts/warnings: {len(audit['alerts'])}")


def main():
    ap = argparse.ArgumentParser(description="Data Observability & Silent-Zero Scraper Monitor (E244)")
    ap.add_argument("--audit", type=Path, default=None, help="Audit any Brand24-format CSV and print PASS/WARN/ALERT report")
    args = ap.parse_args()

    if args.audit is not None:
        df = pd.read_csv(args.audit)
        rep = audit_dataframe(df)
        print_cli_report(rep, args.audit)
        return

    raw = pd.read_csv(RAW)
    audit = audit_dataframe(raw)
    impact = verify_and_quantify_impact(raw)
    payload = {
        "experiment": "E244",
        "description": "Data Observability: silent-zero scraper anomaly monitor and view-estimation recovery ladder",
        "audit": audit,
        "impact": impact,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=1), encoding="utf-8")
    print(f"wrote {OUT_JSON}")
    print_cli_report(audit, RAW)
    plot_dashboard(audit, impact)


if __name__ == "__main__":
    main()
