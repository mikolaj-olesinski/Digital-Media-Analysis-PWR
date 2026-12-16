"""Final A0 poster "Cut & Paste" (v10), in English and Polish. Style notes: design_notes.md.

Every number is read from data/processed (no hand-typed results). Text is a DRAFT.
Older poster versions are kept as PDFs only, in poster/archive/.

    python3 poster/build_poster.py            # writes poster/poster_{en,pl}.html, .pdf, .png
"""
import base64
import csv
import json
import math
import random
import shutil
import struct
import subprocess
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
P = HERE.parent / "data/processed"


def find_chrome():
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        shutil.which("chromium-browser"),
        str(HERE.parent / ".tools/pw-browsers/chromium-1254/chrome-linux64/chrome"),
    ]
    for p in sorted(Path.home().glob(".cache/ms-playwright/chromium-*/chrome-linux64/chrome"), reverse=True):
        candidates.append(str(p))
    for c in candidates:
        if c and Path(c).exists():
            return c
    raise FileNotFoundError("Chrome/Chromium binary not found")


CHROME = find_chrome()

# ---------------------------------------------------------------- numbers (all from data/processed)
J = lambda f: json.loads((P / f).read_text())
RB = J("results_b_numbers.json")["results B"]
FC = J("final_compare_numbers.json")["final compare"]
BF = J("b24_fair_compare_numbers.json")["platforms"]
OV = J("data_overview_numbers.json")["data overview"]
fb, ig = RB["facebook"], RB["instagram"]
B24_NZ = {p: BF[p]["b24_nonzero_only"]["factor"] for p in ("facebook", "instagram")}
B24_ALL = {p: FC[p]["Brand24 reach"]["factor"] for p in ("facebook", "instagram")}
B24_ZERO = {p: BF[p]["reach_zero_share"] for p in ("facebook", "instagram")}
TRAIN_N = OV["twitter"]["posts with views (used)"] + OV["youtube"]["posts with views (used)"]
VPL_X = OV["twitter"]["median views per like"]
RULE_K_X = 700          # Brand24 reach rule on X, reconstructed by us (E99, E111); not a model result

W, H, M = 841, 1189, 40
FW = W - 2 * M
pct = lambda v: int(v * 100 + 0.5)


def preds(platform):
    """(log10 true views, log10 estimate) for each test post, sorted by true views."""
    r = [(float(d["y"]), float(d["pred"])) for d in csv.DictReader(open(P / "results_b_preds.csv"))
         if d["platform"] == platform]
    return sorted(r, key=lambda t: (t[0], t[1]))


def examples():
    """Three real Facebook test videos: one hit, one about x3 too high, one about x3 too low (deterministic)."""
    raw = [d for d in csv.DictReader(open(P / "all_views_dataset.csv")) if d["platform"] == "facebook"]
    pr = [d for d in csv.DictReader(open(P / "results_b_preds.csv")) if d["platform"] == "facebook"]
    assert len(raw) == len(pr) and all(abs(math.log10(float(a["views"])) - float(b["y"])) < 1e-6 for a, b in zip(raw, pr))
    out = []
    for target in (0.0, 0.48, -0.48):
        i = min(range(len(pr)), key=lambda j: abs(float(pr[j]["pred"]) - float(pr[j]["y"]) - target)
                + 0.2 * abs(float(pr[j]["y"]) - 3.9))
        d, p = raw[i], pr[i]
        out.append(dict(likes=int(float(d["likes"])), comments=int(float(d["comments"])), views=float(d["views"]),
                        est=10 ** float(p["pred"]), ratio=10 ** (float(p["pred"]) - float(p["y"]))))
    return out


