"""Brand24 meeting deck (8 slides, PL/EN) in clean editorial styling matching the A0 poster.
Run: .venv/bin/python pitchdeck/brand24_build.py [pl|en]
"""
import sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN

HERE = Path(__file__).parent
FIG = HERE.parent / "figures"
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"

PAPER = RGBColor(0xEF, 0xEB, 0xE1)
CARD = RGBColor(0xFB, 0xFA, 0xF6)
INK = RGBColor(0x14, 0x14, 0x14)
INK2 = RGBColor(0x4A, 0x47, 0x40)
BLUE = RGBColor(0x23, 0x37, 0xFF)
LIME = RGBColor(0xD9, 0xFF, 0x3F)
LINE = RGBColor(0xD6, 0xD0, 0xC3)

S = {
 "en": {
  "kicker": "DIGITAL MEDIA ANALYSIS · WROCŁAW TECH · BRAND24 BRIEF",
  "title": "Estimating hidden post views & what we learned from the Brand24 export",
  "sub": "12,500 mentions · 348 brands · 1,044 measured FB/IG videos & reels · December 2026",
  "authors": "Malwina Juchiewicz · Jędrzej Kocięcki · Mikołaj Olesiński",
  "s2": "1. Coverage: what we actually measured",
  "s2b": [
      "Export: 2,500 mentions per platform (5 platforms, 348 brands)",
      "Same-moment re-reads: YouTube 2,297 · X 2,013 · TikTok 426 (500 pilot)",
      "Facebook: 402 videos (all remaining public video posts of 470)",
      "Instagram: 642 reels with visible likes (of 694 logged-in reads, 11 brands)",
      "Ordinary non-video FB/IG posts expose no public view count",
  ],
  "s3": "2. Export vs fresh reads: staleness & false zeros",
  "s3b": [
      "X: export is ×2.00 lower than FxTwitter (1,508 posts; ρ = 0.905) and ×1.79 lower than paid X API (50 posts; FxTwitter = paid API on 98%)",
      "YouTube: of 20 export likes = 0, 10 have positive likes on the page, 6 are true zeros, 4 unknown",
      "A silent 0 in the export is often missing data — not a true zero",
  ],
  "s4": "3. Fair comparison: fresh reactions drive most of the gain",
  "s4b": [
      "We score Brand24 on reach > 0 only (excluding 11% FB / 38% IG zero-reach rows)",
      "Facebook: Brand24 ×8.6 (MAE 0.93, median ×4.1 high) → our model on stale export reactions ×6.8 → on fresh reactions ×2.43 (53% within ×2)",
      "Instagram: Brand24 ×8.2 (MAE 0.91, median ×7.2 low) → our model ×2.72 (×2.41 with fresh X+YT source)",
      "Language caveat (E243): EN-heavy training underestimates Polish/non-EN FB & IG posts ×2.1–3.6",
  ],
  "s4_hdr": ["Stage (Facebook, n=402)", "MAE", "Typical err."],
  "s4_rows": [
      ("Brand24 all (11% zeros as 1)", "1.12", "×13.1"),
      ("Brand24 reach > 0 (n=359)", "0.93", "×8.6"),
      ("X+YT ridge on stale export", "0.83", "×6.8"),
      ("X+YT ridge on fresh reactions", "0.385", "×2.43"),
  ],
  "s5": "4. Author history: same-platform vs cross-platform",
  "s5b": [
      "Built a 51-author panel with views on both YouTube (1,578) and X (400); author medians correlate ρ = 0.505",
      "Posting time (no reactions): YouTube median cuts X error ×7.68 → ×5.75 (−0.125 MAE)",
      "Once likes + comments exist: YouTube prior adds 0 gain (−0.001 MAE, CI [−0.028, +0.027])",
      "Takeaway: invest in same-platform author history (+0.10–0.16 MAE, E68/E119)",
  ],
  "s6": "5. Off-brand mentions via text graph (Louvain + e5)",
  "s6b": [
      "6.7% of mentions do not contain the brand name at all; ~64% fail a strict 'brand is the subject' test (AI labels, human check pending)",
      "Graph + text detector flags extreme collisions with 84% precision in the top 10% (without using views)",
      "Dropping top-5% flags barely moves view MAE but cleans brand totals (e.g. Cricket Wireless −50.7% views)",
  ],
  "s6_hdr": ["Brand", "Collision mechanism (anonymized)"],
  "s6_rows": [
      ("Cricket Wireless", "Cricket sport posts (−50.7% brand views)"),
      ("Gap", "Dirt-bike track 'gap' jump"),
      ("Mollie", "Real-estate agent's first name"),
      ("Staples", "Common noun ('workflow staples')"),
      ("AT&T / AAA", "Stadium name / 'AAA' video game tier"),
      ("Dunkin / Dunkin'", "Split brand string across two labels"),
  ],
  "s7": "6. Viral churn, small-account spikes & monthly totals",
  "s7b": [
      "Stale counts reshuffle half of the top-1% viral list: only 11/22 (YouTube) and 9/15 (X) stay in top 1% on fresh reads",
      "Small-account spikes without views (E235): likes/follower catches ≥30× breakouts (AUC 0.98 on TikTok; ~600 usual → ~185k)",
      "Monthly brand totals (≥5 posts, E243): calibrated X totals reach ×2.35 (50% within ×2, 80% CI covers 78%) vs Brand24 ×10.4 (7% within ×2)",
  ],
  "s8": "7. Four concrete recommendations for Brand24",
  "s8b": [
      "1. Read views and reactions in the same request — biggest single accuracy lever on FB/IG and viral rankings",
      "2. Store missing reactions / reach as null, never silent 0 (10/20 YouTube zeros were positive likes; 38% IG reach = 0)",
      "3. Report calibrated uncertainty bands (50% & 90% CQR) and add language/regional calibration for non-EN (PL) markets",
      "4. Keep same-platform author history for reach estimation; use simple reaction ranking for top-1% alerts & graph flags for off-brand cleanup",
  ],
 },
 "pl": {
  "kicker": "ANALIZA MEDIÓW CYFROWYCH · POLITECHNIKA WROCŁAWSKA · BRIEF DLA BRAND24",
  "title": "Szacowanie ukrytych wyświetleń i wnioski z eksportu Brand24",
  "sub": "12 500 wzmianek · 348 marek · 1 044 zmierzone filmy/rolki FB i IG · grudzień 2026",
  "authors": "Malwina Juchiewicz · Jędrzej Kocięcki · Mikołaj Olesiński",
  "s2": "1. Pokrycie danych: co realnie zmierzyliśmy",
  "s2b": [
      "Eksport: po 2 500 wzmianek na platformę (5 platform, 348 marek)",
      "Ponowny odczyt z tej samej chwili: YouTube 2 297 · X 2 013 · TikTok 426 (pilot 500)",
      "Facebook: 402 filmy (wszystkie dostępne publiczne wideo z 470)",
      "Instagram: 642 rolki z widocznymi lajkami (z 694 odczytanych, 11 marek)",
      "Zwykłe posty (nie wideo/rolki) na FB i IG nie udostępniają licznika",
  ],
  "s3": "2. Eksport vs świeże odczyty: nieświeżość i fałszywe zera",
  "s3b": [
      "X: eksport jest ×2,00 niższy niż FxTwitter (1 508 postów; ρ = 0,905) i ×1,79 niższy niż płatne API X (50 postów; FxTwitter = płatne API w 98%)",
      "YouTube: z 20 postów z likes = 0 w eksporcie aż 10 ma dodatnie lajki na stronie, 6 to prawdziwe zera, 4 nieznane",
      "Ciche 0 w eksporcie to często brak danych, a nie prawdziwe zero",
  ],
  "s4": "3. Uczciwe porównanie: większość zysku dają świeże reakcje",
  "s4b": [
      "Brand24 oceniamy uczciwie dla reach > 0 (bez 11% FB i 38% IG z zerem)",
      "Facebook: Brand24 ×8,6 (MAE 0,93, mediana ×4,1 za wysoko) → nasz model na starym eksporcie ×6,8 → na świeżych reakcjach ×2,43 (53% w gr. ×2)",
      "Instagram: Brand24 ×8,2 (MAE 0,91, mediana ×7,2 za nisko) → nasz model ×2,72 (×2,41 przy świeżym źródle X+YT)",
      "Ważne dla PL (E243): anglojęzyczny trening zaniża polskie/nie-EN posty FB i IG ×2,1–3,6",
  ],
  "s4_hdr": ["Etap (Facebook, n=402)", "MAE", "Typowy błąd"],
  "s4_rows": [
      ("Brand24 wszystkie (11% zer jako 1)", "1,12", "×13,1"),
      ("Brand24 tylko reach > 0 (n=359)", "0,93", "×8,6"),
      ("Ridge X+YT na reakcjach z eksportu", "0,83", "×6,8"),
      ("Ridge X+YT na świeżych reakcjach", "0,385", "×2,43"),
  ],
  "s5": "4. Historia autora: ta sama platforma vs cross-platform",
  "s5b": [
      "Zbudowaliśmy panel 51 autorów z wyświetleniami na YT (1 578) i X (400); korelacja median ρ = 0,505",
      "Chwila publikacji (bez reakcji): mediana z YT obniża błąd X ×7,68 → ×5,75 (−0,125 MAE)",
      "Gdy pojawią się lajki i komentarze: prior z YT daje 0 zysku (−0,001 MAE, CI [−0,028, +0,027])",
      "Wniosek: warto trzymać historię autora wewnątrz tej samej platformy (+0,10–0,16 MAE, E68/E119)",
  ],
  "s6": "5. Wzmianki spoza marki wykrywane grafem (Louvain + e5)",
  "s6b": [
      "6,7% wzmianek nie zawiera nazwy marki w tekście; ok. 64% nie przechodzi ścisłej definicji „marka jako temat” (etykiety AI, czeka weryfikacja ręczna)",
      "Detektor grafowy + tekstowy daje 84% precyzji w top 10% najbardziej podejrzanych (bez wyświetleń)",
      "Odfiltrowanie top 5% oczyszcza sumy marek (np. Cricket Wireless traci 50,7% wyświetleń)",
  ],
  "s6_hdr": ["Marka", "Mechanizm kolizji (zanonimizowany)"],
  "s6_rows": [
      ("Cricket Wireless", "Posty o krykiecie (−50,7% wyświetleń marki)"),
      ("Gap", "Skok („gap”) na torze motocrossowym"),
      ("Mollie", "Imię agentki nieruchomości zamiast płatności"),
      ("Staples", "Zwykły rzeczownik („workflow staples”)"),
      ("AT&T / AAA", "Stadion zamiast operatora / klasa gier AAA"),
      ("Dunkin / Dunkin'", "Ta sama marka rozbita na dwie etykiety"),
  ],
  "s7": "6. Lista top 1% wirali, skoki małych kont i sumy miesięczne",
  "s7b": [
      "Nieświeże liczniki zmieniają połowę listy top 1% wirali: tylko 11/22 (YouTube) i 9/15 (X) zostaje w top 1% po świeżym odczycie",
      "Skoki małych kont bez wyświetleń (E235): lajki/obserwujący wykrywają wybicia ≥30× (AUC 0,98 TikTok; ~600 zwykle → ~185 tys.)",
      "Miesięczne sumy marek (≥5 postów, E243): skalibrowany X daje ×2,35 (50% w gr. ×2, pokrycie 80%: 78%) vs Brand24 ×10,4 (7% w gr. ×2)",
  ],
  "s8": "7. Cztery konkretne rekomendacje inżynierskie dla Brand24",
  "s8b": [
      "1. Czytać wyświetlenia i reakcje w jednym żądaniu — największy zysk dokładności na FB/IG i stabilne listy viral",
      "2. Zapisywać brak danych jako null, nigdy ciche 0 (10/20 zer YouTube to dodatnie lajki; 38% IG ma reach = 0)",
      "3. Raportować skalibrowane przedziały niepewności (50% i 90% CQR) + osobną kalibrację dla rynków nie-EN (w tym PL)",
      "4. Zbierać historię autora w obrębie jednej platformy; do alertów top 1% zostawić ranking reakcji, a grafem flagować kolizje off-brand",
  ],
 },
}[LANG]

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]


