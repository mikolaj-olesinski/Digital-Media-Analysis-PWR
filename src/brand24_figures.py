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
    for lang, title, xl, yl, lab_m in [
        ("en", "X: Brand24 export vs same-moment read", "Brand24 view_count (log10)", "our read (log10)", "median ratio"),
        ("pl", "X: eksport Brand24 vs nasz odczyt", "view_count Brand24 (log10)", "nasz odczyt (log10)", "mediana ilorazu"),
    ]:
        fig, ax = plt.subplots(figsize=(5.4, 4.8))
        ax.scatter(np.log10(m.view_count), np.log10(m.views), s=8, alpha=.35, color="#2337FF")
        lim = [0, max(np.log10(m.view_count).max(), np.log10(m.views).max()) + .2]
        ax.plot(lim, lim, ls="--", color="#555", lw=1)
        ax.set(xlabel=xl, ylabel=yl, xlim=lim, ylim=lim)
        ax.set_title(title, fontsize=11, fontweight="bold", pad=8)
        med = float((m.views / m.view_count).median())
        ax.text(.04, .96, f"{lab_m}: ×{med:.2f}\nSpearman: 0.905", transform=ax.transAxes, va="top", fontsize=9.5,
                bbox=dict(boxstyle="round,pad=0.3", fc="#FBFAF6", ec="#D6D0C3"))
        fig.tight_layout(); fig.savefig(FIG/f"brand24_x_export_vs_read_{lang}.png", dpi=160, facecolor="#EFEBE1"); plt.close(fig)
    return {"x_rows": int(len(m)), "x_median_ratio": round(med, 3)}

def scatter_panel():
    d = pd.read_csv(ROOT/"data"/"manual"/"panel_posts2.csv")
    d = d[d.views > 0]
    y = d[d.platform == "youtube"].groupby("author_hash").views.median()
    x = d[d.platform == "twitter"].groupby("author_hash").views.median()
    j = pd.concat([y.rename("yt"), x.rename("x")], axis=1).dropna()
    from scipy.stats import spearmanr
    rho = spearmanr(np.log10(j.yt.clip(lower=1)), np.log10(j.x.clip(lower=1))).statistic
    for lang, title, xl, yl, unit in [
        ("en", "Author panel: YouTube vs X median views", "YouTube median views (log10)", "X median views (log10)", "authors"),
        ("pl", "Panel autorów: mediana wyświetleń YT vs X", "mediana YouTube (log10)", "mediana X (log10)", "autorów"),
    ]:
        fig, ax = plt.subplots(figsize=(5.4, 4.8))
        ax.scatter(np.log10(j.yt), np.log10(j.x), s=34, alpha=.82, color="#2337FF", edgecolors="#141414", linewidths=0.4)
        ax.set(xlabel=xl, ylabel=yl)
        ax.set_title(title, fontsize=11, fontweight="bold", pad=8)
        ax.text(.04, .96, f"n = {len(j)} {unit}\nSpearman = {rho:.2f}", transform=ax.transAxes, va="top", fontsize=9.5,
                bbox=dict(boxstyle="round,pad=0.3", fc="#FBFAF6", ec="#D6D0C3"))
        fig.tight_layout(); fig.savefig(FIG/f"brand24_author_panel_{lang}.png", dpi=160, facecolor="#EFEBE1"); plt.close(fig)
    return {"authors": int(len(j)), "rho": round(float(rho), 3)}

def coverage():
    n = json.load(open(ROOT/"data"/"processed"/"full_reread_numbers.json"))
    labels = ["TikTok", "YouTube", "X", "Facebook", "Instagram"]
    vals = [n["tiktok"]["ok"], n["youtube"]["ok"], n["twitter"]["ok"], 402, 694]
    for lang, title, yl in [("en", "Posts with same-moment view counts", "posts"), ("pl", "Posty z wyświetleniami z tej samej chwili", "posty")]:
        fig, ax = plt.subplots(figsize=(6, 3.4))
        ax.bar(labels, vals, color=["#141414", "#4A4740", "#6F6B62", "#2337FF", "#2337FF"])
        for i, v in enumerate(vals):
            ax.text(i, v + 45, f"{v:,}".replace(",", " " if lang == "pl" else ","), ha="center", fontsize=9.5, fontweight="bold")
        ax.set(ylabel=yl, ylim=(0, max(vals)*1.18))
        ax.set_title(title, fontsize=11, fontweight="bold", pad=8)
        fig.tight_layout(); fig.savefig(FIG/f"brand24_coverage_{lang}.png", dpi=160, facecolor="#EFEBE1"); plt.close(fig)
    return dict(zip(labels, vals))

def zero_likes():
    z = json.load(open(ROOT/"data"/"processed"/"independent_checks_numbers.json"))["youtube_zero_likes"]
    vals = [z["positive_but_export_zero"], z["true_zero"], z["unknown"]]
    labels = ["positive likes\n(export says 0)", "true zero", "unknown"]
    for lang, title, labs, yl in [("en", "YouTube: 20 export zeros checked on page", labels, "posts"),
                                  ("pl", "YouTube: czym jest 20 zer z eksportu", ["dodatnie lajki\n(eksport: 0)", "prawdziwe\nzero", "nieznane"], "posty")]:
        fig, ax = plt.subplots(figsize=(5.2, 3.6))
        ax.bar(labs, vals, color=["#2337FF", "#4A4740", "#B5AFA2"])
        for i, v in enumerate(vals):
            ax.text(i, v + .25, str(v), ha="center", fontsize=11, fontweight="bold")
        ax.set(ylabel=yl, ylim=(0, max(vals)*1.22))
        ax.set_title(title, fontsize=11, fontweight="bold", pad=8)
        fig.tight_layout(); fig.savefig(FIG/f"brand24_yt_zero_likes_{lang}.png", dpi=160, facecolor="#EFEBE1"); plt.close(fig)
    return {"positive": z["positive_but_export_zero"], "zero": z["true_zero"], "unknown": z["unknown"]}

if __name__ == "__main__":
    out = {"x": scatter_x(), "panel": scatter_panel(), "coverage": coverage(), "yt_zero": zero_likes()}
    json.dump(out, open(ROOT/"data"/"processed"/"brand24_figures_numbers.json", "w"), indent=1)
    print(json.dumps(out, indent=1))
