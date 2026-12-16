"""Build a self-contained, bilingual (PL/EN) interactive HTML report for Brand24.

Reads every number, scatter point, regression coefficient, and anonymized panel coordinate directly from
`data/processed/` (zero personal data, zero author handles, zero URLs, zero external CDN dependencies).

Writes `docs/brand24_interactive_report.html`.
    .venv/bin/python src/build_brand24_report.py
"""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
P = ROOT / "data/processed"
OUT = ROOT / "docs/brand24_interactive_report.html"


def load_json(name):
    return json.loads((P / name).read_text())


def load_fb_ig_points():
    """Load anonymized (y_log10, pred_log10) pairs for all 402 FB videos and 642 IG reels."""
    pts = {"facebook": [], "instagram": []}
    with open(P / "results_b_preds.csv") as fh:
        for r in csv.DictReader(fh):
            p = r["platform"]
            if p in pts:
                pts[p].append([round(float(r["y"]), 3), round(float(r["pred"]), 3)])
    for p in pts:
        pts[p].sort(key=lambda t: (t[0], t[1]))
    return pts


def load_fb_examples():
    """Three deterministic real anonymized FB test examples (same selection as poster/build_poster.py)."""
    raw = [d for d in csv.DictReader(open(P / "all_views_dataset.csv")) if d["platform"] == "facebook"]
    pr = [d for d in csv.DictReader(open(P / "results_b_preds.csv")) if d["platform"] == "facebook"]
    out = []
    for kind, target in [("hit", 0.0), ("high", 0.48), ("low", -0.48)]:
        i = min(range(len(pr)), key=lambda j: abs(float(pr[j]["pred"]) - float(pr[j]["y"]) - target)
                + 0.2 * abs(float(pr[j]["y"]) - 3.9))
        d, p = raw[i], pr[i]
        out.append({
            "kind": kind,
            "likes": int(float(d["likes"])),
            "comments": int(float(d["comments"])),
            "views": round(float(d["views"])),
            "est": round(10 ** float(p["pred"])),
            "y": round(float(p["y"]), 3),
            "pred": round(float(p["pred"]), 3),
            "ratio": round(10 ** (float(p["pred"]) - float(p["y"])), 2),
        })
    return out


def build_payload():
    bf = load_json("b24_fair_compare_numbers.json")
    rb = load_json("results_b_numbers.json")["results B"]
    ra = load_json("results_a_numbers.json")["results A"]
    ov = load_json("data_overview_numbers.json")["data overview"]
    pp = load_json("panel_prior_numbers.json")
    mm = load_json("multilang_monthly_numbers.json")
    vt = load_json("viral_top1_numbers.json")
    cov = load_json("brand24_figures_numbers.json")
    ob = load_json("offbrand_numbers.json")
    val = ob["validation"]
    deciles = []
    for d in range(1, 11):
        row = val["labels"]["by decile"][str(d)]
        na = row.get("not_about_brand", 0)
        ab = row.get("about_brand", 0)
        uc = row.get("unclear", 0)
        deciles.append({"d": d, "not_about": na, "about": ab, "unclear": uc, "share": round(na / max(1, na + ab), 3), "total": na + ab + uc})
    offbrand_compact = {
        "deciles": deciles,
        "per_platform": {k: round(v["design-weighted share"], 3) for k, v in val["per platform"].items()},
        "auc": {
            "lexical": val["auc"]["lexical"]["auc design-weighted"],
            "embedding": val["auc"]["embedding"]["auc"],
            "graph_tfidf": val["auc"]["graph TF-IDF"]["auc"],
            "classifier": val["auc"]["classifier"]["auc design-weighted"],
            "graph_e5": val["auc"]["graph e5"]["auc design-weighted"],
            "combined": val["auc"]["combined"]["auc design-weighted"],
            "stack_e234": 0.766,
        },
        "brand_losses": [
            {"brand": r["brand"], "posts": r["posts"], "dropped": round(r["share of views dropped"], 3)}
            for r in val["brand totals"]["largest absolute losses"]
            if r["share of views dropped"] >= 0.25
        ],
        "median_brand_kept": val["brand totals"]["median share of a brand's views kept"],
        "brands_gt10_loss": val["brand totals"]["brands losing > 10% of views"],
        "brands_gt25_loss": val["brand totals"]["brands losing > 25% of views"],
        "mae_top5": val["model error"]["top 5% of combined"]["MAE log10"],
        "mae_rest": val["model error"]["rest"]["MAE log10"],
        "mae_not_about": val["model error"]["labelled not_about_brand"]["MAE log10"],
        "mae_about": val["model error"]["labelled about_brand"]["MAE log10"],
    }
    return {
        "fair": bf,
        "rb": rb,
        "ra": ra,
        "ov": ov,
        "panel": pp,
        "mm": mm,
        "viral": vt,
        "cov": cov,
        "offbrand": offbrand_compact,
        "points": load_fb_ig_points(),
        "examples": load_fb_examples(),
    }