# ---------------------------------------------------------------- language
class Lang:
    def __init__(self, code):
        self.code = code
        self.pl = code == "pl"

    def n(self, v):                       # 4,244 / 4 244
        s = f"{v:,}"
        return s.replace(",", " ") if self.pl else s

    def d(self, v, k=2):                  # 2.43 / 2,43
        s = f"{v:.{k}f}"
        return s.replace(".", ",") if self.pl else s

    def k(self, v):                       # 6.3k / 6,3k
        return self.d(v / 1000, 1) + "k" if v >= 1000 else f"{v:.0f}"

    def t(self, en, pl):
        return pl if self.pl else en


def plural_pl(n, one, few, many):
    if n == 1:
        return one
    return few if n % 10 in (2, 3, 4) and n % 100 not in (12, 13, 14) else many


# ---------------------------------------------------------------- drawing helpers
def fo(x, y, w, h, html, cls=""):
    return (f'<foreignObject x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}">'
            f'<div xmlns="http://www.w3.org/1999/xhtml" class="fo {cls}">{html}</div></foreignObject>')


def jag(x0, x1, y, amp, seed, step=3.2):
    """Torn paper edge from x0 to x1 around height y (deterministic)."""
    r = random.Random(seed)
    pts, x = [], x0
    while x < x1:
        pts.append((x, y + r.uniform(-amp, amp)))
        x += r.uniform(step * 0.5, step * 1.5)
    pts.append((x1, y + r.uniform(-amp, amp)))
    return pts


def strip(x0, x1, y0, y1, seed, amp=1.6):
    top = jag(x0, x1, y0, amp, seed)
    bot = jag(x0, x1, y1, amp, seed + 1)[::-1]
    return "M" + " L".join(f"{a:.2f} {b:.2f}" for a, b in top + bot) + " Z"


def tape(cx, cy, w, rot):
    return (f'<g transform="translate({cx} {cy}) rotate({rot})"><path d="{strip(-w / 2, w / 2, -4.5, 4.5, int(cx * 7 + cy), 0.5)}" '
            f'class="tape"/></g>')


def grain_uri():
    """A seamless paper-grain tile (PNG, generated once with a fixed seed)."""
    g = HERE / "grain.png"
    if not g.exists():
        n, rnd = 384, random.Random(24)
        raw = bytearray()
        for _ in range(n):
            raw.append(0)
            for _ in range(n):
                a = int(max(0.0, rnd.random() - 0.55) / 0.45 * 46)
                raw += bytes((92, 78, 64, a))
        chunk = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d) & 0xFFFFFFFF)
        g.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", n, n, 8, 6, 0, 0, 0))
                      + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))
    return "data:image/png;base64," + base64.b64encode(g.read_bytes()).decode()


def comb(data, x0, width, base, scale, up):
    """One grey column per post (true views) and one blue tick (our estimate), log scale."""
    step = width / len(data)
    bw = step * 0.62
    bars, ticks = [], []
    for i, (y, p) in enumerate(data):
        x = x0 + i * step + (step - bw) / 2
        h = max(y, 0.02) * scale
        bars.append(f'<rect x="{x:.3f}" y="{(base - h) if up else base:.3f}" width="{bw:.3f}" height="{h:.3f}"/>')
        py = base - p * scale if up else base + p * scale
        ticks.append(f'<rect x="{x - 0.25:.3f}" y="{py - 0.7:.3f}" width="{bw + 0.5:.3f}" height="1.4"/>')
    return "".join(bars), "".join(ticks)


HEART = ('<svg viewBox="0 0 24 24" class="ic"><path d="M12 21s-7.5-4.6-9.6-9.2C.9 8.4 3 4.5 6.8 4.5c2.1 0 3.6 1.1 '
         '5.2 3 1.6-1.9 3.1-3 5.2-3 3.8 0 5.9 3.9 4.4 7.3C19.5 16.4 12 21 12 21z"/></svg>')
BUBBLE = ('<svg viewBox="0 0 24 24" class="ic"><path d="M4 5h16a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H9l-5 4v-4H4a1 1 0 0 '
          '1-1-1V6a1 1 0 0 1 1-1z"/></svg>')