def set_bg(slide, color=PAPER):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title):
    set_bg(slide, PAPER)
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(0.32), Inches(12.13), Inches(0.04))
    bar.fill.solid(); bar.fill.fore_color.rgb = INK; bar.line.fill.background()
    k = slide.shapes.add_textbox(Inches(0.6), Inches(0.40), Inches(12.13), Inches(0.28))
    kp = k.text_frame.paragraphs[0]; kp.text = S["kicker"]; kp.font.size = Pt(9); kp.font.bold = True; kp.font.color.rgb = INK2
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.68), Inches(12.13), Inches(0.65))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = title; p.font.size = Pt(22.5); p.font.bold = True; p.font.color.rgb = INK
    bar2 = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.42), Inches(12.13), Inches(0.02))
    bar2.fill.solid(); bar2.fill.fore_color.rgb = LINE; bar2.line.fill.background()


def add_bullets(slide, items, top=1.65, left=0.65, width=5.4, size=15.5):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(5.3))
    tf = tb.text_frame; tf.word_wrap = True
    for i, t in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = "▪  " + t
        p.font.size = Pt(size)
        p.font.color.rgb = INK
        p.space_after = Pt(12)


def add_table(slide, headers, rows, left, top, width, height, col_widths):
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = tbl_shape.table
    for ci, w in enumerate(col_widths):
        tbl.columns[ci].width = Inches(w)
    for ci, h in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid(); cell.fill.fore_color.rgb = INK
        p = cell.text_frame.paragraphs[0]; p.text = h; p.font.size = Pt(12.5); p.font.bold = True; p.font.color.rgb = LIME
    for ri, row in enumerate(rows, 1):
        is_last = ri == len(rows)
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.fill.solid(); cell.fill.fore_color.rgb = LIME if (is_last and len(headers) == 3) else (CARD if ri % 2 else PAPER)
            p = cell.text_frame.paragraphs[0]; p.text = val; p.font.size = Pt(12.5)
            p.font.bold = is_last and len(headers) == 3
            p.font.color.rgb = BLUE if (is_last and ci == 2) else INK


