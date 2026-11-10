"""Brand24 meeting figures: export vs fresh reads, author panel, coverage, YouTube zero likes."""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, str(Path(__file__).resolve().parent))
import eda_utils as eu

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)

def scatter_x():
    raw = eu.load(ROOT).astype({"mention_id": str})
    rr = pd.read_csv(ROOT/"data"/"processed"/"x_full_fetched.csv", dtype={"mention_id": str})
    rr = rr[(rr.status == "ok") & (rr.views > 0)]
    m = raw[raw.platform == "twitter"][["mention_id", "view_count"]].merge(rr, on="mention_id")
    m = m[(m.view_count > 0) & (m.views > 0)]
    for lang, title, xl, yl in [("en", "X: Brand24 export vs our same-moment read", "Brand24 view_count (log10)", "our read (log10)"),
                                 ("pl", "X: eksport Brand24 vs nasz odczyt w tym samym momencie", "view_count Brand24 (log10)", "nasz odczyt (log10)")]:
        fig, ax = plt.subplots(figsize=(5.2, 5))
        ax.scatter(np.log10(m.view_count), np.log10(m.views), s=8, alpha=.35, color="#1f77b4")
        lim = [0, max(np.log10(m.view_count).max(), np.log10(m.views).max()) + .2]
        ax.plot(lim, lim, ls="--", color="grey", lw=1)
        ax.set(xlabel=xl, ylabel=yl, title=title, xlim=lim, ylim=lim)
        med = float((m.views / m.view_count).median())
        ax.text(.03, .97, f"median ratio {med:.2f}\nSpearman 0.905", transform=ax.transAxes, va="top", fontsize=9)
        fig.tight_layout(); fig.savefig(FIG/f"brand24_x_export_vs_read_{lang}.png", dpi=150); plt.close(fig)
    return {"x_rows": int(len(m)), "x_median_ratio": round(med, 3)}

def scatter_panel():
    d = pd.read_csv(ROOT/"data"/"manual"/"panel_posts2.csv")
    d = d[d.views > 0]
    y = d[d.platform == "youtube"].groupby("author_hash").views.median()
    x = d[d.platform == "twitter"].groupby("author_hash").views.median()
    j = pd.concat([y.rename("yt"), x.rename("x")], axis=1).dropna()
    from scipy.stats import spearmanr
    rho = spearmanr(np.log10(j.yt.clip(lower=1)), np.log10(j.x.clip(lower=1))).statistic
    for lang, title, xl, yl in [("en", "Author panel: median views on YouTube vs X", "YouTube median views (log10)", "X median views (log10)"),
                                 ("pl", "Panel autorów: mediana wyświetleń YouTube vs X", "mediana YouTube (log10)", "mediana X (log10)")]:
        fig, ax = plt.subplots(figsize=(5.2, 5))
        ax.scatter(np.log10(j.yt), np.log10(j.x), s=28, alpha=.75, color="#d62728")
        ax.set(xlabel=xl, ylabel=yl, title=title)
        ax.text(.03, .97, f"n = {len(j)} authors\nSpearman {rho:.2f}", transform=ax.transAxes, va="top", fontsize=9)
        fig.tight_layout(); fig.savefig(FIG/f"brand24_author_panel_{lang}.png", dpi=150); plt.close(fig)
    return {"authors": int(len(j)), "rho": round(float(rho), 3)}

def coverage():
    n = json.load(open(ROOT/"data"/"processed"/"full_reread_numbers.json"))
    labels = ["TikTok", "YouTube", "X", "Facebook", "Instagram"]
    vals = [n["tiktok"]["ok"], n["youtube"]["ok"], n["twitter"]["ok"], 402, 694]
    for lang, title in [("en", "Posts with same-moment view counts"), ("pl", "Posty z wyświetleniami w tym samym momencie")]:
        fig, ax = plt.subplots(figsize=(6, 3.2))
        ax.bar(labels, vals, color=["#2c7fb8", "#d62728", "#9467bd", "#1f77b4", "#e377c2"])
        for i, v in enumerate(vals):
            ax.text(i, v + 30, str(v), ha="center", fontsize=9)
        ax.set(ylabel="posts", title=title, ylim=(0, max(vals)*1.15))
        fig.tight_layout(); fig.savefig(FIG/f"brand24_coverage_{lang}.png", dpi=150); plt.close(fig)
    return dict(zip(labels, vals))

def zero_likes():
    z = json.load(open(ROOT/"data"/"processed"/"independent_checks_numbers.json"))["youtube_zero_likes"]
    vals = [z["positive_but_export_zero"], z["true_zero"], z["unknown"]]
    labels = ["positive likes\n(export says 0)", "true zero", "unknown"]
    for lang, title, labs in [("en", "YouTube: what 20 export zeros really are", labels),
                              ("pl", "YouTube: czym naprawdę jest 20 zer w eksporcie", ["dodatnie lajki\n(eksport: 0)", "prawdziwe zero", "nieznane"])]:
        fig, ax = plt.subplots(figsize=(5.5, 3))
        ax.bar(labs, vals, color=["#d62728", "#7f7f7f", "#bcbd22"])
        for i, v in enumerate(vals):
            ax.text(i, v + .2, str(v), ha="center", fontsize=10)
        ax.set(ylabel="posts", title=title, ylim=(0, max(vals)*1.2))
        fig.tight_layout(); fig.savefig(FIG/f"brand24_yt_zero_likes_{lang}.png", dpi=150); plt.close(fig)
    return {"positive": z["positive_but_export_zero"], "zero": z["true_zero"], "unknown": z["unknown"]}

if __name__ == "__main__":
    out = {"x": scatter_x(), "panel": scatter_panel(), "coverage": coverage(), "yt_zero": zero_likes()}
    json.dump(out, open(ROOT/"data"/"processed"/"brand24_figures_numbers.json", "w"), indent=1)
    print(json.dumps(out, indent=1))