EYE = ('<svg viewBox="0 0 24 24" class="ic eye"><path d="M1.5 12S5.5 5 12 5s10.5 7 10.5 7-4 7-10.5 7S1.5 12 1.5 '
       '12z"/><circle cx="12" cy="12" r="3.2" class="pupil"/></svg>')


# ---------------------------------------------------------------- sections
def head(L):
    s = [f'<text x="{M - 3}" y="190" class="disp">{L.t("HIDDEN", "UKRYTE")}</text>',
         f'<text x="{M - 3}" y="338" class="disp blue">VIEWS</text>',
         f'<g transform="rotate(-2.2 230 315)"><path d="{strip(M - 12, 430, 292, 340, 11, 2.2)}" class="redact"/>'
         f'<text x="{M + 4}" y="322" class="mono redtxt">{L.t("VIEW COUNT HIDDEN BY THE PLATFORM", "LICZBA WYŚWIETLEŃ UKRYTA PRZEZ PLATFORMĘ")}</text></g>']
    s.append(fo(492, 74, W - M - 492, 200,
                f"<p class='q'>{L.t('How many people watched a post that won’t tell you?', 'Ile osób obejrzało post, który tego nie mówi?')}</p>"
                f"<p class='lead'>{L.t('Facebook and Instagram show likes and comments but hide the views. We estimate them from those two numbers.', 'Facebook i Instagram pokazują polubienia i komentarze, ale ukrywają wyświetlenia. Szacujemy je z tych dwóch liczb.')}</p>"))
    s.append(receipt(L, 516, 184))
    s.append(fo(W - M - 300, 334, 300, 30,
                f"<p class='hand nw right'>{L.t('so we cut them out and guessed', 'więc je wycięliśmy i oszacowaliśmy')} ↓</p>"))
    return "".join(s)


def receipt(L, x, y, w=262, h=118):
    """What the study stands on, as a taped till receipt."""
    lines = [(L.t("training posts (X + YouTube)", "posty treningowe (X + YouTube)"), L.n(TRAIN_N)),
             (L.t("FB videos, our same-moment read", "filmy FB, nasz odczyt ze stron"), L.n(fb["posts"])),
             (L.t("IG reels, our same-moment read", "rolki IG, nasz odczyt ze stron"), L.n(ig["posts"])),
             (L.t("brands, FB + IG", "marki, FB + IG"), f"{fb['brands']} + {ig['brands']}"),
             (L.t("FB / IG views used in training", "wyświetlenia FB / IG w treningu"), "0")]
    rows = "".join(f"<p class='rl'><span>{a}</span><b>{b}</b></p>" for a, b in lines)
    html = (f"<div class='rc'><p class='rt'>{L.t('DATA RECEIPT', 'PARAGON DANYCH')}</p>"
            f"<p class='rd'>AMC · {L.t('HIDDEN VIEWS', 'UKRYTE VIEWS')} · 2026</p>"
            f"<p class='rule'></p>{rows}<p class='rule'></p>"
            f"<p class='rl tot'><span>{L.t('TOTAL CHECKED', 'RAZEM SPRAWDZONYCH')}</span><b>{L.n(fb['posts'] + ig['posts'])}</b></p></div>")
    top = jag(x, x + w, y, 0.4, 71)
    bot = jag(x, x + w, y + h, 1.8, 72, 2.4)[::-1]
    d = "M" + " L".join(f"{a:.2f} {b:.2f}" for a, b in top + bot) + " Z"
    return (f'<g transform="rotate(1.6 {x + w / 2} {y + h / 2})">'
            f'<path d="{d}" class="shadow" transform="translate(2 2.5)"/><path d="{d}" class="rpaper"/>'
            f'{fo(x, y, w, h, html)}</g>' + tape(x + w / 2 + 6, y - 1, 40, 4))