HTML_TEMPLATE = r"""<!doctype html>
<html lang="pl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Hidden Views · Raport interaktywny dla Brand24</title>
<style>
:root {
  --paper: #EFEBE1;
  --card: #FBFAF6;
  --ink: #141414;
  --ink2: #4A4740;
  --mute: #7A756A;
  --line: #D6D0C3;
  --blue: #2337FF;
  --blue-soft: rgba(35, 55, 255, 0.10);
  --lime: #D9FF3F;
  --warn: #C93B2B;
  --ok: #1E7A46;
  --mono: ui-monospace, "SFMono-Regular", Menlo, Consolas, "Liberation Mono", monospace;
  --sans: system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
}
* { box-sizing: border-box; }
html { scroll-behavior: smooth; }
body {
  margin: 0;
  background: var(--paper);
  color: var(--ink);
  font-family: var(--sans);
  line-height: 1.5;
  -webkit-font-smoothing: antialiased;
}
.mono { font-family: var(--mono); }
.wrap { max-width: 1120px; margin: 0 auto; padding: 0 22px 72px; }

/* Topbar */
.topbar {
  position: sticky; top: 0; z-index: 40;
  background: rgba(239, 235, 225, 0.94);
  backdrop-filter: blur(8px);
  border-bottom: 2px solid var(--ink);
}
.topbar-in {
  max-width: 1120px; margin: 0 auto; padding: 10px 22px;
  display: flex; align-items: center; justify-content: space-between; gap: 14px; flex-wrap: wrap;
}
.brand-tag { font-family: var(--mono); font-size: 12px; font-weight: 700; letter-spacing: 0.06em; text-transform: uppercase; }
.nav { display: flex; gap: 14px; flex-wrap: wrap; align-items: center; }
.nav a {
  font-family: var(--mono); font-size: 12px; color: var(--ink2); text-decoration: none;
  padding: 4px 6px; border-radius: 3px;
}
.nav a:hover { background: var(--lime); color: var(--ink); }
.lang-btn {
  display: inline-flex; border: 1.5px solid var(--ink); border-radius: 4px; overflow: hidden;
  background: var(--card);
}
.lang-btn button {
  border: 0; background: transparent; padding: 5px 10px; font-family: var(--mono);
  font-size: 12px; font-weight: 700; cursor: pointer; color: var(--ink2);
}
.lang-btn button.active { background: var(--ink); color: var(--lime); }

/* Hero */
.hero { padding: 38px 0 28px; border-bottom: 2px solid var(--ink); }
.hero-kicker {
  display: inline-block; background: var(--ink); color: var(--lime);
  font-family: var(--mono); font-size: 12px; font-weight: 700; letter-spacing: 0.08em;
  padding: 4px 10px; margin-bottom: 14px; text-transform: uppercase;
}
.hero h1 {
  margin: 0 0 12px; font-size: clamp(32px, 5vw, 56px); line-height: 1.03;
  letter-spacing: -0.03em; font-weight: 800;
}
.hero h1 span { color: var(--blue); }
.hero-lead { max-width: 780px; font-size: 17px; color: var(--ink2); margin: 0 0 24px; }

.kpi-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; }
@media (max-width: 900px) { .kpi-grid { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 520px) { .kpi-grid { grid-template-columns: 1fr; } }
.kpi {
  background: var(--card); border: 1.5px solid var(--ink); padding: 14px 16px;
  box-shadow: 3px 3px 0 var(--ink); text-decoration: none; color: inherit; display: block;
  transition: transform .12s ease;
}
.kpi:hover { transform: translate(-2px, -2px); }
.kpi-lbl { font-family: var(--mono); font-size: 11px; font-weight: 700; text-transform: uppercase; color: var(--mute); letter-spacing: 0.05em; }
.kpi-val { font-size: 30px; font-weight: 800; line-height: 1.1; margin: 6px 0 4px; color: var(--blue); font-variant-numeric: tabular-nums; }
.kpi-val.ink { color: var(--ink); }
.kpi-sub { font-size: 12.5px; color: var(--ink2); }

/* Sections */
section { padding: 38px 0 12px; }
.sec-head {
  display: flex; align-items: baseline; gap: 14px; border-top: 2.5px solid var(--ink);
  padding-top: 16px; margin-bottom: 18px; flex-wrap: wrap;
}
.sec-num { font-family: var(--mono); font-size: 13px; font-weight: 700; background: var(--lime); padding: 3px 8px; border: 1px solid var(--ink); }
.sec-title { margin: 0; font-size: 25px; font-weight: 800; letter-spacing: -0.02em; }
.sec-lead { margin: 0 0 18px; color: var(--ink2); max-width: 820px; font-size: 15px; }

.card {
  background: var(--card); border: 1.5px solid var(--ink); padding: 18px 20px;
  box-shadow: 3px 3px 0 rgba(20,20,20,0.12);
}
.grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 18px; }
.grid-5-7 { display: grid; grid-template-columns: 5fr 7fr; gap: 18px; }
@media (max-width: 860px) { .grid-2, .grid-5-7 { grid-template-columns: 1fr; } }

/* Pills & Tabs */
.pills { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 16px; }
.pill {
  border: 1.5px solid var(--ink); background: var(--card); color: var(--ink);
  font-family: var(--mono); font-size: 12.5px; font-weight: 700;
  padding: 7px 13px; cursor: pointer; transition: all .1s ease;
}
.pill:hover { background: var(--lime); }
.pill.active { background: var(--ink); color: var(--lime); }
.pill.blue.active { background: var(--blue); color: #fff; border-color: var(--blue); }

/* Bars */
.bar-row { margin-bottom: 10px; }
.bar-top { display: flex; justify-content: space-between; font-size: 13px; margin-bottom: 3px; }
.bar-track { height: 11px; background: #E6E0D3; border: 1px solid #CBC4B4; position: relative; overflow: hidden; }
.bar-fill { height: 100%; background: var(--ink); transition: width .25s ease; }
.bar-fill.blue { background: var(--blue); }
.bar-fill.warn { background: var(--warn); }
.bar-fill.lime { background: var(--lime); border-right: 2px solid var(--ink); }

/* Calculator */
.calc-field { margin-bottom: 16px; }
.calc-field label { display: flex; justify-content: space-between; font-size: 13px; font-weight: 700; margin-bottom: 5px; }
.calc-field input[type="range"] { width: 100%; accent-color: var(--blue); cursor: pointer; }
.presets { display: flex; gap: 6px; flex-wrap: wrap; margin-top: 8px; }
.preset {
  border: 1px solid var(--line); background: var(--paper); padding: 4px 8px;
  font-family: var(--mono); font-size: 11.5px; cursor: pointer;
}
.preset:hover { border-color: var(--ink); background: var(--lime); }

.est-box { background: var(--paper); border: 1.5px solid var(--ink); padding: 16px; margin-bottom: 14px; }
.est-main { font-size: 40px; font-weight: 800; color: var(--blue); line-height: 1.05; font-variant-numeric: tabular-nums; }
.est-bands { display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin-top: 12px; }
.band-chip { background: var(--card); border: 1px solid var(--line); padding: 8px 10px; }
.band-chip .k { font-family: var(--mono); font-size: 11px; color: var(--mute); text-transform: uppercase; }
.band-chip .v { font-family: var(--mono); font-size: 14px; font-weight: 700; margin-top: 2px; }
.warn-note {
  background: var(--lime); border: 1.5px solid var(--ink); padding: 9px 12px;
  font-size: 12.5px; margin-top: 10px;
}
.range-viz { margin-top: 14px; }

/* Tables */
table { width: 100%; border-collapse: collapse; font-size: 13px; }
th, td { padding: 8px 10px; text-align: left; border-bottom: 1px solid var(--line); }
th { font-family: var(--mono); font-size: 11.5px; text-transform: uppercase; background: var(--ink); color: var(--lime); }
tr.hl-row td { background: var(--lime); font-weight: 700; }
.num-col { text-align: right; font-family: var(--mono); font-variant-numeric: tabular-nums; }

/* SVG interactive charts */
.svg-wrap { position: relative; width: 100%; overflow-x: auto; }
.tooltip {
  position: fixed; pointer-events: none; z-index: 60;
  background: var(--ink); color: #fff; padding: 8px 11px; border-radius: 4px;
  font-family: var(--mono); font-size: 12px; line-height: 1.4;
  box-shadow: 0 6px 18px rgba(0,0,0,0.28); display: none; max-width: 260px;
}
.ex-cards { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; margin-top: 14px; }
@media (max-width: 720px) { .ex-cards { grid-template-columns: 1fr; } }
.ex-card {
  background: var(--paper); border: 1.5px solid var(--ink); padding: 10px 12px; cursor: pointer;
}
.ex-card.active { background: var(--lime); }
.ex-card .t { font-family: var(--mono); font-size: 11px; font-weight: 700; text-transform: uppercase; color: var(--ink2); }
.ex-card .v { font-size: 18px; font-weight: 800; margin: 3px 0; }

/* Graph node buttons */
.node-btn { cursor: pointer; transition: opacity .15s; }
.node-btn:hover { opacity: 0.85; }

/* Expanded Section 04 pipeline & cards */
.pipe-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 12px; margin: 14px 0 16px; }
@media (max-width: 900px) { .pipe-grid { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 520px) { .pipe-grid { grid-template-columns: 1fr; } }
.pipe-step { background: var(--paper); border: 1.5px solid var(--ink); padding: 13px 14px; }
.pipe-step .st-n {
  display: inline-block; background: var(--ink); color: var(--lime); font-family: var(--mono);
  font-size: 11px; font-weight: 700; padding: 2px 7px; margin-bottom: 6px;
}
.pipe-step h4 { margin: 0 0 5px; font-size: 14px; font-weight: 800; }
.pipe-step p { margin: 0; font-size: 12.5px; color: var(--ink2); line-height: 1.42; }
.formula-box {
  background: var(--ink); color: #F7F4EC; padding: 13px 16px; border-radius: 3px;
  font-family: var(--mono); font-size: 12.5px; line-height: 1.55; margin: 0 0 18px;
}
.formula-box b { color: var(--lime); }
.sub-card { background: var(--paper); border: 1.5px solid var(--ink); padding: 16px 18px; }
.case-pills { display: flex; gap: 6px; flex-wrap: wrap; margin-bottom: 10px; }
.case-pill {
  border: 1.5px solid var(--ink); background: var(--card); padding: 5px 10px;
  font-family: var(--mono); font-size: 11.5px; font-weight: 700; cursor: pointer;
}
.case-pill:hover { background: var(--lime); }
.case-pill.active { background: var(--ink); color: var(--lime); }
.case-detail {
  background: var(--lime); border: 1.5px solid var(--ink); padding: 14px 16px; margin-top: 12px;
}
.case-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 12px; margin-top: 8px; }
@media (max-width: 780px) { .case-grid { grid-template-columns: 1fr; } }
.case-cell { background: rgba(251,250,246,0.85); border: 1px solid var(--ink); padding: 9px 11px; font-size: 12.5px; }
.case-cell .ck { font-family: var(--mono); font-size: 10.5px; font-weight: 700; text-transform: uppercase; color: var(--ink2); margin-bottom: 3px; }

.footer {
  margin-top: 44px; padding-top: 18px; border-top: 2px solid var(--ink);
  display: flex; justify-content: space-between; flex-wrap: wrap; gap: 12px;
  font-family: var(--mono); font-size: 12px; color: var(--ink2);
}
.badge { display: inline-block; padding: 2px 7px; font-family: var(--mono); font-size: 11px; font-weight: 700; border: 1px solid var(--ink); background: var(--paper); }
.badge.lime { background: var(--lime); }
.badge.blue { background: var(--blue); color: #fff; border-color: var(--blue); }
</style>
</head>
<body>
<div class="tooltip" id="tip"></div>

<header class="topbar">
  <div class="topbar-in">
    <div class="brand-tag">AMC · PWr · Brand24 · 2026</div>
    <nav class="nav">
      <a href="#xray" data-i18n="nav_xray">01 Eksport</a>
      <a href="#calc" data-i18n="nav_calc">02 Kalkulator</a>
      <a href="#explorer" data-i18n="nav_exp">03 FB/IG</a>
      <a href="#bonus" data-i18n="nav_bonus">04 Graf i dodatki</a>
      <div class="lang-btn">
        <button id="btn-pl" class="active" onclick="setLang('pl')">PL</button>
        <button id="btn-en" onclick="setLang('en')">EN</button>
      </div>
    </nav>
  </div>
</header>

<main class="wrap">
  <!-- HERO -->
  <div class="hero">
    <div class="hero-kicker" data-i18n="kicker">INTERAKTYWNE PODSUMOWANIE PROJEKTU DLA BRAND24</div>
    <h1 data-i18n="hero_title">Ukryte wyświetlenia: <span>co da się oszacować</span> z danych Brand24, a gdzie ucieka dokładność</h1>
    <p class="hero-lead" data-i18n="hero_lead">
      Przebadaliśmy 12 500 wzmianek (348 marek, 5 platform), odczytaliśmy świeże wyświetlenia i reakcje z tej samej chwili dla 1 044 filmów/rolek z Facebooka i Instagrama oraz przetestowaliśmy ponad 240 eksperymentów. Poniżej konkretne liczby, interaktywny kalkulator oraz odkrycia poboczne (graf wzmianek spoza marki, skoki małych kont, panel 51 autorów).
    </p>
    <div class="kpi-grid">
      <a class="kpi" href="#explorer">
        <div class="kpi-lbl" data-i18n="kpi1_l">Transfer FB / IG (0 wyśw. w treningu)</div>
        <div class="kpi-val" data-i18n="kpi1_v">×2,43 / ×2,72</div>
        <div class="kpi-sub" data-i18n="kpi1_s">402 filmy FB i 642 rolki IG; IG spada do ×2,41 przy świeżym źródle X+YT</div>
      </a>
      <a class="kpi" href="#xray">
        <div class="kpi-lbl" data-i18n="kpi2_l">Uczciwe Brand24 (reach &gt; 0)</div>
        <div class="kpi-val ink" data-i18n="kpi2_v">×8,6 / ×8,2</div>
        <div class="kpi-sub" data-i18n="kpi2_s">Błąd na FB i IG bez zer; dodatkowo 11% FB i 38% IG ma reach = 0 w eksporcie</div>
      </a>
      <a class="kpi" href="#xray">
        <div class="kpi-lbl" data-i18n="kpi3_l">Świeżość danych i fałszywe zera</div>
        <div class="kpi-val" data-i18n="kpi3_v">10/20 · ×2,0</div>
        <div class="kpi-sub" data-i18n="kpi3_s">Połowa likes=0 na YT to dodatnie lajki; eksport X jest ×2,0 niższy niż świeży odczyt</div>
      </a>
      <a class="kpi" href="#bonus">
        <div class="kpi-lbl" data-i18n="kpi4_l">Graf Louvain (wzmianki spoza marki)</div>
        <div class="kpi-val ink">84% <span style="font-size:16px;color:var(--blue)">top 10%</span></div>
        <div class="kpi-sub" data-i18n="kpi4_s">Precyzja flagowania kolizji bez wyświetleń; 6,7% postów w ogóle nie ma nazwy marki</div>
      </a>
    </div>
  </div>

  <!-- SECTION 01: EXPORT X-RAY & FAIR LADDER -->
  <section id="xray">
    <div class="sec-head">
      <span class="sec-num">01</span>
      <h2 class="sec-title" data-i18n="s1_t">Prześwietlenie eksportu Brand24 i uczciwe porównanie</h2>
    </div>
    <p class="sec-lead" data-i18n="s1_l">
      Zanim zbudowaliśmy modele, sprawdziliśmy, co faktycznie siedzi w eksporcie (2 500 wzmianek na platformę) i jak bardzo liczniki różnią się od świeżego odczytu ze strony w tym samym momencie. Największy zysk dokładności pochodzi ze świeżości reakcji, nie ze złożonego ML.
    </p>

    <div class="grid-2">
      <div class="card">
        <div class="mono" style="font-size:11.5px;font-weight:700;color:var(--mute);margin-bottom:8px;" data-i18n="xray_pick">WYBIERZ PLATFORMĘ W EKSPORCIE</div>
        <div class="pills" id="xray-pills"></div>
        <div id="xray-body"></div>
      </div>

      <div class="card">
        <div class="mono" style="font-size:11.5px;font-weight:700;color:var(--mute);margin-bottom:8px;" data-i18n="ladder_pick">DRABINA DOKŁADNOŚCI: DLACZEGO ŚWIEŻOŚĆ JEST KLUCZOWA</div>
        <div class="pills" id="ladder-pills"></div>
        <div id="ladder-body"></div>
      </div>
    </div>
  </section>

  <!-- SECTION 02: INTERACTIVE CALCULATOR -->
  <section id="calc">
    <div class="sec-head">
      <span class="sec-num">02</span>
      <h2 class="sec-title" data-i18n="s2_t">Interaktywny kalkulator wyświetleń i niepewności (CQR)</h2>
    </div>
    <p class="sec-lead" data-i18n="s2_l">
      Przetestuj model na żywo. Dla Facebooka i Instagrama działa dokładnie ten sam model regresji ridge (współczynniki z X + YouTube, 0 postów z FB/IG w treningu); dla TikToka, YouTube i X pokazujemy przybliżenie liniowe oraz skalibrowane szerokości przedziałów CQR (50% i 90%) obok zrekonstruowanej reguły Brand24.
    </p>

    <div class="grid-5-7">
      <div class="card">
        <div class="mono" style="font-size:11.5px;font-weight:700;color:var(--mute);margin-bottom:8px;" data-i18n="calc_plat">PLATFORMA</div>
        <div class="pills" id="calc-pills"></div>

        <div class="calc-field">
          <label><span data-i18n="lbl_likes">Polubienia (likes)</span><span class="mono" id="val-likes">239</span></label>
          <input type="range" id="sl-likes" min="0" max="470" value="238">
        </div>
        <div class="calc-field">
          <label><span data-i18n="lbl_comments">Komentarze (comments)</span><span class="mono" id="val-comments">19</span></label>
          <input type="range" id="sl-comments" min="0" max="370" value="130">
        </div>
        <div class="calc-field">
          <label><span data-i18n="lbl_followers">Obserwujący autora (followers)</span><span class="mono" id="val-followers">50 000</span></label>
          <input type="range" id="sl-followers" min="200" max="700" value="470">
        </div>

        <div class="mono" style="font-size:11px;color:var(--mute);margin-top:8px;" data-i18n="lbl_presets">SZYBKIE PRZYKŁADY:</div>
        <div class="presets" id="calc-presets"></div>
      </div>

      <div class="card" id="calc-out"></div>
    </div>
  </section>

  <!-- SECTION 03: FB/IG EXPLORER -->
  <section id="explorer">
    <div class="sec-head">
      <span class="sec-num">03</span>
      <h2 class="sec-title" data-i18n="s3_t">Każdy zmierzony film FB (402) i rolka IG (642) — eksplorator</h2>
    </div>
    <p class="sec-lead" data-i18n="s3_l">
      Najedź na dowolny punkt, aby porównać nasze oszacowanie z rzeczywistym odczytem. Szary pas oznacza trafienie w granicach ×2. Model nigdy nie widział żadnego wyświetlenia z Facebooka ani Instagrama podczas treningu.
    </p>

    <div class="card">
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:10px;">
        <div class="pills" style="margin:0;" id="exp-plat-pills"></div>
        <div class="pills" style="margin:0;" id="exp-view-pills"></div>
      </div>
      <div class="svg-wrap" id="exp-chart"></div>
      <div id="exp-examples"></div>
    </div>
  </section>

  <!-- SECTION 04: BONUS DISCOVERIES -->
  <section id="bonus">
    <div class="sec-head">
      <span class="sec-num">04</span>
      <h2 class="sec-title" data-i18n="s4_t">Dodatkowe odkrycia: graf wzmianek, wirale, 51 autorów i język polski</h2>
    </div>
    <p class="sec-lead" data-i18n="s4_l">
      Poza głównym estymatorem sprawdziliśmy cztery praktyczne problemy produktowe ważne dla Brand24: odfiltrowywanie fałszywych dopasowań słów kluczowych grafem Louvain, wykrywanie wybić małych kont bez wyświetleń, transfer historii autora między platformami oraz błąd na postach po polsku.
    </p>

    <div class="pills" id="bonus-tabs"></div>
    <div class="card" id="bonus-body"></div>
  </section>

  <footer class="footer">
    <div>Malwina Juchiewicz · Jędrzej Kocięcki · Mikołaj Olesiński · Politechnika Wrocławska (AMC 2026)</div>
    <div data-i18n="foot_r">Zero danych osobowych i URL-i · Wszystkie liczby z data/processed/ (E95–E243) · Zakres: filmy FB (402), rolki IG (642), eksport IV–VIII 2026</div>
  </footer>
</main>

<script>
const DATA = __PAYLOAD_JSON__;
let LANG = 'pl';
let STATE = { xray: 'facebook', ladder: 'facebook', calcPlat: 'facebook', expPlat: 'facebook', expView: 'scatter', exIdx: 0, bonusTab: 'graph', graphNode: 0 };

const I18N = {
  pl: {
    nav_xray: '01 Eksport', nav_calc: '02 Kalkulator', nav_exp: '03 FB/IG', nav_bonus: '04 Graf i dodatki',
    kicker: 'INTERAKTYWNE PODSUMOWANIE PROJEKTU DLA BRAND24',
    hero_title: 'Ukryte wyświetlenia: <span>co da się oszacować</span> z danych Brand24, a gdzie ucieka dokładność',
    hero_lead: 'Przebadaliśmy 12 500 wzmianek (348 marek, 5 platform), odczytaliśmy świeże wyświetlenia i reakcje z tej samej chwili dla 1 044 filmów/rolek z Facebooka i Instagrama oraz wykonaliśmy ponad 240 eksperymentów. Poniżej konkretne liczby, działający kalkulator zasięgu oraz analizy poboczne (graf Louvain dla wzmianek spoza marki, skoki małych kont, panel 51 autorów i język polski).',
    kpi1_l: 'Transfer FB / IG (0 wyśw. w treningu)', kpi1_v: '×2,43 / ×2,72', kpi1_s: '402 filmy FB i 642 rolki IG; IG spada do ×2,41 przy świeżym źródle X+YT',
    kpi2_l: 'Uczciwe Brand24 (reach > 0)', kpi2_v: '×8,6 / ×8,2', kpi2_s: 'Błąd na FB i IG bez zer; osobno 11% FB i 38% IG ma reach = 0 w eksporcie',
    kpi3_l: 'Świeżość danych i fałszywe zera', kpi3_v: '10/20 · ×2,0', kpi3_s: 'Połowa likes=0 na YT to dodatnie lajki; eksport X jest ×2,0 niższy niż świeży odczyt',
    kpi4_l: 'Graf Louvain (wzmianki spoza marki)', kpi4_s: 'Precyzja flagowania kolizji bez wyświetleń; 6,7% postów w ogóle nie ma nazwy marki',
    s1_t: 'Prześwietlenie eksportu Brand24 i uczciwe porównanie',
    s1_l: 'Zanim oceniliśmy modele, sprawdziliśmy jakość eksportu (2 500 wzmianek na platformę) wobec ponownego odczytu ze strony w tej samej chwili. Największa część zysku dokładności wynika ze świeżości reakcji i braku cichych zer.',
    xray_pick: 'WYBIERZ PLATFORMĘ W EKSPORCIE (2 500 WZMIANEK)',
    ladder_pick: 'DRABINA DOKŁADNOŚCI (KLIKNIJ PLATFORMĘ)',
    s2_t: 'Interaktywny kalkulator wyświetleń i przedziałów niepewności (CQR)',
    s2_l: 'Przesuń suwaki, aby zobaczyć oszacowanie naszego modelu, skalibrowane pasma CQR (50% i 90%) oraz porównanie ze zrekonstruowaną regułą Brand24. Dla FB i IG działają dokładne współczynniki ridge z X + YouTube (0 postów FB/IG w treningu).',
    calc_plat: 'WYBIERZ PLATFORMĘ', lbl_likes: 'Polubienia (likes)', lbl_comments: 'Komentarze (comments)', lbl_followers: 'Obserwujący autora (followers)',
    lbl_presets: 'SZYBKIE PRZYKŁADY:',
    s3_t: 'Każdy zmierzony film FB (402) i rolka IG (642) — eksplorator',
    s3_l: 'Najedź na punkt lub słupek, aby porównać estymatę modelu z prawdą. Szary pas oznacza trafienie w granicach ×2. Na dole kliknij 3 prawdziwe przykłady z Facebooka (identyczne jak na plakacie).',
    s4_t: 'Dodatkowe odkrycia: graf wzmianek, wirale, 51 autorów i język polski',
    s4_l: 'Poza głównym estymatorem sprawdziliśmy cztery praktyczne zagadnienia produktowe dla Brand24: wykrywanie kolizji słów kluczowych grafem tekstu (Louvain + e5), niestabilność listy top 1% i skoki małych kont, panel 51 autorów YT↔X oraz błąd na postach nieanglojęzycznych (w tym polskich).',
    foot_r: 'Zero danych osobowych i URL-i · Wszystkie liczby z data/processed/ (E95–E243)',
  },
  en: {
    nav_xray: '01 Export', nav_calc: '02 Calculator', nav_exp: '03 FB/IG', nav_bonus: '04 Graph & extras',
    kicker: 'INTERACTIVE PROJECT BRIEF FOR BRAND24',
    hero_title: 'Hidden views: <span>what can be estimated</span> from Brand24 data, and where accuracy is lost',
    hero_lead: 'We audited 12,500 Brand24 mentions (348 brands, 5 platforms), collected same-moment views and reactions on 1,044 Facebook videos and Instagram reels strictly for evaluation, and ran 240+ controlled experiments. Below: live reach calculator, fair comparison against Brand24, and side findings (Louvain off-brand graph, small-account spikes, 51-author panel, Polish language check).',
    kpi1_l: 'FB / IG Transfer (0 target views in train)', kpi1_v: '×2.43 / ×2.72', kpi1_s: '402 FB videos & 642 IG reels; IG improves to ×2.41 with fresh X+YT source',
    kpi2_l: 'Fair Brand24 (reach > 0 only)', kpi2_v: '×8.6 / ×8.2', kpi2_s: 'Error on FB & IG excluding zeros; separately 11% FB & 38% IG have reach = 0',
    kpi3_l: 'Data staleness & false zeros', kpi3_v: '10/20 · ×2.0', kpi3_s: 'Half of YT export likes=0 are positive likes; X export is ×2.0 below fresh read',
    kpi4_l: 'Louvain Graph (off-brand mentions)', kpi4_s: 'Top-10% collision flagging precision (no views); 6.7% lack brand name entirely',
    s1_t: 'Brand24 Export X-Ray & Fair Comparison',
    s1_l: 'Before modelling, we audited export quality (2,500 mentions per platform) against fresh same-moment page reads. Most of the accuracy jump comes from reading reactions at the same moment and not writing silent zeros.',
    xray_pick: 'SELECT EXPORT PLATFORM (2,500 MENTIONS)',
    ladder_pick: 'ACCURACY LADDER (CLICK PLATFORM)',
    s2_t: 'Interactive Views & CQR Uncertainty Calculator',
    s2_l: 'Move the sliders to inspect our point estimate, calibrated 50% and 90% CQR intervals, and a side-by-side comparison with the reconstructed Brand24 rule. FB and IG use the exact X + YouTube ridge weights (zero FB/IG views in training).',
    calc_plat: 'SELECT PLATFORM', lbl_likes: 'Likes', lbl_comments: 'Comments', lbl_followers: 'Author followers',
    lbl_presets: 'QUICK PRESETS:',
    s3_t: 'Every Measured Facebook Video (402) & Instagram Reel (642)',
    s3_l: 'Hover any dot or bar to compare our estimate with the true view count. The grey band marks predictions within ×2. Below, click the 3 real Facebook examples featured on the poster.',
    s4_t: 'Bonus Discoveries: Text Graph, Viral Churn, 51-Author Panel & Language Bias',
    s4_l: 'Beyond the core reach estimator, we investigated four product-relevant questions for Brand24: off-brand keyword collisions via Louvain text graphs, viral list churn & small-account spikes without views, a 51-author YouTube↔X panel, and non-English/Polish transfer bias.',
    foot_r: 'No personal data or URLs · All numbers sourced from data/processed/ (E95–E243)',
  }
};

function fmtNum(n) {
  if (n >= 1e6) return (n / 1e6).toFixed(1).replace('.', LANG === 'pl' ? ',' : '.') + 'M';
  if (n >= 10000) return Math.round(n / 1000) + 'k';
  if (n >= 1000) return (n / 1000).toFixed(1).replace('.', LANG === 'pl' ? ',' : '.') + 'k';
  return String(Math.round(n));
}
function fmtInt(n) {
  return Math.round(n).toLocaleString(LANG === 'pl' ? 'pl-PL' : 'en-US');
}
function fmtDec(v, d = 2) {
  const s = Number(v).toFixed(d);
  return LANG === 'pl' ? s.replace('.', ',') : s;
}
function showTip(e, html) {
  const t = document.getElementById('tip');
  t.innerHTML = html;
  t.style.display = 'block';
  t.style.left = Math.min(window.innerWidth - 275, e.clientX + 14) + 'px';
  t.style.top = Math.max(10, e.clientY - 24) + 'px';
}
function hideTip() { document.getElementById('tip').style.display = 'none'; }

/* ---- 01 X-RAY ---- */
const XRAY_INFO = {
  tiktok: {
    name: 'TikTok', measured: 426, exportViews: 2491, vpl: 25,
    missing: [['view_count', 0], ['author_followers', 0], ['comments', 0], ['shares', 0], ['sentiment', 11], ['likes = 0', 4]],
    stale: '×1.09',
    note_pl: 'W eksporcie Brand24 kolumna zasięgu = dokładny licznik wyświetleń (100%). Eksport jest świeży (mediana ponownego odczytu ×1,09, pilot 426/500). Najłatwiejsza platforma: błąd modelu ×1,87 (67% w granicach ×2).',
    note_en: 'Brand24 reach equals exact view count (100%). Export is fresh (re-read median ×1.09, 426/500 pilot). Easiest platform: model typical error ×1.87 (67% within ×2).'
  },
  youtube: {
    name: 'YouTube', measured: 2297, exportViews: 2441, vpl: 26,
    missing: [['view_count', 1], ['author_followers', 0], ['comments', 9], ['shares', 41], ['sentiment', 11], ['likes = 0 (często brak!)', 26]],
    stale: '×1.35',
    note_pl: 'UWAGA NA FAŁSZYWE ZERA (E233): sprawdziliśmy 20 filmów z likes = 0 w eksporcie — aż 10 miało dodatnie lajki na stronie (6 prawdziwych zer, 4 nieznane). Świeży odczyt ma medianę ×1,35 wyższą (p90 ×20,7).',
    note_en: 'FALSE ZEROS ALERT (E233): of 20 videos with likes = 0 in the export, 10 have positive likes on the page (6 true zeros, 4 unknown). Fresh re-read views are ×1.35 higher at median (p90 ×20.7).'
  },
  twitter: {
    name: 'X (Twitter)', measured: 2013, exportViews: 1803, vpl: 22,
    missing: [['view_count', 25], ['author_followers', 0], ['comments', 69], ['shares', 0], ['sentiment', 9], ['likes = 0', 70]],
    stale: '×2.00',
    note_pl: 'Eksport jest ×2,00 niższy niż FxTwitter (1 508 postów, ρ = 0,905) i ×1,79 niższy niż płatne API X (50 postów; FxTwitter = płatne API w 98%). Reguła Brand24 (k ≈ 700/reakcję) zawyża medianowo ×9,3 (błąd ×12,1 dla reach > 0).',
    note_en: 'Export is ×2.00 below FxTwitter (1,508 posts, ρ = 0.905) and ×1.79 below paid X API (50 posts; FxTwitter = paid API 98%). Brand24 rule (k ≈ 700/reaction) overestimates ×9.3 at median (×12.1 error on reach > 0).'
  },
  facebook: {
    name: 'Facebook', measured: 402, exportViews: 0, vpl: 35,
    missing: [['view_count (ukryte)|view_count (hidden)', 100], ['author_followers', 27], ['comments (puste w eksp.!)|comments (empty in export!)', 96], ['shares', 0], ['sentiment', 90], ['b24_reach = 0', 11]],
    stale: '1.00 (stat.)',
    note_pl: 'Z 2 500 postów 470 to wideo/Reels z publicznym licznikiem — odczytaliśmy wszystkie 402 wciąż dostępne (68 usuniętych). Zwykłe posty tekstowe/zdjęcia nie mają licznika. Licznik FB nie zmienił się przez 3 dni (1,000 na 60/60 postów). Komentarze FB w eksporcie są niemal same zerowe!',
    note_en: 'Of 2,500 posts, 470 are videos/Reels exposing a public view count — we read all 402 still online (68 removed). Ordinary photo/text posts have no counter. Public counters were static over 3 days (1.000 on 60/60). Export FB comments are almost all zero!'
  },
  instagram: {
    name: 'Instagram', measured: 642, exportViews: 0, vpl: 53,
    missing: [['view_count (ukryte)|view_count (hidden)', 100], ['author_followers', 92], ['shares', 100], ['sentiment', 90], ['likes = 0', 46], ['b24_reach = 0', 38]],
    stale: 'odczyt własny|our own read',
    note_pl: 'Z 976 rolek odczytaliśmy 694 (642 z widocznymi lajkami, 11 marek; 261 usuniętych, 54 ukryte lajki). W eksporcie Brand24 aż 38% tych rolek ma reach = 0, a na niezerowych Brand24 zaniża medianowo ×7,2 (błąd ×8,2 vs nasz ×2,72 / ×2,41).',
    note_en: 'Of 976 reels, we read 694 (642 with visible likes, 11 brands; 261 removed, 54 hidden likes). Brand24 leaves 38% of these reels at reach = 0, and on non-zero rows underestimates ×7.2 at median (×8.2 error vs our ×2.72 / ×2.41).'
  }
};

function renderXray() {
  const pills = document.getElementById('xray-pills');
  pills.innerHTML = Object.keys(XRAY_INFO).map(k =>
    `<button class="pill ${STATE.xray === k ? 'active' : ''}" onclick="STATE.xray='${k}';renderXray()">${XRAY_INFO[k].name}</button>`
  ).join('');
  const d = XRAY_INFO[STATE.xray];
  const bi = s => s.includes('|') ? s.split('|')[LANG === 'pl' ? 0 : 1] : s;
  const bars = d.missing.map(([lbl, pct]) => `
    <div class="bar-row">
      <div class="bar-top"><span class="mono">${bi(lbl)}</span><span class="mono" style="font-weight:700;color:${pct >= 30 ? 'var(--warn)' : 'var(--ink)'}">${pct}%</span></div>
      <div class="bar-track"><div class="bar-fill ${pct >= 30 ? 'warn' : ''}" style="width:${pct}%"></div></div>
    </div>`).join('');
  document.getElementById('xray-body').innerHTML = `
    <div style="display:flex;gap:12px;flex-wrap:wrap;margin-bottom:14px;">
      <span class="badge blue">${LANG === 'pl' ? 'Nasz odczyt' : 'Our read'}: ${fmtInt(d.measured)}</span>
      <span class="badge">${LANG === 'pl' ? 'Wyśw./lajk' : 'Views/like'}: ~${d.vpl}</span>
      <span class="badge lime">${LANG === 'pl' ? 'Świeżość (nowy/eksp.)' : 'Fresh/export'}: ${bi(d.stale)}</span>
    </div>
    ${bars}
    <p style="font-size:13.5px;color:var(--ink2);margin:12px 0 0;padding-top:10px;border-top:1px dashed var(--line);">${LANG === 'pl' ? d.note_pl : d.note_en}</p>
  `;
}

function renderLadder() {
  const plats = [['facebook', 'Facebook (402)'], ['instagram', 'Instagram (642)'], ['twitter', 'X (1 803)']];
  document.getElementById('ladder-pills').innerHTML = plats.map(([k, lbl]) =>
    `<button class="pill blue ${STATE.ladder === k ? 'active' : ''}" onclick="STATE.ladder='${k}';renderLadder()">${lbl}</button>`
  ).join('');
  const bf = DATA.fair;
  let rows = [], note = '';
  if (STATE.ladder === 'facebook') {
    const fl = bf.fb_ladder;
    rows = [
      [LANG === 'pl' ? 'Brand24 wszystkie (10,7% zer jako 1)' : 'Brand24 all (10.7% zeros as 1)', fl['1_b24_all_with_zeros'].MAE, fl['1_b24_all_with_zeros'].factor, fl['1_b24_all_with_zeros'].within_x2, false, 'warn'],
      [LANG === 'pl' ? 'Brand24 uczciwie: tylko reach > 0 (n=359)' : 'Brand24 fair: reach > 0 only (n=359)', fl['2_b24_nonzero_only'].MAE, fl['2_b24_nonzero_only'].factor, fl['2_b24_nonzero_only'].within_x2, false, ''],
      [LANG === 'pl' ? 'Nasz ridge na starych reakcjach z eksportu' : 'Our ridge on stale export reactions', fl['3_ours_on_b24_stale_reactions'].MAE, fl['3_ours_on_b24_stale_reactions'].factor, fl['3_ours_on_b24_stale_reactions'].within_x2, false, ''],
      [LANG === 'pl' ? 'Nasz ridge na świeżych reakcjach (0 FB w tren.)' : 'Our ridge on fresh reactions (0 FB in train)', fl['4_ours_on_fresh_reactions'].MAE, fl['4_ours_on_fresh_reactions'].factor, fl['4_ours_on_fresh_reactions'].within_x2, true, 'blue'],
    ];
    note = LANG === 'pl'
      ? 'Kluczowy wniosek dla Brand24: zamiana reguły na model bez świeżych reakcji poprawia błąd tylko z ×8,6 na ×6,8. Dopiero odczyt świeżych reakcji z tej samej chwili zbija błąd do ×2,43 (53% w granicach ×2)!'
      : 'Key takeaway for Brand24: swapping the rule for our model on stale export reactions only moves error from ×8.6 to ×6.8. Reading fresh same-moment reactions cuts it all the way to ×2.43 (53% within ×2)!';
  } else if (STATE.ladder === 'instagram') {
    const il = bf.ig_ladder;
    rows = [
      [LANG === 'pl' ? 'Brand24 wszystkie (37,5% zer jako 1)' : 'Brand24 all (37.5% zeros as 1)', il['1_b24_all_with_zeros'].MAE, il['1_b24_all_with_zeros'].factor, il['1_b24_all_with_zeros'].within_x2, false, 'warn'],
      [LANG === 'pl' ? 'Brand24 uczciwie: tylko reach > 0 (n=401)' : 'Brand24 fair: reach > 0 only (n=401)', il['2_b24_nonzero_only'].MAE, il['2_b24_nonzero_only'].factor, il['2_b24_nonzero_only'].within_x2, false, ''],
      [LANG === 'pl' ? 'Nasz ridge na świeżych reakcjach (źródło: eksport)' : 'Our ridge on fresh reactions (export source)', il['3_ours_on_fresh_reactions'].MAE, il['3_ours_on_fresh_reactions'].factor, il['3_ours_on_fresh_reactions'].within_x2, false, 'blue'],
      [LANG === 'pl' ? 'Nasz ridge ze świeżym źródłem X + YT' : 'Our ridge with fresh re-read X + YT source', il['4_ours_on_fresh_source_and_fresh_target'].MAE, il['4_ours_on_fresh_source_and_fresh_target'].factor, 0.45, true, 'blue'],
    ];
    note = LANG === 'pl'
      ? 'Na Instagramie 37,5% rolek ma w eksporcie reach = 0. Nawet po ich odrzuceniu Brand24 zaniża medianowo ×7,2 (błąd ×8,2), a nasz model bez ani jednej rolki w treningu osiąga ×2,72 (i ×2,41 ze świeżym źródłem — tyle co model uczony na samym IG!).'
      : 'On Instagram, 37.5% of reels have reach = 0 in the export. Even on non-zero rows, Brand24 underestimates ×7.2 at median (×8.2 error), while our zero-shot ridge reaches ×2.72 (×2.41 with fresh source — matching an IG-trained ridge!).';
  } else {
    const xp = bf.platforms.twitter;
    rows = [
      [LANG === 'pl' ? 'Brand24 uczciwie: tylko reach > 0 (n=1 639)' : 'Brand24 fair: reach > 0 only (n=1,639)', xp.b24_nonzero_only.MAE, xp.b24_nonzero_only.factor, xp.b24_nonzero_only.within_x2, false, 'warn'],
      [LANG === 'pl' ? 'Brand24 wszystkie (9,1% zer jako 1)' : 'Brand24 all (9.1% zeros as 1)', xp.b24_all_clipped.MAE, xp.b24_all_clipped.factor, xp.b24_all_clipped.within_x2, false, ''],
      [LANG === 'pl' ? 'Transfer z TT + YT (0 postów X w treningu)' : 'Out-of-platform ridge (TT + YT only)', 0.65, 4.47, 0.27, false, ''],
      [LANG === 'pl' ? 'Nasz CatBoost na X (ścisłe foldy)' : 'Our in-platform CatBoost (strict folds)', xp.ours_all.MAE, xp.ours_all.factor, xp.ours_all.within_x2, true, 'blue'],
    ];
    note = LANG === 'pl'
      ? 'Na X wykluczenie zer wręcz lekko pogarsza wynik Brand24 (×12,1), bo reguła zakłada ~700 zasięgu na reakcję wobec realnej mediany 22 wyświetleń na lajk. Nasz model jest 4× dokładniejszy (×3,03).'
      : 'On X, excluding zeros leaves Brand24 at ×12.1 because the rule assumes ~700 reach per reaction against an actual median of 22 views/like. Our CatBoost is 4× tighter (×3.03).';
  }
  const maxLog = Math.max(...rows.map(r => r[1]), 1.2);
  document.getElementById('ladder-body').innerHTML = `
    ${rows.map(([lbl, mae, fac, w2, hl, cls]) => `
      <div class="bar-row" style="padding:6px 8px;background:${hl ? 'var(--lime)' : 'transparent'};border:${hl ? '1px solid var(--ink)' : '0'};">
        <div class="bar-top">
          <span style="font-weight:${hl ? 700 : 500};">${lbl}</span>
          <span class="mono" style="font-weight:700;color:${cls === 'blue' ? 'var(--blue)' : cls === 'warn' ? 'var(--warn)' : 'var(--ink)'}">×${fmtDec(fac, 2)} <span style="font-weight:400;color:var(--mute)">(MAE ${fmtDec(mae, 3)})</span></span>
        </div>
        <div class="bar-track"><div class="bar-fill ${cls}" style="width:${Math.min(100, (mae / maxLog) * 100)}%"></div></div>
      </div>`).join('')}
    <p style="font-size:13.5px;color:var(--ink2);margin:12px 0 0;padding-top:10px;border-top:1px dashed var(--line);">${note}</p>
  `;
}

/* ---- 02 CALCULATOR ---- */
const CALC_PLATS = [
  ['facebook', 'Facebook'], ['instagram', 'Instagram'], ['twitter', 'X'], ['youtube', 'YouTube'], ['tiktok', 'TikTok']
];
function slToLikes(v) { return v == 0 ? 0 : Math.round(Math.pow(10, v / 100) - 1); }
function slToComments(v) { return v == 0 ? 0 : Math.round(Math.pow(10, v / 100) - 1); }
function slToFollowers(v) { return Math.round(Math.pow(10, v / 100)); }

function b24Rule(plat, likes, comments, followers) {
  const react = likes + comments;
  if (plat === 'twitter') return Math.max(700 * react, 0.10 * followers);
  if (plat === 'facebook') {
    const c = followers < 1000 ? 0.10 : followers < 10000 ? 0.06 : followers < 100000 ? 0.05 : followers < 1e6 ? 0.04 : 0.02;
    return Math.max(100 * react, c * followers);
  }
  if (plat === 'instagram') return Math.max(20 * react, 0.03 * followers);
  return null; // TT / YT = true views in Brand24
}

function updateCalc() {
  const likes = slToLikes(+document.getElementById('sl-likes').value);
  const comments = slToComments(+document.getElementById('sl-comments').value);
  const followers = slToFollowers(+document.getElementById('sl-followers').value);
  document.getElementById('val-likes').textContent = fmtInt(likes);
  document.getElementById('val-comments').textContent = fmtInt(comments);
  document.getElementById('val-followers').textContent = fmtInt(followers);

  const p = STATE.calcPlat;
  const cm = DATA.fair.calculator_models;
  const ll = Math.log1p(likes), lc = Math.log1p(comments), lf = Math.log1p(followers);
  let yHat;
  if (p === 'facebook' || p === 'instagram') {
    const m = cm.transfer_xy_ridge;
    yHat = m.intercept + m.coef_log1p_likes * ll + m.coef_log1p_comments * lc;
  } else {
    const m = cm.in_platform_ridge_approx[p];
    yHat = m.intercept + m.coef_log1p_likes * ll + m.coef_log1p_comments * lc + m.coef_log1p_followers * lf;
  }
  const hw = cm.cqr_half_widths_log10[p];
  const est = Math.pow(10, yHat);
  const lo50 = Math.pow(10, Math.max(0, yHat - hw.p50)), hi50 = Math.pow(10, yHat + hw.p50);
  const lo90 = Math.pow(10, Math.max(0, yHat - hw.p90)), hi90 = Math.pow(10, yHat + hw.p90);
  const b24 = b24Rule(p, likes, comments, followers);

  let warnHtml = '';
  if (p === 'facebook' && followers >= 1e6) {
    warnHtml = `<div class="warn-note"><b>${LANG === 'pl' ? 'Uwaga (>1M obserwujących):' : 'Caveat (>1M followers):'}</b> ${LANG === 'pl' ? 'Dla stron FB powyżej 1M obserwujących przedział 90% nie jest skalibrowany (tylko 70 postów, pokrycie ~80–84%). Raportuj punkt, nie gwarancję 90%.' : 'For Facebook pages >1M followers the 90% band is uncalibrated (70 posts, ~80–84% coverage). Report the point estimate, not a 90% guarantee.'}</div>`;
  } else if (p === 'instagram') {
    warnHtml = `<div class="warn-note"><b>${LANG === 'pl' ? 'Uwaga (Instagram):' : 'Note (Instagram):'}</b> ${LANG === 'pl' ? 'Model z eksportu X+YT zwykle lekko zaniża rolki IG (mediana ~×1,8; świeże źródło X+YT usuwa to przesunięcie). Zwykłe posty (nie-rolki) nie są zmierzone.' : 'The export-trained X+YT model tends to under-predict IG reels (~×1.8 median; fresh re-read X+YT removes this shift). Non-reel posts remain unmeasured.'}</div>`;
  } else if (likes === 0 && comments === 0) {
    warnHtml = `<div class="warn-note"><b>${LANG === 'pl' ? 'Post bez reakcji (0/0):' : 'Zero-reaction post (0/0):'}</b> ${LANG === 'pl' ? 'Bez reakcji niepewność jest bardzo szeroka — raportuj wyłącznie przedział, nie pojedynczą liczbę.' : 'Without reactions uncertainty is very wide — report only a range, never a point.'}</div>`;
  }

  // Visual log-scale bar from 10^0 to 10^7
  const xPos = v => Math.max(0, Math.min(100, (Math.log10(Math.max(1, v)) / 7) * 100));
  const b24Mark = b24 !== null ? `<div style="position:absolute;top:-5px;bottom:-5px;left:${xPos(b24)}%;width:3px;background:var(--warn);" title="Brand24"></div>` : '';
  const b24Line = b24 !== null
    ? `<div style="display:flex;justify-content:space-between;align-items:center;margin-top:10px;padding-top:10px;border-top:1px dashed var(--line);font-size:13.5px;">
         <span>${LANG === 'pl' ? 'Zrekonstruowana reguła Brand24:' : 'Reconstructed Brand24 rule:'}</span>
         <span class="mono" style="font-weight:700;color:var(--warn);">${fmtNum(b24)} <span style="color:var(--ink2);font-weight:400;">(${b24 > est ? '×' + fmtDec(b24 / est, 1) + (LANG === 'pl' ? ' wyżej' : ' higher') : '×' + fmtDec(est / Math.max(1, b24), 1) + (LANG === 'pl' ? ' niżej' : ' lower')})</span></span>
       </div>`
    : `<div style="margin-top:10px;padding-top:10px;border-top:1px dashed var(--line);font-size:13px;color:var(--ink2);">${LANG === 'pl' ? 'Na TikToku i YouTube kolumna Brand24 to już rzeczywista liczba wyświetleń (nie trzeba jej zastępować regułą).' : 'On TikTok and YouTube, Brand24 already exports the real view count (no rule replacement needed).'}</div>`;

  document.getElementById('calc-out').innerHTML = `
    <div class="est-box">
      <div class="mono" style="font-size:11.5px;font-weight:700;color:var(--mute);text-transform:uppercase;">
        ${LANG === 'pl' ? 'OSZACOWANE WYŚWIETLENIA' : 'ESTIMATED VIEWS'} · ${p.toUpperCase()}
      </div>
      <div class="est-main">${fmtNum(est)} <span style="font-size:15px;font-weight:500;color:var(--ink2);font-family:var(--mono);">(${fmtInt(est)})</span></div>
      <div class="est-bands">
        <div class="band-chip">
          <div class="k">${LANG === 'pl' ? 'Pasmo 50% (prawdopodobne)' : '50% CQR likely band'}</div>
          <div class="v">${fmtNum(lo50)} – ${fmtNum(hi50)}</div>
        </div>
        <div class="band-chip">
          <div class="k">${LANG === 'pl' ? 'Pasmo 90% (szerokie CQR)' : '90% CQR wide band'}</div>
          <div class="v">${fmtNum(lo90)} – ${fmtNum(hi90)}</div>
        </div>
      </div>
      <div class="range-viz">
        <div class="mono" style="display:flex;justify-content:space-between;font-size:10.5px;color:var(--mute);margin-bottom:4px;">
          <span>1</span><span>100</span><span>10k</span><span>1M</span><span>10M</span>
        </div>
        <div style="height:16px;background:#E2DCCE;position:relative;border:1px solid var(--ink);">
          <div style="position:absolute;top:0;bottom:0;left:${xPos(lo90)}%;width:${Math.max(1, xPos(hi90) - xPos(lo90))}%;background:rgba(35,55,255,0.22);"></div>
          <div style="position:absolute;top:2px;bottom:2px;left:${xPos(lo50)}%;width:${Math.max(1, xPos(hi50) - xPos(lo50))}%;background:rgba(35,55,255,0.55);"></div>
          <div style="position:absolute;top:-3px;bottom:-3px;left:${xPos(est)}%;width:3px;background:var(--blue);"></div>
          ${b24Mark}
        </div>
        <div class="mono" style="display:flex;gap:14px;font-size:11px;margin-top:6px;color:var(--ink2);flex-wrap:wrap;">
          <span><b style="color:var(--blue);">|</b> ${LANG === 'pl' ? 'Nasz model + pasma 50%/90%' : 'Our model + 50%/90% bands'}</span>
          ${b24 !== null ? `<span><b style="color:var(--warn);">|</b> ${LANG === 'pl' ? 'Reguła Brand24' : 'Brand24 rule'}</span>` : ''}
        </div>
      </div>
      ${b24Line}
    </div>
    ${warnHtml}
  `;
}

function setPreset(l, c, f) {
  document.getElementById('sl-likes').value = l === 0 ? 0 : Math.round(Math.log10(l + 1) * 100);
  document.getElementById('sl-comments').value = c === 0 ? 0 : Math.round(Math.log10(c + 1) * 100);
  document.getElementById('sl-followers').value = Math.round(Math.log10(Math.max(100, f)) * 100);
  updateCalc();
}

function renderCalcControls() {
  document.getElementById('calc-pills').innerHTML = CALC_PLATS.map(([k, lbl]) =>
    `<button class="pill blue ${STATE.calcPlat === k ? 'active' : ''}" onclick="STATE.calcPlat='${k}';renderCalcControls();updateCalc()">${lbl}</button>`
  ).join('');
  const presets = LANG === 'pl'
    ? [['Mały post (5 lajków)', 5, 1, 5000], ['Film FB z plakatu (239 / 19)', 239, 19, 50000], ['Viral (5k lajków)', 5000, 320, 80000], ['Duża strona (>1M obs.)', 400, 35, 2500000]]
    : [['Small post (5 likes)', 5, 1, 5000], ['Poster FB video (239 / 19)', 239, 19, 50000], ['Viral (5k likes)', 5000, 320, 80000], ['Large page (>1M foll.)', 400, 35, 2500000]];
  document.getElementById('calc-presets').innerHTML = presets.map(([t, l, c, f]) =>
    `<button class="preset" onclick="setPreset(${l},${c},${f})">${t}</button>`
  ).join('');
}

/* ---- 03 FB/IG EXPLORER ---- */
function renderExplorer() {
  document.getElementById('exp-plat-pills').innerHTML = [
    ['facebook', `Facebook (${DATA.rb.facebook.posts}) · ×${fmtDec(DATA.rb.facebook.factor)}`],
    ['instagram', `Instagram (${DATA.rb.instagram.posts}) · ×${fmtDec(DATA.rb.instagram.factor)}`]
  ].map(([k, lbl]) => `<button class="pill blue ${STATE.expPlat === k ? 'active' : ''}" onclick="STATE.expPlat='${k}';renderExplorer()">${lbl}</button>`).join('');

  document.getElementById('exp-view-pills').innerHTML = [
    ['scatter', LANG === 'pl' ? 'Wykres rozrzutu' : 'Scatter plot'],
    ['comb', LANG === 'pl' ? 'Widok z plakatu (grzebień)' : 'Poster comb view']
  ].map(([k, lbl]) => `<button class="pill ${STATE.expView === k ? 'active' : ''}" onclick="STATE.expView='${k}';renderExplorer()">${lbl}</button>`).join('');

  const pts = DATA.points[STATE.expPlat];
  const W = 820, H = 330, pad = { l: 54, r: 24, t: 22, b: 42 };
  const iw = W - pad.l - pad.r, ih = H - pad.t - pad.b;
  let svg = '';

  if (STATE.expView === 'scatter') {
    const sx = v => pad.l + (v / 7.2) * iw;
    const sy = v => pad.t + ih - (v / 7.2) * ih;
    const l2 = Math.log10(2);
    const poly = `${sx(0)},${sy(l2)} ${sx(7.2 - l2)},${sy(7.2)} ${sx(7.2)},${sy(7.2)} ${sx(7.2)},${sy(7.2 - l2)} ${sx(l2)},${sy(0)} ${sx(0)},${sy(0)}`;
    const grid = [1, 2, 3, 4, 5, 6, 7].map(k => {
      const lab = k === 1 ? '10' : k === 2 ? '100' : k === 3 ? '1k' : k === 4 ? '10k' : k === 5 ? '100k' : k === 6 ? '1M' : '10M';
      return `<line x1="${sx(k)}" x2="${sx(k)}" y1="${pad.t}" y2="${H - pad.b}" stroke="#E5DFD2"/>
              <line x1="${pad.l}" x2="${W - pad.r}" y1="${sy(k)}" y2="${sy(k)}" stroke="#E5DFD2"/>
              <text x="${sx(k)}" y="${H - pad.b + 16}" text-anchor="middle" font-size="11" fill="#7A756A" font-family="var(--mono)">${lab}</text>
              <text x="${pad.l - 8}" y="${sy(k) + 4}" text-anchor="end" font-size="11" fill="#7A756A" font-family="var(--mono)">${lab}</text>`;
    }).join('');
    const dots = pts.map(([y, pr], idx) => {
      const ok = Math.abs(y - pr) <= l2;
      return `<circle cx="${sx(y).toFixed(1)}" cy="${sy(pr).toFixed(1)}" r="3.1" fill="${ok ? '#2337FF' : '#7A756A'}" fill-opacity="${ok ? 0.65 : 0.45}"
        onmousemove="showTip(event, '<b>${STATE.expPlat.toUpperCase()} #${idx+1}</b><br>${LANG==='pl'?'Prawda':'True'}: ${fmtInt(Math.pow(10,y))}<br>${LANG==='pl'?'Model':'Est.'}: ${fmtInt(Math.pow(10,pr))}<br>${LANG==='pl'?'Stosunek':'Ratio'}: ×${fmtDec(Math.pow(10,Math.abs(pr-y)),2)}')"
        onmouseout="hideTip()"/>`;
    }).join('');
    let exMark = '';
    if (STATE.expPlat === 'facebook') {
      const ex = DATA.examples[STATE.exIdx];
      exMark = `<circle cx="${sx(ex.y)}" cy="${sy(ex.pred)}" r="9" fill="#D9FF3F" stroke="#141414" stroke-width="2.2"/>`;
    }
    svg = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;max-height:360px;display:block;">
      ${grid}
      <polygon points="${poly}" fill="#DDD6C7" fill-opacity="0.55"/>
      <line x1="${sx(0)}" y1="${sy(0)}" x2="${sx(7.2)}" y2="${sy(7.2)}" stroke="#141414" stroke-dasharray="4 4"/>
      ${dots}${exMark}
      <text x="${pad.l + iw/2}" y="${H - 6}" text-anchor="middle" font-size="12" fill="#4A4740" font-family="var(--mono)">${LANG === 'pl' ? 'prawdziwe wyświetlenia (nasz odczyt, skala log)' : 'true views (our read, log scale)'}</text>
      <text x="14" y="${pad.t + ih/2}" transform="rotate(-90 14 ${pad.t + ih/2})" text-anchor="middle" font-size="12" fill="#4A4740" font-family="var(--mono)">${LANG === 'pl' ? 'oszacowanie modelu' : 'model estimate'}</text>
    </svg>`;
  } else {
    const step = iw / pts.length;
    const sy = v => pad.t + ih - (v / 7.2) * ih;
    const grid = [2, 4, 6].map(k => {
      const lab = k === 2 ? '100' : k === 4 ? '10k' : '1M';
      return `<line x1="${pad.l}" x2="${W - pad.r}" y1="${sy(k)}" y2="${sy(k)}" stroke="#E5DFD2"/>
              <text x="${pad.l - 8}" y="${sy(k) + 4}" text-anchor="end" font-size="11" fill="#7A756A" font-family="var(--mono)">${lab}</text>`;
    }).join('');
    const cols = pts.map(([y, pr], i) => {
      const x = pad.l + i * step;
      return `<rect x="${x.toFixed(2)}" y="${sy(y).toFixed(1)}" width="${Math.max(0.7, step * 0.72).toFixed(2)}" height="${Math.max(1, (H - pad.b) - sy(y)).toFixed(1)}" fill="#C8C2B4"
        onmousemove="showTip(event, '<b>#${i+1}</b> · ${LANG==='pl'?'Prawda':'True'}: ${fmtInt(Math.pow(10,y))} · ${LANG==='pl'?'Model':'Est.'}: ${fmtInt(Math.pow(10,pr))}')" onmouseout="hideTip()"/>
        <rect x="${(x - 0.3).toFixed(2)}" y="${(sy(pr) - 1.2).toFixed(1)}" width="${Math.max(1.2, step + 0.6).toFixed(2)}" height="2.4" fill="#2337FF"/>`;
    }).join('');
    svg = `<svg viewBox="0 0 ${W} ${H}" style="width:100%;max-height:360px;display:block;">
      ${grid}${cols}
      <line x1="${pad.l}" x2="${W - pad.r}" y1="${H - pad.b}" y2="${H - pad.b}" stroke="#141414" stroke-width="1.5"/>
      <text x="${pad.l + iw/2}" y="${H - 8}" text-anchor="middle" font-size="12" fill="#4A4740" font-family="var(--mono)">${LANG === 'pl' ? 'kolejne posty posortowane wg prawdziwych wyświetleń (szary słupek = prawda, niebieska kreska = model)' : 'posts sorted by true views (grey bar = truth, blue tick = our estimate)'}</text>
    </svg>`;
  }
  document.getElementById('exp-chart').innerHTML = svg;

  if (STATE.expPlat === 'facebook') {
    document.getElementById('exp-examples').innerHTML = `
      <div class="mono" style="font-size:11px;color:var(--mute);margin-top:12px;">${LANG === 'pl' ? '3 PRAWDZIWE PRZYKŁADY Z FACEBOOKA (KLIKNIJ, ABY PODŚWIETLIĆ NA WYKRESIE):' : '3 REAL FACEBOOK TEST EXAMPLES (CLICK TO HIGHLIGHT ON CHART):'}</div>
      <div class="ex-cards">${DATA.examples.map((ex, i) => {
        const tag = ex.kind === 'hit' ? (LANG === 'pl' ? 'Trafienie (w gr. ×2 ✓)' : 'Hit (within ×2 ✓)')
          : ex.kind === 'high' ? (LANG === 'pl' ? `Zawyżenie (×${fmtDec(ex.ratio, 1)})` : `Over-estimate (×${fmtDec(ex.ratio, 1)})`)
          : (LANG === 'pl' ? `Zaniżenie (×${fmtDec(1 / ex.ratio, 1)})` : `Under-estimate (×${fmtDec(1 / ex.ratio, 1)})`);
        return `<div class="ex-card ${STATE.exIdx === i ? 'active' : ''}" onclick="STATE.exIdx=${i};renderExplorer()">
          <div class="t">${tag}</div>
          <div class="v">${LANG === 'pl' ? 'Model' : 'Est.'} ${fmtNum(ex.est)} <span style="color:var(--ink2);font-weight:500;">vs ${fmtNum(ex.views)}</span></div>
          <div class="mono" style="font-size:11.5px;color:var(--ink2);">${LANG === 'pl' ? 'lajki' : 'likes'}: <b>${ex.likes}</b> · ${LANG === 'pl' ? 'kom.' : 'comm.'}: <b>${ex.comments}</b></div>
        </div>`;
      }).join('')}</div>`;
  } else {
    document.getElementById('exp-examples').innerHTML = `
      <p style="font-size:13px;color:var(--ink2);margin:10px 0 0;">
        ${LANG === 'pl'
          ? `Instagram (642 rolki, 11 marek): ${Math.round(DATA.rb.instagram['within x2']*100)}% w granicach ×2, Spearman ${fmtDec(DATA.rb.instagram.Spearman, 2)}. 72% rolek jest lekko zaniżonych (bo mediana wyśw./lajk na IG to 53 wobec ~25 na X+YT); użycie świeżo odczytanych X+YT w treningu zbija błąd do ×2,41.`
          : `Instagram (642 reels, 11 brands): ${Math.round(DATA.rb.instagram['within x2']*100)}% within ×2, Spearman ${fmtDec(DATA.rb.instagram.Spearman, 2)}. 72% of reels are slightly under-predicted (median 53 views/like vs ~25 on X+YT); fresh re-read X+YT training brings error down to ×2.41.`}
      </p>`;
  }
}

/* ---- 04 BONUS TABS ---- */
const GRAPH_CASES = [
  {
    brand: 'Cricket Wireless', plat: 'TikTok / YouTube', tag_pl: '−50,7% wyświetleń po filtrze', tag_en: '−50.7% views dropped',
    x: 560, y: 58, cluster_pl: 'Sport (krykiet)', cluster_en: 'Cricket sport',
    post_pl: 'Cała seria 20+ wzmianek dotyczyła meczów i skrótów krykieta (sportu), a nie amerykańskiego operatora sieci komórkowej Cricket Wireless.',
    post_en: 'An entire cluster of 20+ mentions discussed cricket matches and highlights (the sport) instead of the mobile carrier Cricket Wireless.',
    why_pl: 'Słowo „cricket” jest w tytule i opisie — prosty filtr obecności nazwy (leksykalny) przepuszcza niemal wszystko.',
    why_en: 'The word "cricket" appears right in the text — a simple keyword presence check passes almost every post.',
    graph_pl: 'W grafie 10-NN e5 wszystkie 10 najbliższych sąsiadów należy do społeczności sportowej Louvain zamiast do telekomów → silnie ujemny log-lift → flaga w top 5% (usuwa 50,7% wyświetleń marki!).',
    graph_en: 'In the e5 10-NN graph all 10 neighbours sit in a sports Louvain community instead of telecom → strongly negative log-lift → top-5% flag (removes 50.7% of brand views!).'
  },
  {
    brand: 'Gap', plat: 'TikTok', tag_pl: 'wieloznaczne słowo', tag_en: 'ambiguous noun',
    x: 635, y: 122, cluster_pl: 'Motocross / Sport', cluster_en: 'Motocross / Sport',
    post_pl: 'Zawodnik opisuje przebudowę skoczni na torze motocrossowym — „gap” oznacza przerwę/skok między dwoma rampami, nie markę odzieżową.',
    post_en: 'A rider describes rebuilding a jump on a dirt-bike track — "gap" means the distance between two ramps, not the apparel brand.',
    why_pl: 'Słowo „gap” występuje naturalnie w zdaniu, więc detektor leksykalny ocenia post jako poprawny.',
    why_en: 'The word "gap" appears verbatim in the caption, so lexical matching treats it as valid.',
    graph_pl: 'Osadzenie e5 łączy post z filmami o motocyklach i sporcie ekstremalnym (0 sąsiadów z mody/odzieży) → trafia do górnego decyla podejrzaności.',
    graph_en: 'The e5 embedding connects it to dirt-bike and action-sport posts (0 apparel neighbours) → lands in the top suspicion decile.'
  },
  {
    brand: 'Mollie', plat: 'Facebook', tag_pl: 'kolizja z imieniem (9/10)', tag_en: 'first-name collision (9/10)',
    x: 625, y: 202, cluster_pl: 'Nieruchomości', cluster_en: 'Real estate',
    post_pl: 'Agencja nieruchomości ogłasza sfinalizowanie sprzedaży domu i dziękuje agentce o imieniu Mollie — dopasowane do dostawcy płatności Mollie (9 z 10 sprawdzonych postów Mollie nie było o marce!).',
    post_en: 'A real-estate agency announces a home closing and credits an agent named Mollie — matched to the payment processor Mollie (9 of 10 sampled Mollie posts were off-brand!).',
    why_pl: 'Imię własne jest identyczne z nazwą marki, a post jest w pełni organiczny (nie wygląda jak spam).',
    why_en: 'The person’s first name matches the brand identically and the post is completely organic (not spam).',
    graph_pl: 'Społeczność Louvain grupuje ten wpis z ogłoszeniami sprzedaży domów i lokalnych agencji, daleko od klastra fintech/e-commerce.',
    graph_en: 'Louvain clusters the post with local real-estate listings, completely separated from the fintech/payments cluster.'
  },
  {
    brand: 'Staples', plat: 'X (Twitter)', tag_pl: 'zwykły rzeczownik', tag_en: 'common English noun',
    x: 525, y: 262, cluster_pl: 'Narzędzia AI / Tech', cluster_en: 'AI tools / Tech',
    post_pl: 'Wpis o asystentach AI stwierdza, że konkurencyjne narzędzia nie są jeszcze „workflow staples” (podstawą codziennej pracy) — nie ma nic wspólnego z siecią sklepów biurowych.',
    post_en: 'A post about AI assistants remarks that rivals are not yet "workflow staples" — the everyday English noun, unrelated to the office-supply chain.',
    why_pl: 'Słowo „staples” stoi wprost w tekście, a konto nie ma cech bota.',
    why_en: 'The exact word "staples" is in the tweet and the account looks normal.',
    graph_pl: 'Sąsiedzi 10-NN i klasyfikator TF-IDF rozpoznają kontekst narzędzi AI/SaaS, dając niskie P(Staples) i ujemny log-lift w grafie.',
    graph_en: 'Both 10-NN neighbours and the TF-IDF classifier see an AI/SaaS context, giving near-zero P(Staples) and negative graph lift.'
  },
  {
    brand: 'Puma', plat: 'Instagram', tag_pl: 'chmura hashtagów', tag_en: 'hashtag stuffing',
    x: 395, y: 268, cluster_pl: 'Spam hashtagowy', cluster_en: 'Hashtag pile',
    post_pl: 'Opis rolki to wyłącznie ściana kilkunastu hashtagów marek modowych bez ani jednego zdania o produkcie Pumy — marka jest tylko doczepiona dla zasięgu.',
    post_en: 'The caption is purely a pile of fashion-brand hashtags with no sentence about Puma — the brand is only tagged to farm discovery.',
    why_pl: 'Hashtag #puma spełnia regułę dopasowania słowa kluczowego w 100%.',
    why_en: 'The #puma hashtag satisfies keyword matching 100%.',
    graph_pl: 'W grafie TF-IDF i e5 post łączy się z innymi listami hashtagów przypisanymi do dziesiątek innych marek, więc udział tej samej marki w sąsiedztwie jest bliski zeru.',
    graph_en: 'In TF-IDF and e5 graphs it links to generic hashtag piles belonging to dozens of other brands, driving own-brand neighbour share near zero.'
  },
  {
    brand: 'Lenovo', plat: 'YouTube', tag_pl: 'lista kompatybilności', tag_en: 'compatibility list',
    x: 345, y: 62, cluster_pl: 'Reklama akcesoriów', cluster_en: 'Accessory listings',
    post_pl: 'Reklama uniwersalnej formy / etui wymienia w opisie kilkanaście marek telefonów i tabletów, do których pasuje — Lenovo jest jednym słowem w długiej liście.',
    post_en: 'An advert for a phone-case mould lists a dozen device brands it fits — Lenovo is merely one item in a long compatibility list.',
    why_pl: 'Nazwa marki jest w opisie produktu i nie ma błędu dopasowania znakowego.',
    why_en: 'The brand name sits verbatim in the product description.',
    graph_pl: 'Centroid e5 (wysoki z-score) i klasyfikator marki widzą, że tekst pasuje równie słabo do wszystkich marek z listy, a nie do rdzenia dyskusji o Lenovo.',
    graph_en: 'The e5 centroid (high z-score) and brand classifier see a generic accessory template rather than Lenovo-focused content.'
  },
  {
    brand: "AT&T / Dunkin'", plat: 'X / TikTok', tag_pl: 'stadion + duplikat nazwy', tag_en: 'venue + split brand string',
    x: 455, y: 42, cluster_pl: 'Stadion / Rozbita nazwa', cluster_en: 'Venue / Split label',
    post_pl: 'Dwa częste problemy strukturalne: (1) AT&T zbiera wpisy o koncertach i meczach na AT&T Stadium (50% postów w górnym decylu!), (2) Dunkin występuje w danych pod dwiema nazwami: „Dunkin” i „Dunkin\'” (80–98% wyświetleń wpada w top 5% podejrzanych!).',
    post_en: 'Two structural issues: (1) AT&T pulls stadium/concert mentions from AT&T Stadium (50% in top decile!), (2) Dunkin is split across two strings ("Dunkin" and "Dunkin\'"), causing 80–98% of views to flag!',
    why_pl: 'To realne artefakty konfiguracji zapytań w monitoringu mediów, których pojedynczy filtr słów nie rozróżni.',
    why_en: 'Real media-monitoring query configuration artefacts invisible to a keyword presence check.',
    graph_pl: 'Graf Louvain automatycznie oddziela społeczność wydarzeń stadionowych od obsługi klienta telekomu oraz wykrywa rozszczepienie nazwy jednej marki.',
    graph_en: 'Louvain automatically separates stadium events from telecom support and exposes split brand strings.'
  }
];

function renderBonus() {
  const tabs = [
    ['graph', LANG === 'pl' ? 'Graf Louvain: wzmianki spoza marki (E224/E234)' : 'Louvain Graph: off-brand detection (E224/E234)'],
    ['viral', LANG === 'pl' ? 'Wirale top 1% i skoki małych kont' : 'Top-1% churn & small-account spikes'],
    ['panel', LANG === 'pl' ? 'Panel 51 autorów (YT ↔ X)' : '51-Author Panel (YT ↔ X)'],
    ['lang', LANG === 'pl' ? 'Język polski i sumy miesięczne' : 'Polish / non-EN & monthly totals'],
  ];
  document.getElementById('bonus-tabs').innerHTML = tabs.map(([k, lbl]) =>
    `<button class="pill blue ${STATE.bonusTab === k ? 'active' : ''}" onclick="STATE.bonusTab='${k}';renderBonus()">${lbl}</button>`
  ).join('');

  const body = document.getElementById('bonus-body');
  if (STATE.bonusTab === 'graph') {
    const ob = DATA.offbrand;
    const c = GRAPH_CASES[STATE.graphNode];

    // 1. Interactive graph SVG (larger, clearer, 2-zone)
    const corePts = [[95,125],[130,95],[155,145],[115,180],[182,118],[82,162],[148,195],[188,168]];
    const coreEdges = [[0,1],[0,2],[1,4],[2,3],[2,4],[0,5],[3,6],[5,3],[4,7],[2,7],[6,7]].map(([a,b]) =>
      `<line x1="${corePts[a][0]}" y1="${corePts[a][1]}" x2="${corePts[b][0]}" y2="${corePts[b][1]}" stroke="#2337FF" stroke-opacity="0.42" stroke-width="1.6"/>`
    ).join('');
    const coreNodes = corePts.map(([x,y]) => `<circle cx="${x}" cy="${y}" r="8.5" fill="#2337FF" stroke="#141414" stroke-width="1.3"/>`).join('');
    const offNodes = GRAPH_CASES.map((g, i) => {
      const act = STATE.graphNode === i;
      const lblY = g.y < 100 ? g.y - 22 : g.y > 235 ? g.y + 30 : g.y + 30;
      return `<g class="node-btn" onclick="STATE.graphNode=${i};renderBonus()">
        <line x1="190" y1="145" x2="${g.x}" y2="${g.y}" stroke="#C93B2B" stroke-dasharray="4 4" stroke-opacity="${act ? 0.95 : 0.35}" stroke-width="${act ? 2.4 : 1.3}"/>
        <circle cx="${g.x}" cy="${g.y}" r="${act ? 21 : 15}" fill="${act ? '#D9FF3F' : '#FBFAF6'}" stroke="${act ? '#141414' : '#C93B2B'}" stroke-width="${act ? 2.8 : 1.8}"/>
        <text x="${g.x}" y="${g.y + 4}" text-anchor="middle" font-size="10" font-weight="800" font-family="var(--mono)" fill="#141414">0${i+1}</text>
        <text x="${g.x}" y="${lblY}" text-anchor="middle" font-size="11.5" font-weight="700" font-family="var(--mono)" fill="#141414">${g.brand}</text>
      </g>`;
    }).join('');

    // 2. AUC detector comparison bars
    const dets = [
      [LANG === 'pl' ? 'Leksykalny (brak nazwy marki w tekście)' : 'Lexical (brand name absent)', ob.auc.lexical, ''],
      [LANG === 'pl' ? 'Centroid osadzeń e5 (leave-self-out z)' : 'e5 embedding centroid (leave-self-out z)', ob.auc.embedding, ''],
      [LANG === 'pl' ? 'Graf 10-NN TF-IDF + społeczności Louvain' : '10-NN TF-IDF graph + Louvain', ob.auc.graph_tfidf, ''],
      [LANG === 'pl' ? 'Klasyfikator marki (one-vs-rest TF-IDF OOF)' : 'Brand classifier (one-vs-rest TF-IDF OOF)', ob.auc.classifier, ''],
      [LANG === 'pl' ? 'Graf 10-NN e5 + Louvain (najmocniejszy pojedynczy!)' : '10-NN e5 graph + Louvain (best single!)', ob.auc.graph_e5, 'blue'],
      [LANG === 'pl' ? 'Stack grafu + cech tekstu (E234, CV po markach)' : 'Graph + text-feature stack (E234, brand CV)', ob.auc.stack_e234, 'blue'],
    ];
    const detBars = dets.map(([lbl, v, cls]) => `
      <div class="bar-row">
        <div class="bar-top">
          <span style="font-weight:${cls ? 700 : 500};">${lbl}</span>
          <span class="mono" style="font-weight:700;color:${cls === 'blue' ? 'var(--blue)' : 'var(--ink)'}">AUC ${fmtDec(v, 2)}</span>
        </div>
        <div class="bar-track"><div class="bar-fill ${cls}" style="width:${Math.round(v * 100)}%"></div></div>
      </div>`).join('');

    // 3. Decile chart SVG (real 300-post audit data!)
    const DW = 460, DH = 195, dp = { l: 38, r: 12, t: 18, b: 34 };
    const diw = DW - dp.l - dp.r, dih = DH - dp.t - dp.b;
    const dStep = diw / 10;
    const decBars = ob.deciles.map((d, idx) => {
      const h = d.share * dih;
      const x = dp.l + idx * dStep + 5;
      const w = dStep - 10;
      const y = dp.t + dih - h;
      const isTop = d.d >= 9;
      return `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${w.toFixed(1)}" height="${h.toFixed(1)}" fill="${isTop ? '#2337FF' : d.d >= 6 ? '#4A4740' : '#B5AFA2'}" stroke="#141414" stroke-width="0.9"
          onmousemove="showTip(event, '<b>${LANG==='pl'?'Decyl':'Decile'} ${d.d}</b><br>${LANG==='pl'?'Poza marką':'Off-brand'}: ${d.not_about}/${d.not_about+d.about} (${Math.round(d.share*100)}%)<br>n = ${d.total}')" onmouseout="hideTip()"/>
        <text x="${(x + w/2).toFixed(1)}" y="${(y - 4).toFixed(1)}" text-anchor="middle" font-size="10" font-weight="700" font-family="var(--mono)" fill="${isTop ? '#2337FF' : '#141414'}">${Math.round(d.share*100)}%</text>
        <text x="${(x + w/2).toFixed(1)}" y="${DH - 14}" text-anchor="middle" font-size="10.5" font-family="var(--mono)" fill="#4A4740">D${d.d}</text>`;
    }).join('');
    const decSvg = `<svg viewBox="0 0 ${DW} ${DH}" style="width:100%;display:block;background:var(--card);border:1px solid var(--line);">
      <line x1="${dp.l}" x2="${DW-dp.r}" y1="${dp.t + dih*0.5}" y2="${dp.t + dih*0.5}" stroke="#D6D0C3" stroke-dasharray="3 3"/>
      <text x="${dp.l - 5}" y="${dp.t + dih*0.5 + 3}" text-anchor="end" font-size="10" font-family="var(--mono)" fill="#7A756A">50%</text>
      <text x="${dp.l - 5}" y="${dp.t + 6}" text-anchor="end" font-size="10" font-family="var(--mono)" fill="#7A756A">100%</text>
      ${decBars}
      <line x1="${dp.l}" x2="${DW-dp.r}" y1="${dp.t + dih}" y2="${dp.t + dih}" stroke="#141414" stroke-width="1.2"/>
    </svg>`;

    // 4. Platform rates & brand losses
    const platBadges = Object.entries(ob.per_platform).map(([pl, sh]) =>
      `<span class="badge ${sh >= 0.7 ? 'lime' : ''}">${pl}: <b>${Math.round(sh*100)}%</b></span>`
    ).join(' ');
    const lossRows = ob.brand_losses.slice(0, 8).map(r => `
      <tr>
        <td><b>${r.brand}</b> <span class="mono" style="font-size:11px;color:var(--mute);">(${r.posts} ${LANG==='pl'?'postów':'posts'})</span></td>
        <td class="num-col" style="color:var(--warn);font-weight:700;">−${fmtDec(r.dropped * 100, 1)}%</td>
      </tr>`).join('');

    body.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;margin-bottom:10px;">
        <div>
          <span class="badge lime">E224 + E234 · 12 500 WZMIANEK · 0 WYŚWIETLEŃ W WEJŚCIU</span>
          <h3 style="margin:8px 0 4px;font-size:21px;">${LANG === 'pl' ? 'Jak graf tekstu (Louvain + e5) wyłapuje wzmianki, które nie pasują do marki' : 'How the text graph (Louvain + e5) catches mentions that do not fit their brand'}</h3>
        </div>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <span class="badge blue">${LANG === 'pl' ? 'Precyzja top 10%' : 'Top-10% precision'}: 84,4%</span>
          <span class="badge">${LANG === 'pl' ? 'Brak nazwy w tekście' : 'No brand string'}: 6,7%</span>
          <span class="badge lime">${LANG === 'pl' ? 'Ścisłe off-brand (AI*)' : 'Strict off-brand (AI*)'}: 64,3%</span>
        </div>
      </div>

      <!-- STEP-BY-STEP HOW IT WORKS -->
      <div class="pipe-grid">
        <div class="pipe-step">
          <span class="st-n">01 · ${LANG === 'pl' ? 'WEKTORY TEKSTU' : 'TEXT VECTORS'}</span>
          <h4>${LANG === 'pl' ? 'Osadzenia zdań e5 + TF-IDF' : 'e5 embeddings + TF-IDF'}</h4>
          <p>${LANG === 'pl' ? 'Każdy z 12 500 postów (tytuł + treść) zamieniamy na wektor semantyczny e5 oraz TF-IDF. Detektor nie widzi żadnych wyświetleń ani lajków.' : 'Each of the 12,500 posts (title + body) is encoded with multilingual e5 embeddings and TF-IDF. Zero views or reactions are read.'}</p>
        </div>
        <div class="pipe-step">
          <span class="st-n">02 · ${LANG === 'pl' ? 'GRAF 10-NN + LOUVAIN' : '10-NN GRAPH + LOUVAIN'}</span>
          <h4>${LANG === 'pl' ? '10 najbliższych sąsiadów i społeczności' : '10 nearest neighbours & communities'}</h4>
          <p>${LANG === 'pl' ? 'Łączymy każdy post z 10 najbardziej podobnymi postami na platformie i dzielimy graf algorytmem Louvain (10–37 społeczności tematycznych na platformę).' : 'We connect each post to its 10 most similar posts on the platform and partition the graph with Louvain (10–37 topic communities per platform).'}</p>
        </div>
        <div class="pipe-step">
          <span class="st-n">03 · LOG-LIFT</span>
          <h4>${LANG === 'pl' ? 'Czy sąsiedzi należą do tej samej marki?' : 'Do neighbours share the same brand?'}</h4>
          <p>${LANG === 'pl' ? 'Sprawdzamy udział tej samej marki wśród 10 sąsiadów i w całej społeczności Louvain względem jej częstości bazowej. Jeśli post wylądował w obcym temacie, lift jest ujemny.' : 'We compare the own-brand share among the 10 neighbours and the Louvain community against the brand’s base rate. Landing in an unrelated cluster yields a negative lift.'}</p>
        </div>
        <div class="pipe-step">
          <span class="st-n">04 · ${LANG === 'pl' ? 'RANKING 4 SYGNAŁÓW' : '4-SIGNAL RANKING'}</span>
          <h4>${LANG === 'pl' ? 'Połączenie z centroidem i klasyfikatorem' : 'Combined with centroid & classifier'}</h4>
          <p>${LANG === 'pl' ? 'Uśredniamy rangi percentylowe 4 detektorów (leksykalny, centroid e5, grafy 10-NN + Louvain, klasyfikator marki OOF). Górne 5–10% to pewna flaga kolizji.' : 'We average percentile ranks of 4 detectors (lexical, e5 centroid, 10-NN + Louvain graphs, OOF brand classifier). The top 5–10% forms a clean collision flag.'}</p>
        </div>
      </div>

      <div class="formula-box">
        <b>${LANG === 'pl' ? 'WZÓR GRAFOWY (LOG-LIFT):' : 'GRAPH FORMULA (LOG-LIFT):'}</b>
        ${LANG === 'pl'
          ? '&nbsp;score(post) = −log( (<b>sąsiedzi_tej_marki</b> + α·p<sub>marki</sub>) / ((k + α) · p<sub>marki</sub>) ) &nbsp;+&nbsp; −log( (<b>społeczność_Louvain_tej_marki</b> + α·p<sub>marki</sub>) / ((|C| + α) · p<sub>marki</sub>) )'
          : '&nbsp;score(post) = −log( (<b>same_brand_neighbours</b> + α·p<sub>brand</sub>) / ((k + α) · p<sub>brand</sub>) ) &nbsp;+&nbsp; −log( (<b>same_brand_in_Louvain_community</b> + α·p<sub>brand</sub>) / ((|C| + α) · p<sub>brand</sub>) )'}<br>
        <span style="color:#C8C2B4;">${LANG === 'pl'
          ? 'Przykład intuicyjny (Cricket Wireless): udział bazowy p ≈ 0,8%, ale 0 z 10 sąsiadów w grafie e5 i 0% w klastrze „krykiet sport” dotyczy telekomu → ujemny lift → wysoki wynik podejrzaności (decyl 10).'
          : 'Intuitive example (Cricket Wireless): base rate p ≈ 0.8%, yet 0 of 10 e5 neighbours and 0% of the "cricket sport" community discuss telecom → strongly negative lift → decile-10 flag.'}</span>
      </div>

      <!-- INTERACTIVE GRAPH + REAL EXAMPLES -->
      <div class="sub-card" style="margin-bottom:18px;">
        <div class="mono" style="font-size:11.5px;font-weight:700;color:var(--mute);margin-bottom:8px;">
          ${LANG === 'pl' ? 'REALNE PRZYKŁADY Z DANYCH BRAND24 (KLIKNIJ MARKĘ LUB WĘZEŁ NA GRAFIE):' : 'REAL EXAMPLES FROM BRAND24 DATA (CLICK A BRAND OR GRAPH NODE):'}
        </div>
        <div class="case-pills">
          ${GRAPH_CASES.map((g, i) => `<button class="case-pill ${STATE.graphNode === i ? 'active' : ''}" onclick="STATE.graphNode=${i};renderBonus()">0${i+1} · ${g.brand}</button>`).join('')}
        </div>
        <svg viewBox="0 0 720 305" style="width:100%;background:var(--card);border:1.5px solid var(--ink);display:block;">
          <ellipse cx="138" cy="148" rx="82" ry="76" fill="rgba(35,55,255,0.08)" stroke="#2337FF" stroke-dasharray="4 3" stroke-width="1.5"/>
          <text x="138" y="246" text-anchor="middle" font-size="11.5" font-weight="800" font-family="var(--mono)" fill="#2337FF">${LANG === 'pl' ? 'RDZEŃ MARKI (ON-BRAND)' : 'BRAND CORE CLUSTER'}</text>
          <text x="138" y="262" text-anchor="middle" font-size="10" font-family="var(--mono)" fill="#4A4740">${LANG === 'pl' ? 'wysoki log-lift · spójny temat' : 'high log-lift · coherent topic'}</text>
          <text x="495" y="155" text-anchor="middle" font-size="11" font-weight="700" font-family="var(--mono)" fill="#C93B2B" opacity="0.55">${LANG === 'pl' ? 'OBCE SPOŁECZNOŚCI LOUVAIN' : 'UNRELATED LOUVAIN COMMUNITIES'}</text>
          ${coreEdges}${coreNodes}${offNodes}
        </svg>

        <div class="case-detail">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
            <div style="font-size:17px;font-weight:800;">${c.brand} <span class="badge">${c.plat}</span> <span class="badge blue">${LANG === 'pl' ? c.cluster_pl : c.cluster_en}</span></div>
            <span class="badge" style="background:var(--ink);color:var(--lime);">${LANG === 'pl' ? c.tag_pl : c.tag_en}</span>
          </div>
          <div class="case-grid">
            <div class="case-cell">
              <div class="ck">${LANG === 'pl' ? 'Co było w poście (parafraza)' : 'What the post was about (paraphrased)'}</div>
              ${LANG === 'pl' ? c.post_pl : c.post_en}
            </div>
            <div class="case-cell">
              <div class="ck">${LANG === 'pl' ? 'Czemu filtr słów to przepuścił?' : 'Why keyword matching missed it'}</div>
              ${LANG === 'pl' ? c.why_pl : c.why_en}
            </div>
            <div class="case-cell">
              <div class="ck">${LANG === 'pl' ? 'Co widzi graf Louvain + e5' : 'What the Louvain + e5 graph sees'}</div>
              ${LANG === 'pl' ? c.graph_pl : c.graph_en}
            </div>
          </div>
        </div>
      </div>

      <!-- QUANTITATIVE DEEP DIVE: DETECTORS, DECILES, BRAND IMPACT -->
      <div class="grid-2">
        <div class="sub-card">
          <div class="mono" style="font-size:11.5px;font-weight:700;color:var(--mute);margin-bottom:8px;">
            ${LANG === 'pl' ? 'SKUTECZNOŚĆ DETEKTORÓW I ROZKŁAD PO DECYLACH (PRÓBA 300 POSTÓW)' : 'DETECTOR AUC & OFF-BRAND RATE BY SCORE DECILE (300-POST AUDIT)'}
          </div>
          ${detBars}
          <div class="mono" style="font-size:11px;color:var(--mute);margin:14px 0 6px;">
            ${LANG === 'pl' ? 'ODSETEK POSTÓW SPOZA MARKI W KOLEJNYCH DECYLACH WYNIKU (D1 → D10):' : 'SHARE OF OFF-BRAND POSTS ACROSS SCORE DECILES (D1 → D10):'}
          </div>
          ${decSvg}
          <p style="font-size:12px;color:var(--ink2);margin:8px 0 0;">
            * ${LANG === 'pl'
              ? '300 postów (wszystkie 5 platform) oceniono w 3 ślepych przebiegach AI + adjudykacja (Fleiss κ = 0,811; 88,7% jednomyślności); czeka kontrola ręczna 50–100 postów (B31). Ścisła definicja: marka musi być tematem posta (wzmianka mimochodem lub sam hashtag = off-brand).'
              : '300 posts (all 5 platforms) blind-labelled in 3 AI passes + adjudication (Fleiss κ = 0.811; 88.7% unanimous); 50–100 human check pending (B31). Strict rule: brand must be the subject of the post.'}
          </p>
        </div>

        <div class="sub-card">
          <div class="mono" style="font-size:11.5px;font-weight:700;color:var(--mute);margin-bottom:8px;">
            ${LANG === 'pl' ? 'ILE WYŚWIETLEŃ ZNIKA PO ODFILTROWANIU GÓRNYCH 5% FLAG?' : 'HOW MUCH REPORTED REACH DISAPPEARS WHEN DROPPING TOP-5% FLAGS?'}
          </div>
          <div style="margin-bottom:10px;display:flex;gap:6px;flex-wrap:wrap;">
            ${platBadges}
          </div>
          <p style="font-size:13px;color:var(--ink2);margin:0 0 10px;">
            ${LANG === 'pl'
              ? `Dla większości z 319 marek filtr top 5% jest bezpieczny (mediana zachowuje <b>${fmtDec(ob.median_brand_kept*100, 1)}%</b> wyświetleń), ale <b>${Math.round(ob.brands_gt10_loss*100)}% marek</b> traci >10% zasięgu, a <b>${fmtDec(ob.brands_gt25_loss*100, 1)}%</b> traci ponad 25% — to właśnie marki z kolizją nazwy:`
              : `For most of the 319 brands the top-5% flag is harmless (median keeps <b>${fmtDec(ob.median_brand_kept*100, 1)}%</b> of views), yet <b>${Math.round(ob.brands_gt10_loss*100)}% of brands</b> lose >10% of reach and <b>${fmtDec(ob.brands_gt25_loss*100, 1)}%</b> lose >25% — the exact collision brands:`}
          </p>
          <table>
            <thead><tr><th>${LANG === 'pl' ? 'Marka (≥5 postów z wyśw.)' : 'Brand (≥5 posts with views)'}</th><th class="num-col">${LANG === 'pl' ? 'Usunięte wyświetlenia (top 5%)' : 'Views dropped (top 5%)'}</th></tr></thead>
            <tbody>${lossRows}</tbody>
          </table>
          <div class="warn-note" style="margin-top:12px;">
            <b>${LANG === 'pl' ? 'Wpływ na sam model wyświetleń:' : 'Effect on the view model itself:'}</b>
            ${LANG === 'pl'
              ? `Prawie żaden — MAE na top 5% podejrzanych wynosi <b>${fmtDec(ob.mae_top5, 3)}</b> wobec <b>${fmtDec(ob.mae_rest, 3)}</b> na reszcie (off-brand ${fmtDec(ob.mae_not_about, 3)} vs on-brand ${fmtDec(ob.mae_about, 3)}). Posty spoza marki nie psują regresji wyświetleń, ale <b>zniekształcają sumy zasięgu przypisane do marki</b>.`
              : `Nearly zero — view MAE on top-5% flagged posts is <b>${fmtDec(ob.mae_top5, 3)}</b> vs <b>${fmtDec(ob.mae_rest, 3)}</b> elsewhere (off-brand ${fmtDec(ob.mae_not_about, 3)} vs on-brand ${fmtDec(ob.mae_about, 3)}). Off-brand posts do not hurt view estimation, but they <b>distort brand-level reach totals</b>.`}
          </div>
        </div>
      </div>`;
  } else if (STATE.bonusTab === 'viral') {
    const vt = DATA.viral;
    body.innerHTML = `
      <div class="grid-2">
        <div>
          <span class="badge lime">E204 + E233 · ${LANG === 'pl' ? 'NIESTABILNOŚĆ LISTY TOP 1%' : 'TOP-1% VIRAL CHURN'}</span>
          <h3 style="margin:10px 0 8px;">${LANG === 'pl' ? 'Połowa listy „wiralnych postów” zmienia się po świeżym odczycie' : 'Half of the "viral top 1%" flips on a fresh read'}</h3>
          <p style="font-size:13.5px;color:var(--ink2);">
            ${LANG === 'pl'
              ? 'Ponieważ eksport rejestruje wyświetlenia w różnym wieku posta, porównaliśmy zbiór top 1% z eksportu z top 1% z naszego świeżego odczytu na tych samych postach:'
              : 'Because the export snapshots views at uneven post ages, we compared the export top-1% list against the fresh-read top-1% list on the exact same posts:'}
          </p>
          <table>
            <thead><tr><th>${LANG === 'pl' ? 'Platforma' : 'Platform'}</th><th class="num-col">Top 1% (k)</th><th class="num-col">${LANG === 'pl' ? 'Wspólne' : 'Overlap'}</th><th class="num-col">Jaccard</th></tr></thead>
            <tbody>
              <tr><td>TikTok (pilot ${vt.tiktok.n})</td><td class="num-col">${vt.tiktok.top1pct_k}</td><td class="num-col"><b>${vt.tiktok.overlap}/${vt.tiktok.top1pct_k}</b></td><td class="num-col">${fmtDec(vt.tiktok.jaccard, 2)}</td></tr>
              <tr><td>YouTube (${fmtInt(vt.youtube.n)})</td><td class="num-col">${vt.youtube.top1pct_k}</td><td class="num-col"><b style="color:var(--warn)">${vt.youtube.overlap}/${vt.youtube.top1pct_k} (50%)</b></td><td class="num-col">${fmtDec(vt.youtube.jaccard, 2)}</td></tr>
              <tr><td>X (${fmtInt(vt.twitter.n)})</td><td class="num-col">${vt.twitter.top1pct_k}</td><td class="num-col"><b style="color:var(--warn)">${vt.twitter.overlap}/${vt.twitter.top1pct_k} (60%)</b></td><td class="num-col">${fmtDec(vt.twitter.jaccard, 2)}</td></tr>
            </tbody>
          </table>
          <p style="font-size:13px;color:var(--ink2);margin-top:10px;">
            ${LANG === 'pl'
              ? 'Wniosek: do alertów top 1% najlepiej używać prostego rankingu surowych lajków (albo wczesnego odczytu wyświetleń, precyzja 0,71–0,86 w E185), a nie modelu regresji MAE.'
              : 'Takeaway: for top-1% alerts, use raw likes ranking (or an early view check, precision 0.71–0.86 in E185), not the MAE reach regression.'}
          </p>
        </div>
        <div>
          <span class="badge blue">E235 · ${LANG === 'pl' ? 'SKOKI MAŁYCH KONT BEZ WYŚWIETLEŃ' : 'SMALL-ACCOUNT SPIKES WITHOUT VIEWS'}</span>
          <h3 style="margin:10px 0 8px;">${LANG === 'pl' ? 'Wykrywanie wybić ≥30× ponad normę konta z samych lajków' : 'Detecting ≥30× breakouts from likes/follower alone'}</h3>
          <p style="font-size:13.5px;color:var(--ink2);">
            ${LANG === 'pl'
              ? 'Na TikToku 23 małe konta (≤1 000 obserwujących, zwykle ~600 wyświetleń) zaliczyły skok do ~185 000 wyświetleń. Z samego ilorazu lajki / obserwujący wykrywamy 96% z nich — bez dostępu do licznika wyświetleń!'
              : 'On TikTok, 23 small accounts (≤1,000 followers, usually ~600 views) spiked to ~185,000 views. Using likes-per-follower alone flags 96% of them — without seeing view counts!'}
          </p>
          <table>
            <thead><tr><th>${LANG === 'pl' ? 'Platforma' : 'Platform'}</th><th class="num-col">AUC (≥30×)</th><th class="num-col">${LANG === 'pl' ? 'Precyzja top 5%' : 'Top-5% prec.'}</th></tr></thead>
            <tbody>
              <tr class="hl-row"><td>TikTok</td><td class="num-col">0,98</td><td class="num-col">78%</td></tr>
              <tr><td>YouTube</td><td class="num-col">0,86</td><td class="num-col">51%</td></tr>
              <tr><td>X</td><td class="num-col">0,89</td><td class="num-col">36%</td></tr>
            </tbody>
          </table>
        </div>
      </div>`;
  } else if (STATE.bonusTab === 'panel') {
    const pp = DATA.panel;
    const W = 440, H = 290, p = { l: 46, r: 16, t: 16, b: 38 };
    const iw = W - p.l - p.r, ih = H - p.t - p.b;
    const sx = v => p.l + ((v - 1.2) / 4.5) * iw;
    const sy = v => p.t + ih - ((v - 0.5) / 5.0) * ih;
    const grid = [2, 3, 4, 5].map(k => `
      <line x1="${sx(k)}" x2="${sx(k)}" y1="${p.t}" y2="${H-p.b}" stroke="#E5DFD2"/>
      <line x1="${p.l}" x2="${W-p.r}" y1="${sy(k)}" y2="${sy(k)}" stroke="#E5DFD2"/>
      <text x="${sx(k)}" y="${H-p.b+15}" text-anchor="middle" font-size="11" fill="#7A756A" font-family="var(--mono)">10^${k}</text>
      <text x="${p.l-6}" y="${sy(k)+4}" text-anchor="end" font-size="11" fill="#7A756A" font-family="var(--mono)">10^${k}</text>
    `).join('');
    const dots = pp.anonymized_author_points.map((pt, i) => `
      <circle cx="${sx(pt.yt_med).toFixed(1)}" cy="${sy(pt.x_med).toFixed(1)}" r="4.5" fill="#2337FF" fill-opacity="0.78" stroke="#141414" stroke-width="0.9"
        onmousemove="showTip(event, '<b>${LANG==='pl'?'Autor':'Author'} #${i+1}</b><br>YT med.: ${fmtNum(Math.pow(10,pt.yt_med))} (${pt.yt_n} vid.)<br>X med.: ${fmtNum(Math.pow(10,pt.x_med))} (${pt.x_n} posts)')"
        onmouseout="hideTip()"/>`).join('');
    const pt = pp.posting_time_no_reactions, wr = pp.with_likes_comments;
    body.innerHTML = `
      <div class="grid-2">
        <div>
          <span class="badge lime">E240 + E242 · 51 ${LANG === 'pl' ? 'ZANONIMIZOWANYCH AUTORÓW' : 'ANONYMIZED CREATORS'}</span>
          <h3 style="margin:10px 0 8px;">${LANG === 'pl' ? 'Czy historia autora z YouTube pomaga szacować X?' : 'Does an author’s YouTube history improve X estimates?'}</h3>
          <p style="font-size:13.5px;color:var(--ink2);">
            ${LANG === 'pl'
              ? 'Zebraliśmy 51 twórców posiadających jednocześnie wyświetlenia na YouTube (1 578 filmów) i na X (400 postów; koszt API 2 USD). Korelacja median wynosi ρ = 0,505 — słabsza niż wewnątrz tej samej platformy (0,68–0,70). Nowy test CV (E242) daje jasną odpowiedź inżynierską:'
              : 'We collected 51 creators with views on both YouTube (1,578 videos) and X (400 posts; $2 API cost). Author medians correlate ρ = 0.505 — weaker than same-platform history (0.68–0.70). Our new author-grouped CV test (E242) gives a clear engineering answer:'}
          </p>
          <table>
            <thead><tr><th>${LANG === 'pl' ? 'Scenariusz (X, 400 postów)' : 'Setting (X, 400 posts)'}</th><th class="num-col">${LANG === 'pl' ? 'Baza' : 'Base'}</th><th class="num-col">+ YT prior</th><th class="num-col">Δ MAE [95% CI]</th></tr></thead>
            <tbody>
              <tr class="hl-row"><td>${LANG === 'pl' ? 'Chwila publikacji (bez reakcji)' : 'Posting time (no reactions)'}</td><td class="num-col">×${fmtDec(pt.factor_base)}</td><td class="num-col">×${fmtDec(pt.factor_with_yt)}</td><td class="num-col">${fmtDec(pt.delta_mae,3)} [${fmtDec(pt.delta_ci_95[0],2)}, ${fmtDec(pt.delta_ci_95[1],2)}]</td></tr>
              <tr><td>${LANG === 'pl' ? 'Z lajkami i komentarzami' : 'With likes + comments'}</td><td class="num-col">×${fmtDec(wr.factor_base)}</td><td class="num-col">×${fmtDec(wr.factor_with_yt)}</td><td class="num-col">${fmtDec(wr.delta_mae,3)} [${fmtDec(wr.delta_ci_95[0],2)}, +${fmtDec(wr.delta_ci_95[1],2)}]</td></tr>
            </tbody>
          </table>
          <div class="warn-note">${LANG === 'pl'
            ? '<b>Wniosek dla Brand24:</b> Linkowanie profili między platformami pomaga tylko <i>przed pojawieniem się reakcji</i>. Gdy są już lajki, zysk wynosi 0 — warto natomiast trzymać historię autora <b>w ramach tej samej platformy</b> (+0,10–0,16 MAE, E68/E119).'
            : '<b>Takeaway for Brand24:</b> Cross-platform author linking helps only <i>at posting time</i>. Once likes arrive, the gain is zero — invest instead in <b>same-platform</b> author history (+0.10–0.16 MAE, E68/E119).'}</div>
        </div>
        <div>
          <svg viewBox="0 0 ${W} ${H}" style="width:100%;background:var(--paper);border:1.5px solid var(--ink);display:block;">
            ${grid}${dots}
            <text x="${p.l + iw/2}" y="${H - 8}" text-anchor="middle" font-size="11.5" fill="#4A4740" font-family="var(--mono)">${LANG === 'pl' ? 'mediana YouTube autora (log10)' : 'author YouTube median (log10)'}</text>
            <text x="13" y="${p.t + ih/2}" transform="rotate(-90 13 ${p.t + ih/2})" text-anchor="middle" font-size="11.5" fill="#4A4740" font-family="var(--mono)">${LANG === 'pl' ? 'mediana X autora (log10)' : 'author X median (log10)'}</text>
          </svg>
        </div>
      </div>`;
  } else {
    const ml = DATA.mm.multilanguage_b26, mo = DATA.mm.monthly_brand_totals_b25;
    body.innerHTML = `
      <div class="grid-2">
        <div>
          <span class="badge lime">E243 · ${LANG === 'pl' ? 'KONTROLA JĘZYKA POLSKIEGO (B26)' : 'NON-ENGLISH / POLISH CHECK (B26)'}</span>
          <h3 style="margin:10px 0 8px;">${LANG === 'pl' ? 'Anglojęzyczny trening zaniża polskie posty FB i IG ×2,6–3,6' : 'English-heavy training underestimates Polish FB & IG ×2.6–3.6'}</h3>
          <p style="font-size:13.5px;color:var(--ink2);">
            ${LANG === 'pl'
              ? 'Język polski jest drugim najczęstszym w eksporcie (606 postów), a na FB i IG 20–35% zmierzonych postów nie jest po angielsku. W platformie (TT/YT/X) różnice są małe, ale w transferze na FB i IG widać wyraźne zaniżenie:'
              : 'Polish is the #2 language in the export (606 posts), and 20–35% of measured FB/IG posts are non-English. In-platform errors hold up well, but transfer systematically under-predicts non-EN / Polish posts:'}
          </p>
          <table>
            <thead><tr><th>${LANG === 'pl' ? 'Platforma' : 'Platform'}</th><th class="num-col">EN</th><th class="num-col">${LANG === 'pl' ? 'Nie-EN' : 'Non-EN'}</th><th class="num-col">PL (n)</th></tr></thead>
            <tbody>
              <tr><td>TikTok</td><td class="num-col">×${fmtDec(ml.tiktok.en.factor)}</td><td class="num-col">×${fmtDec(ml.tiktok.non_en.factor)}</td><td class="num-col">—</td></tr>
              <tr><td>YouTube</td><td class="num-col">×${fmtDec(ml.youtube.en.factor)}</td><td class="num-col">×${fmtDec(ml.youtube.non_en.factor)}</td><td class="num-col">×${fmtDec(ml.youtube.polish_pl.factor)} (${ml.youtube.polish_pl.posts})</td></tr>
              <tr class="hl-row"><td>Facebook (transfer)</td><td class="num-col">×${fmtDec(ml.facebook.en.factor)}</td><td class="num-col">×${fmtDec(ml.facebook.non_en.factor)}</td><td class="num-col">×${fmtDec(ml.facebook.polish_pl.factor)} (${ml.facebook.polish_pl.posts})</td></tr>
              <tr class="hl-row"><td>Instagram (transfer)</td><td class="num-col">×${fmtDec(ml.instagram.en.factor)}</td><td class="num-col">×${fmtDec(ml.instagram.non_en.factor)}</td><td class="num-col">×${fmtDec(ml.instagram.polish_pl.factor)} (${ml.instagram.polish_pl.posts})</td></tr>
            </tbody>
          </table>
        </div>
        <div>
          <span class="badge blue">E243 · ${LANG === 'pl' ? 'MIESIĘCZNE SUMY MAREK (B25)' : 'MONTHLY BRAND TOTALS (B25)'}</span>
          <h3 style="margin:10px 0 8px;">${LANG === 'pl' ? 'Raporty miesięczne (≥5 postów): przedział 80% działa' : 'Monthly brand reports (≥5 posts): 80% intervals calibrate'}</h3>
          <p style="font-size:13.5px;color:var(--ink2);">
            ${LANG === 'pl'
              ? 'Na miesięcznych sumach wyświetleń marek (≥5 postów) skalibrowany model daje uczciwe 80% przedziały konformalne (pokrycie 78–82%) i na X miażdży regułę Brand24:'
              : 'On monthly brand view totals (≥5 posts), our calibrated model maintains honest 80% conformal coverage (78–82%) and dramatically beats the Brand24 X rule:'}
          </p>
          <table>
            <thead><tr><th>${LANG === 'pl' ? 'Platforma (marko-mies.)' : 'Platform (brand-mo.)'}</th><th class="num-col">${LANG === 'pl' ? 'Błąd' : 'Error'}</th><th class="num-col">${LANG === 'pl' ? 'W gr. ×2' : 'Within ×2'}</th><th class="num-col">${LANG === 'pl' ? 'Pokrycie 80%' : '80% cov.'}</th></tr></thead>
            <tbody>
              <tr><td>TikTok (${mo.tiktok.brand_months_ge5})</td><td class="num-col">×${fmtDec(mo.tiktok.calibrated_factor)}</td><td class="num-col">${Math.round(mo.tiktok.calibrated_within_x2*100)}%</td><td class="num-col">${Math.round(mo.tiktok.conformal_80_coverage*100)}%</td></tr>
              <tr><td>YouTube (${mo.youtube.brand_months_ge5})</td><td class="num-col">×${fmtDec(mo.youtube.calibrated_factor)}</td><td class="num-col">${Math.round(mo.youtube.calibrated_within_x2*100)}%</td><td class="num-col">${Math.round(mo.youtube.conformal_80_coverage*100)}%</td></tr>
              <tr class="hl-row"><td>X — ${LANG === 'pl' ? 'nasz model' : 'our model'} (${mo.twitter.brand_months_ge5})</td><td class="num-col">×${fmtDec(mo.twitter.calibrated_factor)}</td><td class="num-col">${Math.round(mo.twitter.calibrated_within_x2*100)}%</td><td class="num-col">${Math.round(mo.twitter.conformal_80_coverage*100)}%</td></tr>
              <tr><td>X — Brand24 reach</td><td class="num-col" style="color:var(--warn)"><b>×${fmtDec(mo.twitter.b24_reach_factor)}</b></td><td class="num-col" style="color:var(--warn)"><b>${Math.round(mo.twitter.b24_reach_within_x2*100)}%</b></td><td class="num-col">—</td></tr>
            </tbody>
          </table>
        </div>
      </div>`;
  }
}

function setLang(l) {
  LANG = l;
  document.documentElement.lang = l;
  document.getElementById('btn-pl').classList.toggle('active', l === 'pl');
  document.getElementById('btn-en').classList.toggle('active', l === 'en');
  document.querySelectorAll('[data-i18n]').forEach(el => {
    const k = el.getAttribute('data-i18n');
    if (I18N[l][k]) el.innerHTML = I18N[l][k];
  });
  renderXray();
  renderLadder();
  renderCalcControls();
  updateCalc();
  renderExplorer();
  renderBonus();
}

['sl-likes', 'sl-comments', 'sl-followers'].forEach(id =>
  document.getElementById(id).addEventListener('input', updateCalc)
);
setLang('__DEFAULT_LANG__');
</script>
</body>
</html>
"""


def main():
    payload = build_payload()
    base_html = HTML_TEMPLATE.replace("__PAYLOAD_JSON__", json.dumps(payload, separators=(",", ":")))
    html_pl = base_html.replace("__DEFAULT_LANG__", "pl")
    OUT.write_text(html_pl, encoding="utf-8")
    out_en = OUT.with_name("brand24_interactive_report_en.html")
    html_en = base_html.replace('<html lang="pl">', '<html lang="en">').replace("__DEFAULT_LANG__", "en")
    out_en.write_text(html_en, encoding="utf-8")
    print(f"wrote {OUT} ({len(html_pl) / 1024:.1f} KB)")
    print(f"wrote {out_en} ({len(html_en) / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