def cover():
    s = prs.slides.add_slide(BLANK)
    set_bg(s, PAPER)
    band = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.28))
    band.fill.solid(); band.fill.fore_color.rgb = BLUE; band.line.fill.background()
    k = s.shapes.add_textbox(Inches(0.8), Inches(1.1), Inches(11.7), Inches(0.4))
    kp = k.text_frame.paragraphs[0]; kp.text = S["kicker"]; kp.font.size = Pt(12); kp.font.bold = True; kp.font.color.rgb = BLUE
    tb = s.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(2.4))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = S["title"]; p.font.size = Pt(38); p.font.bold = True; p.font.color.rgb = INK
    p2 = tf.add_paragraph(); p2.text = S["sub"]; p2.font.size = Pt(17); p2.font.color.rgb = INK2; p2.space_before = Pt(16)
    hl = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(5.35), Inches(7.4), Inches(0.55))
    hl.fill.solid(); hl.fill.fore_color.rgb = LIME; hl.line.fill.background()
    hp = hl.text_frame.paragraphs[0]; hp.text = "  " + S["authors"]; hp.font.size = Pt(14); hp.font.bold = True; hp.font.color.rgb = INK


def pic(slide, name, left, top, width):
    slide.shapes.add_picture(str(FIG / name), Inches(left), Inches(top), width=Inches(width))