def post(L, e, i, x, y, rot):
    r = e["ratio"]
    ok = max(r, 1 / r) <= 2
    verdict = (L.t("within ×2 ✓", "w granicach ×2 ✓") if ok else
               f"×{L.d(r, 1)} {L.t('too high', 'za wysoko')}" if r > 1 else f"×{L.d(1 / r, 1)} {L.t('too low', 'za nisko')}")
    w, h = 232, 168
    card = f"""
<div class="pc">
  <div class="ph"><span class="av"></span><b>{L.t("Brand page", "Strona marki")}</b><span class="mu">· {L.t("video", "wideo")}</span><span class="mu r">•••</span></div>
  <div class="th t{i}"><span class="play"></span></div>
  <div class="mt"><span>{HEART}<b>{L.n(e['likes'])}</b></span><span>{BUBBLE}<b>{L.n(e['comments'])}</b></span>
    <span class="cut">{EYE}<b>&nbsp;</b></span></div>
</div>"""
    sticker = f"""
<div class="stk">
  <div><p class="mono kk">MODEL</p><p class="sv">{L.k(e['est'])}</p></div>
  <div><p class="mono kk">{L.t("TRUE", "PRAWDA")}</p><p class="sv dim">{L.k(e['views'])}</p></div>
  <p class="hand vd">{verdict}</p>
</div>"""
    return (f'<g transform="rotate({rot} {x + w / 2} {y + h / 2})">'
            f'<rect x="{x + 2.5}" y="{y + 3}" width="{w}" height="{h}" class="shadow"/>'
            f'{fo(x, y, w, h, card)}'
            f'<path d="{strip(x + w - 114, x + w - 8, y + 131, y + 156, i * 9 + 3, 1.4)}" class="hole"/>'
            f'<g transform="rotate({3 - 2 * i} {x + w - 56} {y + 150})">{fo(x + w - 118, y + 124, 130, 52, sticker)}</g>'
            f'</g>'
            + tape(x + w / 2, y - 1, 46, rot * 2 - 3))


def collage(L, y, ex):
    rots, xs = (-2.6, 1.4, -1.2), (M + 4, M + 268, M + 532)
    lab = L.t("3 REAL FACEBOOK VIDEOS FROM OUR TEST SET · THE MODEL SEES ONLY LIKES AND COMMENTS · "
              "PICKED TO SHOW A HIT, A MISS UP AND A MISS DOWN",
              "3 PRAWDZIWE FILMY Z FACEBOOKA Z NASZEGO ZBIORU TESTOWEGO · MODEL WIDZI TYLKO POLUBIENIA I KOMENTARZE · "
              "WYBRANE, BY POKAZAĆ TRAFIENIE, ZAWYŻENIE I ZANIŻENIE")
    return (f'<text x="{M}" y="{y - 22}" class="mono lab">{lab}</text>'
            + "".join(post(L, e, i, xs[i], y + (8 if i == 1 else 0), rots[i]) for i, e in enumerate(ex)))


def method(L, y):
    s = [f'<rect x="{M}" y="{y}" width="{FW}" height="2.2" class="ink"/>',
         f'<text x="{M}" y="{y + 12}" class="mono lab">{L.t("HOW IT WORKS", "JAK TO DZIAŁA")}</text>']
    cw = FW / 3
    posts_pl = plural_pl(TRAIN_N, "post", "posty", "postów")
    steps = [("01", L.t("Train", "Trening"), L.t("on X + YouTube", "na X + YouTube"),
              L.t(f"{L.n(TRAIN_N)} posts that show their views", f"{L.n(TRAIN_N)} {posts_pl} z widocznymi wyświetleniami")),
             ("02", L.t("Learn", "Nauka"), L.t("views from likes + comments", "wyświetleń z polubień + komentarzy"),
              L.t("ridge regression on log likes + log comments", "regresja grzbietowa na log polubień + log komentarzy")),
             ("03", L.t("Apply", "Użycie"), L.t("to Facebook + Instagram", "na Facebooku + Instagramie"),
              L.t("not one of their views used in training", "żadne ich wyświetlenie nie trafiło do treningu"))]
    for i, (n, t, t2, sub) in enumerate(steps):
        x = M + i * cw
        s.append(f'<text x="{x - 2}" y="{y + 64}" class="num {"blue" if i == 2 else ""}">{n}</text>')
        s.append(fo(x + 56, y + 22, cw - 70, 50, f"<p class='st'>{t} <span class='st2'>{t2}</span></p><p class='mono sub'>{sub}</p>"))
        if i:
            s.append(f'<line x1="{x - 8}" x2="{x - 8}" y1="{y + 22}" y2="{y + 68}" class="vr"/>')
    return "".join(s)


def result(L, y, h):
    s = [f'<rect x="{M}" y="{y}" width="{FW}" height="2.2" class="ink"/>',
         f'<text x="{M}" y="{y + 12}" class="mono lab">'
         f'{L.t("EVERY POST WE CHECKED · ONE COLUMN = ONE POST · LOG SCALE", "KAŻDY SPRAWDZONY POST · JEDNA KOLUMNA = JEDEN POST · SKALA LOGARYTMICZNA")}</text>',
         fo(W - M - 300, y + 7.4, 300, 8,
            f"<div class='legend mono'><span><i class='lt'></i>{L.t('TRUE VIEWS', 'PRAWDZIWE WYŚWIETLENIA')}</span>"
            f"<span><i class='le'></i>{L.t('OUR ESTIMATE', 'NASZE OSZACOWANIE')}</span></div>")]
    top = y + 30
    scale = (h - 30 - 8) / (7.4 + 6.5)
    base = top + 7.4 * scale
    comb_w = FW - 22
    fbB, fbT = comb(preds("facebook"), M, comb_w, base - 1, scale, True)
    igB, igT = comb(preds("instagram"), M, comb_w, base + 1, scale, False)
    labels = []
    for k, lab in [(2, "100"), (4, "10k"), (6, "1M")]:
        for yy in (base - 1 - k * scale, base + 1 + k * scale):
            s.append(f'<line x1="{M}" x2="{W - M}" y1="{yy:.2f}" y2="{yy:.2f}" class="grid"/>')
            labels.append(f'<text x="{W - M}" y="{yy + 1.4:.2f}" text-anchor="end" class="mono tick halo">{lab}</text>')
    s.append(f'<g class="truth">{fbB}{igB}</g><g class="est">{fbT}{igT}</g>{"".join(labels)}')
    s.append(f'<line x1="{M}" x2="{W - M}" y1="{base}" y2="{base}" class="horizon"/>')
    fy, iy = base - 44, base + 6.5 * scale - 6
    vids = L.t("videos", plural_pl(fb["posts"], "film", "filmy", "filmów"))
    reels = L.t("reels", plural_pl(ig["posts"], "rolka", "rolki", "rolek"))
    s.append(f'<path d="M{M - 4} {fy - 22} l150 -3 l2 20 l-151 4 z" class="hl"/>')
    s.append(f'<text x="{M - 3}" y="{fy}" class="big blue">×{L.d(fb["factor"])}</text>')
    s.append(fo(M, fy + 6, 380, 14, f"<p class='cap bg'><b>{L.t('typical miss, Facebook', 'typowa pomyłka, Facebook')}</b> · "
                f"{L.n(fb['posts'])} {vids} · <b>{pct(fb['within x2'])}%</b> {L.t('within ×2', 'w granicach ×2')} ↑</p>"))
    s.append(fo(M + 176, fy - 62, 260, 30, f"<p class='hand nw'>{L.t('zero Facebook views in training!', 'zero wyświetleń z Facebooka w treningu!')}</p>"))
    s.append(f'<path d="M{M + 180} {fy - 46} C {M + 172} {fy - 36}, {M + 166} {fy - 30}, {M + 154} {fy - 26} '
             f'm 4 -7 l -4 7 l 8 1" class="hand-line"/>')
    s.append(f'<text x="{M - 3}" y="{iy}" class="big blue">×{L.d(ig["factor"])}</text>')
    s.append(fo(M, iy + 4, 380, 14, f"<p class='cap bg'><b>{L.t('typical miss, Instagram', 'typowa pomyłka, Instagram')}</b> · "
                f"{L.n(ig['posts'])} {reels} · <b>{pct(ig['within x2'])}%</b> {L.t('within ×2', 'w granicach ×2')} ↓</p>"))
    return "".join(s)