cover()
s = prs.slides.add_slide(BLANK); add_header(s, S["s2"]); add_bullets(s, S["s2b"], width=5.4, size=15); pic(s, f"brand24_coverage_{LANG}.png", 6.3, 1.85, 6.4)
s = prs.slides.add_slide(BLANK); add_header(s, S["s3"]); add_bullets(s, S["s3b"], width=4.8, size=14.5)
pic(s, f"brand24_x_export_vs_read_{LANG}.png", 5.6, 1.75, 3.65); pic(s, f"brand24_yt_zero_likes_{LANG}.png", 9.35, 2.05, 3.55)
s = prs.slides.add_slide(BLANK); add_header(s, S["s4"]); add_bullets(s, S["s4b"], width=5.7, size=14.5)
add_table(s, S["s4_hdr"], S["s4_rows"], 6.65, 1.85, 6.05, 2.9, [3.65, 1.1, 1.3])
box = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.65), Inches(5.05), Inches(6.05), Inches(1.45))
box.fill.solid(); box.fill.fore_color.rgb = CARD; box.line.color.rgb = BLUE
bp = box.text_frame.paragraphs[0]; bp.alignment = PP_ALIGN.CENTER
bp.text = "×8,6  →  ×6,8  →  ×2,43" if LANG == "pl" else "×8.6  →  ×6.8  →  ×2.43"
bp.font.size = Pt(28); bp.font.bold = True; bp.font.color.rgb = BLUE
bp2 = box.text_frame.add_paragraph(); bp2.alignment = PP_ALIGN.CENTER
bp2.text = "Facebook: Brand24 (reach>0) → stary eksport → świeże reakcje" if LANG == "pl" else "Facebook: Brand24 (reach>0) → stale export → fresh reactions"
bp2.font.size = Pt(12); bp2.font.color.rgb = INK2