def versus(L, y, h):
    s = [f'<rect x="{M}" y="{y}" width="{FW}" height="2.2" class="ink"/>',
         f'<text x="{M}" y="{y + 12}" class="mono lab">'
         f'{L.t("AGAINST THE INDUSTRY RULE (NON-ZERO REACH) · TYPICAL MISS, LOWER IS BETTER", "KONTRA REGUŁA BRANŻOWA (NIEZEROWY ZASIĘG) · TYPOWA POMYŁKA, MNIEJ = LEPIEJ")}</text>']
    lo, hi = M + 96, M + 420
    sx = lambda v: lo + math.log10(v) / math.log10(15) * (hi - lo)
    top, rh = y + 30, 50
    for v in (1, 2, 5, 10):
        s.append(f'<line x1="{sx(v):.2f}" x2="{sx(v):.2f}" y1="{top - 6}" y2="{top + 2 * rh - 8}" class="grid"/>'
                 f'<text x="{sx(v):.2f}" y="{top + 2 * rh}" text-anchor="middle" class="mono tick">×{v}</text>')
    for i, (p, name) in enumerate((("facebook", "Facebook"), ("instagram", "Instagram"))):
        yy, ours, b24v, zpct = top + i * rh, RB[p]["factor"], B24_NZ[p], pct(B24_ZERO[p])
        zlab = L.t(f"({zpct}% zeros)", f"({zpct}% zer)")
        s.append(f'<text x="{M}" y="{yy + 20}" class="row">{name}</text>')
        s.append(f'<path d="{strip(lo, sx(b24v), yy, yy + 15, 40 + i, 0.8)}" class="ink"/>'
                 f'<text x="{sx(b24v) + 4:.2f}" y="{yy + 11}" class="mono val">Brand24 ×{L.d(b24v, 1)} {zlab}</text>')
        s.append(f'<path d="{strip(lo, sx(ours), yy + 19, yy + 34, 50 + i, 0.8)}" class="bluef"/>'
                 f'<text x="{sx(ours) + 4:.2f}" y="{yy + 30}" class="mono val bl">{L.t("ours", "nasz")} ×{L.d(ours)}</text>')
    s.append(fo(M, top + 2 * rh + 6, 515, 22, "<p class='cap'>" + L.t(
        f"Brand24 scored on reach > 0 only (with zeros clipped to 1: ×{L.d(B24_ALL['facebook'], 1)} FB, ×{L.d(B24_ALL['instagram'], 1)} IG). Ours uses fresh likes + comments.",
        f"Brand24 liczony dla zasięgu > 0 (z zerami jako 1: ×{L.d(B24_ALL['facebook'], 1)} FB, ×{L.d(B24_ALL['instagram'], 1)} IG). Nasz model używa świeżych lajków i komentarzy.")
        + "</p>"))
    s.append(f'<line x1="{M + 530}" x2="{M + 530}" y1="{y + 22}" y2="{y + h - 6}" class="vr"/>')
    s.append(f'<text x="{M + 546}" y="{y + 12}" class="mono lab">{L.t("WHY THE RULE FAILS (X EXAMPLE)", "DLACZEGO REGUŁA ZAWODZI (PRZYKŁAD X)")}</text>')
    s.append(f'<text x="{M + 544}" y="{y + 98}" class="mid">{RULE_K_X}</text>'
             f'<text x="{M + 654}" y="{y + 86}" class="hand vs">vs</text>'
             f'<text x="{M + 684}" y="{y + 98}" class="mid blue">{round(VPL_X)}</text>')
    s.append(fo(M + 546, y + 106, W - M - 546 - M, 48, "<p class='cap'>" + L.t(
        "reach per reaction in Brand24’s X rule (our reconstruction) vs actual median views per like on X; on FB/IG stale or zero counters add further error",
        "zasięg na reakcję w regule Brand24 dla X (nasza rekonstrukcja) wobec mediany wyświetleń na lajk na X; na FB/IG dochodzą nieświeże lub puste liczniki")
        + "</p>"))
    return "".join(s)


def page(L):
    ex = examples()
    top_l = L.t("DIGITAL MEDIA ANALYSIS · WROCŁAW UNIVERSITY OF SCIENCE AND TECHNOLOGY · 2026",
                "ANALIZA MEDIÓW CYFROWYCH · POLITECHNIKA WROCŁAWSKA · 2026")
    top_r = L.t("12,500 BRAND24 MENTIONS · 348 BRANDS · 5 PLATFORMS", "12 500 WZMIANEK Z BRAND24 · 348 MAREK · 5 PLATFORM")
    foot_l = L.t(f"LIMITS: {fb['brands']} FACEBOOK AND {ig['brands']} INSTAGRAM BRANDS · POSTS STILL ONLINE · NEEDS LIKES READ WITH THE VIEWS",
                 f"OGRANICZENIA: {fb['brands']} MAREK Z FACEBOOKA I {ig['brands']} Z INSTAGRAMA · TYLKO POSTY WCIĄŻ DOSTĘPNE · "
                 "POLUBIENIA ODCZYTANE RAZEM Z WYŚWIETLENIAMI")
    team = "MALWINA JUCHIEWICZ · JĘDRZEJ KOCIĘCKI · MIKOŁAJ OLESIŃSKI"
    foot_r = L.t(f"TEAM: {team}", f"SKŁAD: {team}")
    svg = f"""
<svg class="sheet" viewBox="0 0 {W} {H}" width="{W}mm" height="{H}mm" xmlns="http://www.w3.org/2000/svg">
  <defs><pattern id="grain" width="40" height="40" patternUnits="userSpaceOnUse">
    <image href="{grain_uri()}" width="40" height="40"/></pattern></defs>
  <rect width="{W}" height="{H}" class="paper"/>
  <text x="{M}" y="{M + 2}" class="mono meta">{top_l}</text>
  <text x="{W - M}" y="{M + 2}" text-anchor="end" class="mono meta">{top_r}</text>
  <rect x="{M}" y="{M + 6}" width="{FW}" height="2.2" class="ink"/>
  {head(L)}
  {collage(L, 400, ex)}
  {method(L, 628)}
  {result(L, 712, 238)}
  {versus(L, 968, 160)}
  <rect x="{M}" y="{H - M - 14}" width="{FW}" height="0.6" class="ink"/>
  <text x="{M}" y="{H - M - 4}" class="mono meta">{foot_l}</text>
  <text x="{W - M}" y="{H - M - 4}" text-anchor="end" class="mono meta">{foot_r}</text>
  <rect width="{W}" height="{H}" fill="url(#grain)" class="grainl"/>
</svg>"""
    css = (HERE / "poster.css").read_text()
    return f"""<!doctype html><html lang="{L.code}"><head><meta charset="utf-8"><title>{L.t("Hidden Views", "Ukryte views")}</title>
<style>{css}</style></head><body>{svg}</body></html>"""


def render(html_path, wait_ms=4000):
    pdf, png = html_path.with_suffix(".pdf"), html_path.with_suffix(".png")
    extra = ["--no-sandbox", f"--virtual-time-budget={wait_ms}"]
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer", *extra,
                    f"--print-to-pdf={pdf}", html_path.as_uri()], check=True, capture_output=True)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--window-size=3179,4494", *extra,
                    f"--screenshot={png}", html_path.as_uri()], check=True, capture_output=True)


if __name__ == "__main__":
    for code in ("en", "pl"):
        out = HERE / f"poster_{code}.html"
        out.write_text(page(Lang(code)))
        render(out)
        print("wrote", out)