s = prs.slides.add_slide(BLANK); add_header(s, S["s5"]); add_bullets(s, S["s5b"], width=5.7, size=14.8); pic(s, f"brand24_author_panel_{LANG}.png", 6.75, 1.65, 5.45)
s = prs.slides.add_slide(BLANK); add_header(s, S["s6"]); add_bullets(s, S["s6b"], width=5.4, size=14.8)
add_table(s, S["s6_hdr"], S["s6_rows"], 6.3, 1.75, 6.4, 4.4, [2.1, 4.3])
s = prs.slides.add_slide(BLANK); add_header(s, S["s7"]); add_bullets(s, S["s7b"], width=11.8, size=15.5, top=1.7)
kpis = [
    ("11/22 · 9/15", "YT & X top 1% overlap after fresh read" if LANG == "en" else "zgodność top 1% YT i X po świeżym odczycie"),
    ("AUC 0.98" if LANG == "en" else "AUC 0,98", "TikTok ≥30× small-account spikes (no views)" if LANG == "en" else "skoki ≥30× małych kont TikTok (bez wyśw.)"),
    ("×2.35 vs ×10.4" if LANG == "en" else "×2,35 vs ×10,4", "Monthly X brand totals vs Brand24 reach" if LANG == "en" else "miesięczne sumy X vs zasięg Brand24"),
]
for idx, (val, cap) in enumerate(kpis):
    bx = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65 + idx * 4.1), Inches(4.85), Inches(3.85), Inches(1.75))
    bx.fill.solid(); bx.fill.fore_color.rgb = LIME if idx == 2 else CARD; bx.line.color.rgb = INK
    p1 = bx.text_frame.paragraphs[0]; p1.alignment = PP_ALIGN.CENTER; p1.text = val
    p1.font.size = Pt(26); p1.font.bold = True; p1.font.color.rgb = BLUE if idx < 2 else INK
    p2 = bx.text_frame.add_paragraph(); p2.alignment = PP_ALIGN.CENTER; p2.text = cap
    p2.font.size = Pt(12); p2.font.color.rgb = INK2; p2.space_before = Pt(6)

s = prs.slides.add_slide(BLANK); add_header(s, S["s8"])
for idx, txt in enumerate(S["s8b"]):
    num, body = txt.split(". ", 1)
    y0 = 1.7 + idx * 1.28
    badge = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(y0), Inches(0.68), Inches(0.95))
    badge.fill.solid(); badge.fill.fore_color.rgb = BLUE if idx == 0 else INK; badge.line.fill.background()
    bp = badge.text_frame.paragraphs[0]; bp.alignment = PP_ALIGN.CENTER; bp.text = f"0{num}"
    bp.font.size = Pt(20); bp.font.bold = True; bp.font.color.rgb = LIME
    card = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.42), Inches(y0), Inches(11.28), Inches(0.95))
    card.fill.solid(); card.fill.fore_color.rgb = CARD; card.line.color.rgb = LINE
    cp = card.text_frame.paragraphs[0]; cp.text = "  " + body; cp.font.size = Pt(15); cp.font.color.rgb = INK; card.text_frame.word_wrap = True

out = HERE / f"brand24_meeting_{LANG}.pptx"
prs.save(out); print("saved", out, "slides", len(prs.slides))
