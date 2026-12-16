"""Full 28-slide project presentation (EN/PL) in the clean Brand24 editorial design system.
Covers the complete original long deck upgraded with all latest verified findings (E237, E241-E243).
Zero personal data, handles, or URLs.

Run:
    .venv/bin/python pitchdeck/full_deck_build.py en
    .venv/bin/python pitchdeck/full_deck_build.py pl
"""
import sys
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

HERE = Path(__file__).parent
FIG = HERE.parent / "figures"
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"

# Brand24 editorial palette (matches brand24_build.py & A0 poster)
PAPER = RGBColor(0xEF, 0xEB, 0xE1)
CARD = RGBColor(0xFB, 0xFA, 0xF6)
INK = RGBColor(0x14, 0x14, 0x14)
INK2 = RGBColor(0x4A, 0x47, 0x40)
BLUE = RGBColor(0x23, 0x37, 0xFF)
LIME = RGBColor(0xD9, 0xFF, 0x3F)
LINE = RGBColor(0xD6, 0xD0, 0xC3)
WARN_BG = RGBColor(0xFC, 0xE6, 0xD4)
WARN_TXT = RGBColor(0xA6, 0x3A, 0x00)
BLUE_TINT = RGBColor(0xEA, 0xEE, 0xFF)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT = "DejaVu Sans"


def dnum(s: str) -> str:
    """Format decimal dot/comma according to language."""
    if LANG == "pl":
        return s.replace(".", ",")
    return s


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
SLIDE_NUM = 0
TOTAL_SLIDES = 28


def set_bg(slide, color=PAPER):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, section_tag, title):
    global SLIDE_NUM
    SLIDE_NUM += 1
    set_bg(slide, PAPER)
    # Top ink hairline
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(0.28), Inches(12.13), Inches(0.04))
    bar.fill.solid(); bar.fill.fore_color.rgb = INK; bar.line.fill.background()
    # Kicker
    k = slide.shapes.add_textbox(Inches(0.6), Inches(0.36), Inches(10.5), Inches(0.26))
    kp = k.text_frame.paragraphs[0]
    kp.text = (
        f"DIGITAL MEDIA ANALYSIS · WROCŁAW TECH · {section_tag}"
        if LANG == "en"
        else f"ANALIZA MEDIÓW CYFROWYCH · POLITECHNIKA WROCŁAWSKA · {section_tag}"
    )
    kp.font.name = FONT; kp.font.size = Pt(8.8); kp.font.bold = True; kp.font.color.rgb = INK2
    # Slide counter top-right
    sc = slide.shapes.add_textbox(Inches(11.3), Inches(0.36), Inches(1.43), Inches(0.26))
    sp = sc.text_frame.paragraphs[0]; sp.alignment = PP_ALIGN.RIGHT
    sp.text = f"{SLIDE_NUM:02d} / {TOTAL_SLIDES:02d}"
    sp.font.name = FONT; sp.font.size = Pt(9); sp.font.bold = True; sp.font.color.rgb = BLUE
    # Title
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.65), Inches(12.13), Inches(0.58))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = title
    p.font.name = FONT; p.font.size = Pt(18.8); p.font.bold = True; p.font.color.rgb = INK
    # Rule
    bar2 = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(1.30), Inches(12.13), Inches(0.02))
    bar2.fill.solid(); bar2.fill.fore_color.rgb = LINE; bar2.line.fill.background()


def add_footer(slide, text):
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(7.02), Inches(12.13), Inches(0.36))
    tf = tb.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.text = text
    p.font.name = FONT; p.font.size = Pt(9.2); p.font.color.rgb = INK2


def add_card(slide, left, top, width, height, fill=CARD, border=LINE, bw=1.0):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    sh.fill.solid(); sh.fill.fore_color.rgb = fill
    if border is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = border; sh.line.width = Pt(bw)
    return sh


def add_labeled_card(slide, left, top, width, height, label, body_lines, fill=CARD, border=INK, accent=BLUE, body_size=13.0):
    add_card(slide, left, top, width, height, fill=fill, border=border, bw=1.0)
    # Tag strip
    tag = slide.shapes.add_textbox(Inches(left + 0.16), Inches(top + 0.10), Inches(width - 0.32), Inches(0.32))
    tp = tag.text_frame.paragraphs[0]; tp.text = label.upper()
    tp.font.name = FONT; tp.font.size = Pt(9.5); tp.font.bold = True; tp.font.color.rgb = accent
    # Body
    tb = slide.shapes.add_textbox(Inches(left + 0.16), Inches(top + 0.42), Inches(width - 0.32), Inches(height - 0.50))
    tf = tb.text_frame; tf.word_wrap = True
    for i, line in enumerate(body_lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.font.name = FONT; p.font.size = Pt(body_size); p.font.color.rgb = INK
        p.space_after = Pt(6)


def add_bullets(slide, items, left=0.62, top=1.50, width=5.6, height=5.3, size=13.5, space=9):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame; tf.word_wrap = True
    for i, t in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = "▪  " + t
        p.font.name = FONT; p.font.size = Pt(size); p.font.color.rgb = INK
        p.space_after = Pt(space)


def add_table(slide, headers, rows, left, top, width, height, col_widths, font_size=11.0,
              hl_rows=None, warn_cells=None, right_cols=None, bold_rows=None):
    hl_rows = set(hl_rows or [])
    warn_cells = set(warn_cells or [])
    right_cols = set(right_cols or [])
    bold_rows = set(bold_rows or [])
    tbl_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(left), Inches(top), Inches(width), Inches(height))
    tbl = tbl_shape.table
    for ci, w in enumerate(col_widths):
        tbl.columns[ci].width = Inches(w)
    for ci, h in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid(); cell.fill.fore_color.rgb = INK
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]; p.text = h
        p.font.name = FONT; p.font.size = Pt(font_size); p.font.bold = True; p.font.color.rgb = LIME
        if ci in right_cols:
            p.alignment = PP_ALIGN.RIGHT
    for ri, row in enumerate(rows, 1):
        is_hl = ri in hl_rows
        is_bold = is_hl or (ri in bold_rows)
        for ci, val in enumerate(row):
            cell = tbl.cell(ri, ci)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            if (ri, ci) in warn_cells:
                cell.fill.solid(); cell.fill.fore_color.rgb = WARN_BG
            elif is_hl:
                cell.fill.solid(); cell.fill.fore_color.rgb = LIME
            else:
                cell.fill.solid(); cell.fill.fore_color.rgb = CARD if ri % 2 else PAPER
            p = cell.text_frame.paragraphs[0]; p.text = str(val)
            p.font.name = FONT; p.font.size = Pt(font_size); p.font.bold = is_bold or ((ri, ci) in warn_cells)
            if (ri, ci) in warn_cells:
                p.font.color.rgb = WARN_TXT
            elif is_hl and ci in right_cols:
                p.font.color.rgb = BLUE
            else:
                p.font.color.rgb = INK
            if ci in right_cols:
                p.alignment = PP_ALIGN.RIGHT


def pic_fit(slide, fname, left, top, max_w, max_h, frame=False):
    path = FIG / fname
    w_px, h_px = Image.open(path).size
    ar = w_px / h_px
    if max_w / max_h > ar:
        h = max_h
        w = h * ar
    else:
        w = max_w
        h = w / ar
    x = left + (max_w - w) / 2
    y = top + (max_h - h) / 2
    if frame:
        add_card(slide, x - 0.05, y - 0.05, w + 0.10, h + 0.10, fill=WHITE, border=LINE, bw=0.8)
    slide.shapes.add_picture(str(path), Inches(x), Inches(y), width=Inches(w), height=Inches(h))


def kpi_box(slide, left, top, width, height, value, caption, fill=CARD, val_color=BLUE, border=INK):
    sh = add_card(slide, left, top, width, height, fill=fill, border=border, bw=1.1)
    tf = sh.text_frame; tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p1 = tf.paragraphs[0]; p1.alignment = PP_ALIGN.CENTER; p1.text = value
    p1.font.name = FONT; p1.font.size = Pt(22); p1.font.bold = True; p1.font.color.rgb = val_color
    p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER; p2.text = caption
    p2.font.name = FONT; p2.font.size = Pt(10.5); p2.font.color.rgb = INK2; p2.space_before = Pt(4)


# ==============================================================================
# SLIDE 01 — COVER
# ==============================================================================
s = prs.slides.add_slide(BLANK)
SLIDE_NUM += 1
set_bg(s, PAPER)
band = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.28))
band.fill.solid(); band.fill.fore_color.rgb = BLUE; band.line.fill.background()

k = s.shapes.add_textbox(Inches(0.8), Inches(0.95), Inches(11.7), Inches(0.4))
kp = k.text_frame.paragraphs[0]
kp.text = (
    "DIGITAL MEDIA ANALYSIS · WROCŁAW UNIVERSITY OF SCIENCE AND TECHNOLOGY · FULL DECK"
    if LANG == "en"
    else "ANALIZA MEDIÓW CYFROWYCH · POLITECHNIKA WROCŁAWSKA · PEŁNA PREZENTACJA"
)
kp.font.name = FONT; kp.font.size = Pt(11.5); kp.font.bold = True; kp.font.color.rgb = BLUE

tb = s.shapes.add_textbox(Inches(0.8), Inches(1.65), Inches(11.7), Inches(2.5))
tf = tb.text_frame; tf.word_wrap = True
p = tf.paragraphs[0]
p.text = (
    "Estimating Hidden Visibility of Social Media Posts"
    if LANG == "en"
    else "Szacowanie ukrytej widoczności postów społecznościowych"
)
p.font.name = FONT; p.font.size = Pt(38); p.font.bold = True; p.font.color.rgb = INK

p2 = tf.add_paragraph()
p2.text = (
    "Cross-platform transfer without target views, Brand24 export audit, calibrated intervals & side analyses"
    if LANG == "en"
    else "Przeniesienie modelu między platformami, audyt eksportu Brand24, przedziały CQR i analizy dodatkowe"
)
p2.font.name = FONT; p2.font.size = Pt(18); p2.font.color.rgb = INK2; p2.space_before = Pt(14)

p3 = tf.add_paragraph()
p3.text = (
    "12,500 Brand24 mentions · 348 brands · 5 platforms + Stack Exchange · 238 logged experiments (E01–E243) · December 2026"
    if LANG == "en"
    else "12 500 wzmianek Brand24 · 348 marek · 5 platform + Stack Exchange · 238 eksperymentów (E01–E243) · grudzień 2026"
)
p3.font.name = FONT; p3.font.size = Pt(13); p3.font.color.rgb = INK2; p3.space_before = Pt(18)

hl = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(5.55), Inches(7.8), Inches(0.58))
hl.fill.solid(); hl.fill.fore_color.rgb = LIME; hl.line.fill.background()
hp = hl.text_frame.paragraphs[0]
hp.text = "  Malwina Juchiewicz · Jędrzej Kocięcki · Mikołaj Olesiński"
hp.font.name = FONT; hp.font.size = Pt(14.5); hp.font.bold = True; hp.font.color.rgb = INK

# ==============================================================================
# SLIDE 02 — RESEARCH QUESTION & CORE ANSWER
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "01 · QUESTION" if LANG == "en" else "01 · PYTANIE BADAWCZE",
    "Can hidden Facebook & Instagram views be estimated from likes?"
    if LANG == "en"
    else "Czy wyświetlenia FB i IG da się oszacować z lajków?",
)
qbox = add_card(s, 0.6, 1.55, 12.13, 1.05, fill=BLUE_TINT, border=BLUE, bw=1.2)
qp = qbox.text_frame.paragraphs[0]; qp.alignment = PP_ALIGN.CENTER; qbox.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
qbox.text_frame.word_wrap = True
qp.text = (
    "Can a model estimate video & reel views from visible likes and comments when the target platform exposes zero views in training?"
    if LANG == "en"
    else "Czy model, który nie widział ani jednego wyświetlenia z FB i IG, oszacuje wyświetlenia filmów i rolek z samych lajków i komentarzy?"
)
qp.font.name = FONT; qp.font.size = Pt(16.5); qp.font.bold = True; qp.font.color.rgb = INK

add_labeled_card(
    s, 0.6, 2.85, 5.9, 2.0,
    "THE PROBLEM" if LANG == "en" else "PROBLEM",
    [
        "TikTok, YouTube & X include view counts in media-monitoring exports (though X misses 25%)."
        if LANG == "en" else "TikTok, YouTube i X mają wyświetlenia w eksporcie (choć na X brakuje 25%).",
        "Facebook & Instagram hide view counts completely; platforms monetize reach via ads."
        if LANG == "en" else "Facebook i Instagram ukrywają wyświetlenia — zasięg przybliża się sztywną regułą bez miar niepewności.",
    ],
    accent=BLUE, body_size=13.5,
)
add_labeled_card(
    s, 6.83, 2.85, 5.9, 2.0,
    "OUR SETUP (ZERO-SHOT TRANSFER)" if LANG == "en" else "PODEJŚCIE (TRANSFER BEZ ETYKIET)",
    [
        "Train only on platforms with views (X + YouTube); never show a single FB or IG view during training."
        if LANG == "en" else "Uczymy wyłącznie na X + YouTube — model nie widzi ani jednego wyświetlenia z FB ani IG.",
        "Evaluate strictly on 1,044 same-moment ground-truth views we read directly from public FB videos & IG reels."
        if LANG == "en" else "Oceniamy na 1 044 prawdziwych wyświetleniach odczytanych przez nas z filmów FB (402) i rolek IG (642).",
    ],
    accent=BLUE, body_size=13.5,
)

ans = add_card(s, 0.6, 5.15, 12.13, 1.55, fill=LIME, border=INK, bw=1.2)
atf = ans.text_frame; atf.word_wrap = True; atf.vertical_anchor = MSO_ANCHOR.MIDDLE
ap1 = atf.paragraphs[0]; ap1.alignment = PP_ALIGN.LEFT
ap1.text = "  SHORT ANSWER: YES — TYPICAL ERROR ×2.43 (FB) & ×2.72 (IG), ×2.41 WITH FRESH SOURCE" if LANG == "en" else "  ODPOWIEDŹ W SKRÓCIE: TAK — TYPOWY BŁĄD ×2,43 (FB) I ×2,72 (IG), ×2,41 ZE ŚWIEŻYM ŹRÓDŁEM"
ap1.font.name = FONT; ap1.font.size = Pt(14.0); ap1.font.bold = True; ap1.font.color.rgb = INK
ap2 = atf.add_paragraph(); ap2.alignment = PP_ALIGN.LEFT
ap2.text = (
    "  A 2-feature linear ridge (likes + comments) transfers the views-per-like ratio; fresh same-moment reactions matter far more than model complexity."
    if LANG == "en"
    else "  Wystarcza prosta regresja liniowa (ridge) na lajkach i komentarzach; świeżość odczytu reakcji daje dużo więcej niż złożoność modelu."
)
ap2.font.name = FONT; ap2.font.size = Pt(13); ap2.font.color.rgb = INK; ap2.space_before = Pt(6)
add_footer(s, "Scope: 12,500 Brand24 mentions (348 brands, 5 platforms) + 538 Stack Exchange questions as negative test." if LANG == "en" else "Zakres: 12 500 wzmianek Brand24 (348 marek, 5 platform) + 538 pytań ze Stack Exchange jako test negatywny.")

# ==============================================================================
# SLIDE 03 — DATASET OVERVIEW
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "02 · DATA" if LANG == "en" else "02 · DANE",
    "Three platforms expose views in export; FB & IG measured by us"
    if LANG == "en"
    else "Trzy platformy mają wyświetlenia, FB i IG zmierzyliśmy sami",
)
add_table(
    s,
    ["Platform", "Brands", "Posts w/ views", "View source", "Views/like"]
    if LANG == "en" else ["Platforma", "Marki", "Posty z wyśw.", "Źródło wyśw.", "Wyśw./lajk"],
    [
        ("TikTok", "266", "2,491" if LANG == "en" else "2 491", "Brand24 export" if LANG == "en" else "eksport Brand24", "25"),
        ("YouTube", "273", "2,441" if LANG == "en" else "2 441", "Brand24 export" if LANG == "en" else "eksport Brand24", "26"),
        ("X", "252", "1,803" if LANG == "en" else "1 803", "Brand24 export" if LANG == "en" else "eksport Brand24", "22"),
        ("Facebook", "20", "402", "our read (videos)" if LANG == "en" else "nasz odczyt (filmy)", "35"),
        ("Instagram", "11", "642", "our read (reels)" if LANG == "en" else "nasz odczyt (rolki)", "53"),
    ],
    left=0.6, top=1.55, width=6.45, height=3.35,
    col_widths=[1.25, 0.85, 1.35, 1.95, 1.05], font_size=11.5,
    hl_rows={4, 5}, right_cols={1, 2, 4},
)
add_labeled_card(
    s, 0.6, 5.10, 6.45, 1.7,
    "SAMPLE FACTS" if LANG == "en" else "CHARAKTERYSTYKA PRÓBY",
    [
        "12,500 mentions (2,500 per platform), 348 brands, 19 columns; ~85% from Apr–Aug 2026."
        if LANG == "en" else "12 500 wzmianek (po 2 500 na platformę), 348 marek, 19 kolumn; ~85% z IV–VIII 2026.",
        "85% English; Polish is #2 (606 mentions). Highlighted rows (FB/IG) are evaluation-only."
        if LANG == "en" else "85% angielski, polski na 2. miejscu (606 postów). Wyróżnione wiersze FB/IG służą wyłącznie do oceny.",
    ],
    accent=BLUE, body_size=11.5,
)
pic_fit(s, f"brand24_coverage_{LANG}.png", 7.25, 1.55, 5.48, 5.25, frame=True)
add_footer(s, "Views/like: median ratio on posts with >=1 like. Authors: TT 2,411 · YT 2,041 · X 1,658 · FB 182+ · IG 541." if LANG == "en" else "Wyśw./lajk: mediana dla postów z >=1 lajkiem. Autorzy: TT 2 411 · YT 2 041 · X 1 658 · FB 182+ · IG 541.")

# ==============================================================================
# SLIDE 04 — GROUND-TRUTH COLLECTION & PROTOCOL
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "02 · PROTOCOL" if LANG == "en" else "02 · PROTOKÓŁ ZBIERANIA DANYCH",
    "We collected FB/IG views and same-moment re-reads directly from pages"
    if LANG == "en"
    else "Wyświetlenia FB/IG i świeże odczyty zebraliśmy sami, w jednej chwili",
)
add_table(
    s,
    ["Source", "What we collected", "Posts"] if LANG == "en" else ["Źródło", "Co dodaliśmy", "Posty"],
    [
        ("Facebook", "public video_view_count + fresh likes/comments" if LANG == "en" else "wyświetlenia filmów + świeże lajki/komentarze", "402 / 470"),
        ("Instagram", "logged-in reel views + visible likes/comments" if LANG == "en" else "wyświetlenia rolek + widoczne lajki/komentarze", "642 / 976"),
        ("YouTube re-read" if LANG == "en" else "YouTube (odczyt)", "fresh views & reactions (yt-dlp; 1,376 full)" if LANG == "en" else "ponowny odczyt wyśw. i reakcji (1 376 pełnych)", "2,297" if LANG == "en" else "2 297"),
        ("X re-read" if LANG == "en" else "X (odczyt)", "FxTwitter (98% exact match vs paid X API)" if LANG == "en" else "FxTwitter (98% zgodności z płatnym API X)", "2,013" if LANG == "en" else "2 013"),
        ("TikTok re-read" if LANG == "en" else "TikTok (pilot)", "same-moment pilot re-read (of 500 sampled)" if LANG == "en" else "pilotażowy ponowny odczyt (z 500)", "426 / 500"),
        ("Stack Exchange", "brand questions from public API (48 brands)" if LANG == "en" else "pytania o marki z publicznego API (48 marek)", "538"),
        ("51-author panel" if LANG == "en" else "Panel 51 autorów", "matched creators: YouTube videos + X posts" if LANG == "en" else "ci sami twórcy: filmy YT + posty X", "1,578 + 400" if LANG == "en" else "1 578 + 400"),
    ],
    left=0.6, top=1.55, width=7.1, height=5.15,
    col_widths=[1.75, 4.15, 1.2], font_size=11.0,
    hl_rows={1, 2}, right_cols={2},
)
add_labeled_card(
    s, 7.95, 1.55, 4.78, 2.5,
    "STRICT EVALUATION PROTOCOL" if LANG == "en" else "ŚCISŁY PROTOKÓŁ OCENY",
    [
        "• FB/IG views and reactions read at the exact same moment."
        if LANG == "en" else "• Wyświetlenia i reakcje FB/IG odczytane w tej samej chwili.",
        "• FB/IG strictly held out — zero target views ever enter training."
        if LANG == "en" else "• FB/IG tylko do oceny — zero etykiet celu w treningu.",
        "• X + YT chosen before evaluating FB/IG (tested all 15 source sets too)."
        if LANG == "en" else "• X + YT wybrane przed oceną FB/IG (sprawdziliśmy też wszystkie 15 zestawów).",
    ],
    fill=BLUE_TINT, border=BLUE, accent=BLUE, body_size=11.8,
)
add_labeled_card(
    s, 7.95, 4.25, 4.78, 2.45,
    "REMOVED & UNMEASURABLE POSTS" if LANG == "en" else "USUNIĘTE I NIEMIERZALNE POSTY",
    [
        "• Facebook: 2,030/2,500 are text/photo (no counter); 68/470 videos removed; 60/60 static over 3 days (1.000)."
        if LANG == "en" else "• Facebook: 2 030/2 500 to zdjęcia/tekst bez licznika; 68/470 filmów usuniętych; licznik statyczny (1,000 na 60/60).",
        "• Instagram: 261/976 reels removed, 19 no counter, 54 hidden likes → 642 evaluated."
        if LANG == "en" else "• Instagram: 261/976 usuniętych, 19 bez licznika, 54 z ukrytymi lajkami → 642 w ocenie.",
    ],
    fill=CARD, border=INK, accent=WARN_TXT, body_size=11.5,
)
add_footer(s, "GDPR compliance: raw URLs and author handles remain local only; zero personal data or handles appear in reports or repo." if LANG == "en" else "Zgodność z RODO: surowe URL-e i uchwyty autorów pozostają wyłącznie lokalnie; zero danych osobowych w raportach.")

# ==============================================================================
# SLIDE 05 — EXPORT MISSINGNESS HEATMAP
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "03 · EXPORT AUDIT" if LANG == "en" else "03 · AUDYT EKSPORTU",
    "Missing data in the Brand24 export is strongly platform-dependent"
    if LANG == "en"
    else "Braki danych w eksporcie Brand24 nie są losowe — zależą od platformy",
)
add_table(
    s,
    ["Export field (2,500 rows/platform)", "TikTok", "YouTube", "X", "Facebook", "Instagram"]
    if LANG == "en" else ["Pole w eksporcie (2 500/platformę)", "TikTok", "YouTube", "X", "Facebook", "Instagram"],
    [
        ("view_count (missing)" if LANG == "en" else "view_count (puste)", "0%", "1%", "25%", "100%", "100%"),
        ("shares (missing)" if LANG == "en" else "shares (puste)", "0%", "41%", "0%", "0%", "100%"),
        ("comments (missing)" if LANG == "en" else "comments (puste)", "0%", "9%", "69%", "0%*", "0%"),
        ("author_followers (missing)" if LANG == "en" else "author_followers (puste)", "0%", "0%", "0%", "27%", "92%"),
        ("country (missing)" if LANG == "en" else "country (puste)", "4%", "19%", "81%", "79%", "81%"),
        ("sentiment (missing)" if LANG == "en" else "sentiment (puste)", "11%", "11%", "9%", "90%", "90%"),
        ("likes == 0 (stored zero)" if LANG == "en" else "likes == 0 (wpisane zero)", "4%", "26%", "70%", "30%", "46%"),
        ("b24_estimated_reach == 0", "0%", "2%", "11%", "9%", "43%"),
    ],
    left=0.6, top=1.55, width=12.13, height=4.45,
    col_widths=[4.13, 1.6, 1.6, 1.6, 1.6, 1.6], font_size=12.0,
    right_cols={1, 2, 3, 4, 5},
    warn_cells={
        (1, 3), (1, 4), (1, 5),
        (2, 2), (2, 5),
        (3, 3),
        (4, 4), (4, 5),
        (5, 3), (5, 4), (5, 5),
        (6, 4), (6, 5),
        (7, 2), (7, 3), (7, 4), (7, 5),
        (8, 5),
    },
)
note = add_card(s, 0.6, 6.15, 12.13, 0.72, fill=CARD, border=INK, bw=0.9)
np_ = note.text_frame.paragraphs[0]; note.text_frame.word_wrap = True; note.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
np_.text = (
    "  *Facebook export comments have 0% NaN, yet in our verified video sample 96% were stored as 0 despite thousands of real comments. Shaded cells: >=25% missing/zero."
    if LANG == "en"
    else "  *Komentarze Facebooka nie mają NaN, lecz w zmierzonej próbie 96% wierszy miało wpisane 0 mimo tysięcy komentarzy na stronach. Wyróżnione: >=25% braków lub zer."
)
np_.font.name = FONT; np_.font.size = Pt(11); np_.font.color.rgb = INK
add_footer(s, "On X, older 2025 posts miss 66.5% of view counts vs 22.4% in 2026; Instagram also hides followers on 92% of rows and shares on 100%." if LANG == "en" else "Na X starsze posty z 2025 r. tracą 66,5% wyświetleń wobec 22,4% w 2026 r.; Instagram ukrywa obserwujących w 92% wierszy.")

# ==============================================================================
# SLIDE 06 — EXPORT STALENESS & FALSE ZEROS
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "03 · EXPORT AUDIT" if LANG == "en" else "03 · AUDYT EKSPORTU",
    "Export vs fresh reads: staleness & false zero likes (E204, E233)"
    if LANG == "en"
    else "Eksport vs świeży odczyt: nieświeżość i fałszywe zera (E204, E233)",
)
add_bullets(
    s,
    [
        "X views (1,508 posts): fresh FxTwitter reads are ×2.00 higher at median (Spearman ρ = 0.905); paid X API on 50 posts confirms ×1.79 (98% exact match with FxTwitter)."
        if LANG == "en" else "Wyświetlenia X (1 508 postów): świeży odczyt FxTwitter jest medianowo ×2,00 wyższy (Spearman 0,905); płatne API X na 50 postach potwierdza ×1,79 (98% zgodności).",
        "YouTube views: fresh read is ×1.35 higher at median (p90 ×20.7, ρ = 0.856); TikTok export was already fresh (×1.09, ρ = 0.953)."
        if LANG == "en" else "YouTube: świeży odczyt ×1,35 wyższy w medianie (p90 ×20,7, ρ = 0,856); eksport TikToka był niemal świeży (×1,09, ρ = 0,953).",
        "YouTube false zeros (E233): checking 20 videos stored as likes = 0 in the export revealed 10 with positive likes on the page, only 6 true zeros, and 4 unknown."
        if LANG == "en" else "Fałszywe zera na YouTube (E233): spośród 20 filmów z likes = 0 w eksporcie aż 10 ma dodatnie lajki na stronie, tylko 6 to prawdziwe zera, 4 nieznane.",
        "Facebook reactions (E177): export likes are ×2.0 below current page counts and comments are almost all zero — doubling error for any model fed stale export fields."
        if LANG == "en" else "Reakcje na Facebooku (E177): lajki w eksporcie są ×2,0 niższe niż na stronie, a komentarze prawie zawsze zerowe — podwaja to błąd modelu.",
    ],
    left=0.6, top=1.55, width=4.85, size=12.6, space=10,
)
pic_fit(s, f"brand24_x_export_vs_read_{LANG}.png", 5.65, 1.55, 3.65, 5.15, frame=True)
pic_fit(s, f"brand24_yt_zero_likes_{LANG}.png", 9.45, 1.55, 3.28, 5.15, frame=True)
add_footer(s, "Stale reads preserve rank well (ρ = 0.86–0.95) but shift levels and reshuffle ~50% of the top-1% viral list (YT 11/22, X 9/15)." if LANG == "en" else "Nieświeże odczyty dobrze trzymają kolejność (ρ = 0,86–0,95), ale zaniżają poziomy i zmieniają połowę listy top 1% wirali (YT 11/22, X 9/15).")

# ==============================================================================
# SLIDE 07 — VIEWS VS LIKES & METRICS
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "04 · SIGNAL & METRIC" if LANG == "en" else "04 · SYGNAŁ I METRYKA",
    "10× more likes means ~6–12× more views across every platform"
    if LANG == "en"
    else "10× więcej lajków to ok. 6–12× więcej wyświetleń na każdej platformie",
)
pic_fit(s, f"data_overview_{LANG}.png", 0.6, 1.48, 12.13, 3.85, frame=True)
add_labeled_card(
    s, 0.6, 5.48, 5.9, 1.42,
    "MAIN METRIC: TYPICAL ERROR (10^MAE)" if LANG == "en" else "GŁÓWNA METRYKA: TYPOWY BŁĄD (10^MAE)",
    [
        "MAE = mean |log10(estimate) − log10(truth)|. Typical error ×2 means a 1,000-view post is typically estimated between 500 and 2,000."
        if LANG == "en" else "MAE = średnia |log10(oszacowanie) − log10(prawda)|. Błąd ×2 oznacza, że post z 1 000 wyśw. trafia między 500 a 2 000.",
    ],
    accent=BLUE, body_size=11.5,
)
add_labeled_card(
    s, 6.83, 5.48, 5.9, 1.42,
    "SIMPLE BASELINE: LIKES MULTIPLIER k" if LANG == "en" else "PROSTE ODNIESIENIE: MNOŻNIK LAJKÓW k",
    [
        "Views = k × likes, where k is learned only on training platforms (never target). Example: k ≈ 25 on X + YT → 40 likes ≈ 1,000 views."
        if LANG == "en" else "Wyświetlenia = k × lajki, gdzie k pochodzi wyłącznie z platform treningowych (k ≈ 25 dla X + YT → 40 lajków ≈ 1 000 wyśw.).",
    ],
    accent=BLUE, body_size=11.5,
)
add_footer(s, "Strong skew (median 366, mean 15,652, max 16M) requires log10 scale, medians, and brand-cluster bootstrap 95% CIs." if LANG == "en" else "Silna skośność (mediana 366, średnia 15 652, maks. 16 mln) wymaga skali log10, median i przedziałów ufności z bootstrapu po markach.")

# ==============================================================================
# SLIDE 08 — MAIN SCATTER PLOT (5 PLATFORMS)
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "05 · MAIN RESULTS" if LANG == "en" else "05 · GŁÓWNE WYNIKI",
    "Estimated vs true views across all five platforms (in-platform & transfer)"
    if LANG == "en"
    else "Oszacowane a prawdziwe wyświetlenia na wszystkich pięciu platformach",
)
pic_fit(s, f"preprint_main_{LANG}.png", 0.6, 1.48, 12.13, 4.25, frame=True)
kpi_box(s, 0.6, 5.88, 2.85, 1.0, dnum("×1.87 / 67%"), "TikTok in-plat. (within ×2)" if LANG == "en" else "TikTok w platf. (w gr. ×2)")
kpi_box(s, 3.68, 5.88, 2.85, 1.0, dnum("×2.90 / 43%"), "YouTube in-plat. (within ×2)" if LANG == "en" else "YouTube w platf. (w gr. ×2)")
kpi_box(s, 6.76, 5.88, 2.85, 1.0, dnum("×2.43 / 53%"), "Facebook transfer (0 FB train)" if LANG == "en" else "Facebook transfer (0 FB)", fill=LIME, val_color=INK)
kpi_box(s, 9.84, 5.88, 2.89, 1.0, dnum("×2.72 / 40%"), "Instagram transfer (×2.41 fresh)" if LANG == "en" else "Instagram transfer (×2,41 świeże)", fill=LIME, val_color=INK)
add_footer(s, "Left 3 panels: CatBoost (8 fields, strict brand ∪ author ∪ text CV). Right 2 panels: X + YT ridge (likes + comments only). Grey band: within ×2." if LANG == "en" else "Lewe 3 panele: CatBoost (8 pól, ścisła walidacja). Prawe 2 panele: ridge z X + YT (tylko lajki + komentarze). Szary pas: w granicach ×2.")

# ==============================================================================
# SLIDE 09 — 12 MODEL FAMILIES (STRICT E237)
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "05 · MODEL FAMILIES" if LANG == "en" else "05 · RODZINY MODELI",
    "In-platform: all 12 nonlinear families converge to the same error (E237)"
    if LANG == "en"
    else "Wewnątrz platformy wszystkie 12 rodzin zbiega do tego samego błędu (E237)",
)
add_table(
    s,
    ["Model (typical error ×)", "TT", "YT", "X"] if LANG == "en" else ["Model (typowy błąd ×)", "TT", "YT", "X"],
    [
        ("Platform median" if LANG == "en" else "Mediana platformy", dnum("×4.60"), dnum("×8.79"), dnum("×4.65")),
        ("Followers multiplier" if LANG == "en" else "Mnożnik obserwujących", dnum("×8.30"), dnum("×7.16"), dnum("×7.57")),
        ("Likes multiplier" if LANG == "en" else "Mnożnik lajków", dnum("×2.23"), dnum("×4.06"), dnum("×3.63")),
        ("Ridge / Lasso / Elastic Net", dnum("×1.90"), dnum("×3.51"), dnum("×3.09")),
        ("kNN / SVR (RBF)", dnum("×1.92 / 1.87"), dnum("×3.02 / 2.94"), dnum("×3.15 / 3.06")),
        ("Random Forest / Extra Trees" if LANG == "en" else "Las losowy / Extra Trees", dnum("×1.88 / 1.88"), dnum("×2.88 / 2.87"), dnum("×3.00 / 3.01")),
        ("Gradient Boosting / LightGBM", dnum("×1.88 / 1.88"), dnum("×2.88 / 2.89"), dnum("×3.00 / 3.01")),
        ("XGBoost", dnum("×1.87"), dnum("×2.85"), dnum("×3.00")),
        ("CatBoost (final choice)" if LANG == "en" else "CatBoost (model końcowy)", dnum("×1.87"), dnum("×2.87"), dnum("×3.00")),
    ],
    left=0.6, top=1.55, width=6.15, height=5.15,
    col_widths=[2.85, 1.1, 1.1, 1.1], font_size=10.5,
    hl_rows={9}, right_cols={1, 2, 3},
)
add_table(
    s,
    ["Neural, Foundation & Ensembles", "TT", "YT", "X"] if LANG == "en" else ["Sieci, modele fundacyjne, zespoły", "TT", "YT", "X"],
    [
        ("MLP (neural net)" if LANG == "en" else "MLP (sieć neuronowa)", dnum("×1.89"), dnum("×2.88"), dnum("×3.10")),
        ("GraphSAGE (text similarity graph)" if LANG == "en" else "GraphSAGE (graf tekstów)", dnum("×1.91"), dnum("×3.04"), dnum("×3.05")),
        ("Fine-tuned Transformer*" if LANG == "en" else "Dostrojony Transformer*", dnum("×1.95"), dnum("×2.84"), dnum("×3.09")),
        ("TabPFN v2 (tabular foundation)" if LANG == "en" else "TabPFN v2 (model fundacyjny)", dnum("×1.86"), dnum("×2.77"), dnum("×2.97")),
        ("TabICL (tabular foundation)" if LANG == "en" else "TabICL (model fundacyjny)", dnum("×1.87"), dnum("×2.80"), dnum("×3.01")),
        ("Top-3 family average" if LANG == "en" else "Średnia 3 najlepszych rodzin", dnum("×1.86"), dnum("×2.83"), dnum("×2.99")),
        ("Full stack of all families*" if LANG == "en" else "Stos wszystkich rodzin*", dnum("×1.82"), dnum("×2.66"), dnum("×2.76")),
    ],
    left=7.0, top=1.55, width=5.73, height=3.85,
    col_widths=[2.93, 0.93, 0.93, 0.94], font_size=10.5,
    bold_rows={4, 7}, right_cols={1, 2, 3},
)
add_labeled_card(
    s, 7.0, 5.55, 5.73, 1.15,
    "TAKEAWAY" if LANG == "en" else "WNIOSEK",
    [
        "TabPFN v2 beats CatBoost by only 0.002–0.014 MAE while running ~150× slower. The bottleneck is missing signal (author level), not architecture."
        if LANG == "en" else "TabPFN v2 poprawia CatBoost o zaledwie 0,002–0,014 MAE, licząc się ok. 150× wolniej. Ograniczeniem są dane, nie architektura.",
    ],
    fill=BLUE_TINT, border=BLUE, accent=BLUE, body_size=10.8,
)
add_footer(s, "8 fields (followers, likes, comments, shares + 4 missingness flags), strict brand ∪ author ∪ text 5-fold CV, nested 40-config tuning. *Brand-only split." if LANG == "en" else "8 pól (obserwujący, reakcje + 4 flagi braków), ścisły podział marka ∪ autor ∪ tekst (E237), zagnieżdżone strojenie. *Podział po markach.")

# ==============================================================================
# SLIDE 10 — IN-PLATFORM GAIN VS MULTIPLIER
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "05 · IN-PLATFORM" if LANG == "en" else "05 · WEWNĄTRZ PLATFORMY",
    "Within a platform, CatBoost beats a fixed likes multiplier via extra fields"
    if LANG == "en"
    else "Wewnątrz platformy CatBoost bije mnożnik lajków dzięki dodatkowym polom",
)
add_table(
    s,
    ["Platform", "CatBoost (8 fields)", "Ridge (2 fields)", "Likes multiplier", "Followers multiplier"]
    if LANG == "en" else ["Platforma", "CatBoost (8 pól)", "Ridge (2 pola)", "Mnożnik lajków", "Mnożnik obs."],
    [
        ("TikTok (2,491)" if LANG == "en" else "TikTok (2 491)", dnum("×1.87"), dnum("×1.99"), dnum("×2.23"), dnum("×8.30")),
        ("YouTube (2,441)" if LANG == "en" else "YouTube (2 441)", dnum("×2.90"), dnum("×4.15"), dnum("×4.06"), dnum("×7.16")),
        ("X (1,803)" if LANG == "en" else "X (1 803)", dnum("×3.03"), dnum("×3.30"), dnum("×3.63"), dnum("×7.57")),
    ],
    left=0.6, top=1.65, width=12.13, height=2.55,
    col_widths=[2.53, 2.4, 2.4, 2.4, 2.4], font_size=13.5,
    bold_rows={1, 2, 3}, right_cols={1, 2, 3, 4},
)
add_labeled_card(
    s, 0.6, 4.5, 5.9, 2.15,
    "WHERE THE IN-PLATFORM GAIN COMES FROM" if LANG == "en" else "SKĄD BIERZE SIĘ ZYSK W PLATFORMIE",
    [
        "• Followers, shares, and explicit missingness flags carry real signal once trained on the same platform."
        if LANG == "en" else "• Obserwujący, udostępnienia i jawne flagi braków dają realny zysk, gdy model uczy się na tej samej platformie.",
        "• On YouTube, nonlinearity matters most (26% stored likes = 0, many actually missing — tree splits handle this cleanly)."
        if LANG == "en" else "• Na YouTube kluczowa jest nieliniowość (26% wpisanych likes = 0, często fałszywych — drzewa rozdzielają te przypadki).",
    ],
    accent=BLUE, body_size=12.5,
)
add_labeled_card(
    s, 6.83, 4.5, 5.9, 2.15,
    "WHY FOLLOWERS ALONE FAIL (×7.2–×8.3)" if LANG == "en" else "DLACZEGO SAMI OBSERWUJĄCY ZAWODZĄ (×7,2–×8,3)",
    [
        "• Multiplying followers by a constant misses by ×7–×8 on every platform (worse than even a fixed median on TikTok & X)."
        if LANG == "en" else "• Stały mnożnik obserwujących myli się o ×7–×8 na każdej platformie (gorzej niż sama mediana na TikToku i X).",
        "• Algorithmic feeds distribute posts by engagement, not subscriber count."
        if LANG == "en" else "• Algorytmiczne feedy dystrybuują treści według zaangażowania, a nie samej liczby obserwujących.",
    ],
    fill=LIME, border=INK, accent=INK, body_size=12.5,
)
add_footer(s, "Brand-and-author-grouped 5-fold CV. 95% brand-cluster bootstrap CIs for CatBoost MAE: ±0.012 (TT), ±0.021 (YT), ±0.021 (X)." if LANG == "en" else "5-krotna walidacja po markach i autorach. 95% CI dla CatBoost MAE: ±0,012 (TT), ±0,021 (YT), ±0,021 (X).")

# ==============================================================================
# SLIDE 11 — OUT-OF-PLATFORM TRANSFER: RIDGE VS COMPLEX MODELS
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "06 · ZERO-SHOT TRANSFER" if LANG == "en" else "06 · TRANSFER POZA PLATFORMĘ",
    "Out of platform (FB & IG), simple ridge beats complex models"
    if LANG == "en"
    else "Poza platformą złożone modele i augmentacje nie biją ridge",
)
add_table(
    s,
    ["Method trained on X + YouTube (0 FB/IG views)", "Facebook (402)", "Instagram (642)"]
    if LANG == "en" else ["Metoda uczona na X + YouTube (0 postów FB/IG)", "Facebook (402)", "Instagram (642)"],
    [
        ("Source median (X + YT)" if LANG == "en" else "Stała mediana z X + YT", dnum("×19.87"), dnum("×8.69")),
        ("Fixed likes multiplier (1 parameter)" if LANG == "en" else "Stały mnożnik lajków (1 parametr)", dnum("×2.42"), dnum("×2.94")),
        ("Linear ridge (our choice, L2)" if LANG == "en" else "Regresja ridge (nasz wybór, kara L2)", dnum("×2.43"), dnum("×2.72")),
        ("Lasso (L1) / Elastic Net (L1+L2)", dnum("×2.45"), dnum("×2.73–2.74")),
        ("MLP (neural network)" if LANG == "en" else "MLP (sieć neuronowa)", dnum("×2.47"), dnum("×2.78")),
        ("CatBoost", dnum("×2.61"), dnum("×2.95")),
        ("Augmentation (trend, propensity, mixup; CB/MLP)" if LANG == "en" else "Augmentacja (trend, propensity, mixup; CB/MLP)", dnum("×2.42–2.58"), dnum("×2.75–2.96")),
        ("Extra fields (+shares FB, +followers IG)" if LANG == "en" else "Więcej pól (+udostępnienia FB, +obs. IG)", dnum("×2.44–2.97"), dnum("×2.66–4.58")),
        ("Oracle: ridge trained on target itself (brand CV)" if LANG == "en" else "Odniesienie: ridge uczony na samej platformie celu", dnum("×2.42"), dnum("×2.41")),
    ],
    left=0.6, top=1.55, width=7.55, height=5.15,
    col_widths=[4.75, 1.4, 1.4], font_size=10.8,
    hl_rows={3}, bold_rows={9}, right_cols={1, 2},
)
add_labeled_card(
    s, 8.38, 1.55, 4.35, 2.45,
    "WHY SIMPLE WINS TRANSFER" if LANG == "en" else "DLACZEGO PROSTY MODEL WYGRYWA",
    [
        "• Nonlinear models overfit source-platform quirks (e.g. X zero-like clusters)."
        if LANG == "en" else "• Złożone modele przeuczają się specyfiki źródeł (np. skupisk zer na X).",
        "• Ridge matches target-trained oracle on FB (×2.43 vs ×2.42; Δ = 0.001) and ranks posts with Spearman ρ = 0.91 (FB) & 0.86 (IG)."
        if LANG == "en" else "• Ridge dorównuje modelowi uczonemu na FB (×2,43 vs ×2,42) i świetnie zachowuje kolejność (Spearman 0,91 FB, 0,86 IG).",
    ],
    fill=BLUE_TINT, border=BLUE, accent=BLUE, body_size=11.5,
)
add_labeled_card(
    s, 8.38, 4.2, 4.35, 2.5,
    "CAVEAT ON SAMPLE & IG BIAS" if LANG == "en" else "ZASTRZEŻENIE: PRÓBA I IG",
    [
        "• Only 20 FB brands (95% CI ×2.05–×3.03) and 11 IG brands (CI ×2.49–×3.05)."
        if LANG == "en" else "• Tylko 20 marek FB (95% CI ×2,05–×3,03) i 11 marek IG (CI ×2,49–×3,05).",
        "• On IG, 72% of reels are underestimated by the export-trained source (views/like is 53 vs 22–26 on X/YT); fresh X+YT closes IG gap to ×2.41."
        if LANG == "en" else "• Na IG 72% rolek jest zaniżonych (wyśw./lajk 53 vs 22–26 na X/YT); świeże źródło X+YT obniża błąd IG do ×2,41.",
    ],
    fill=CARD, border=INK, accent=WARN_TXT, body_size=11.2,
)
add_footer(s, "Adding TikTok to X + YT gives ×2.49 (FB) and ×2.69 (IG). Adding text embeddings hurts FB transfer (MAE 0.385 → 0.436)." if LANG == "en" else "Dodanie TikToka do X + YT daje ×2,49 (FB) i ×2,69 (IG). Osadzenia tekstu e5 pogarszają transfer FB (MAE 0,385 → 0,436).")

# ==============================================================================
# SLIDE 12 — TRAINING COMBINATIONS (ALL 15 SETS)
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "06 · SOURCE ROBUSTNESS" if LANG == "en" else "06 · WYBÓR PLATFORM ŹRÓDŁOWYCH",
    "FB & IG accuracy does not depend on cherry-picking X + YouTube"
    if LANG == "en"
    else "Wynik na FB i IG nie zależy od wyboru jednej pary treningowej (X + YT)",
)
pic_fit(s, f"train_combos_simple_{LANG}.png", 0.6, 1.5, 7.6, 5.25, frame=True)
add_labeled_card(
    s, 8.45, 1.5, 4.28, 3.05,
    "ACROSS ALL 15 SOURCE SUBSETS" if LANG == "en" else "PO WSZYSTKICH 15 KOMBINACJACH",
    [
        "• Facebook median error across all 15 subsets excluding FB: ×2.58 (range ×2.39–×3.07)."
        if LANG == "en" else "• Facebook — mediana błędu po 15 zestawach bez FB: ×2,58 (zakres ×2,39–×3,07).",
        "• Instagram median across all 15 subsets excluding IG: ×2.65 (range ×2.47–×2.82)."
        if LANG == "en" else "• Instagram — mediana po 15 zestawach bez IG: ×2,65 (zakres ×2,47–×2,82).",
        "• Only X as a target is much harder in the export (×3.60–×4.64) due to 62% zero-like posts and stale export views."
        if LANG == "en" else "• Wyjątkiem jest X jako cel (×3,60–×4,64) z powodu 62% postów bez lajka i przestarzałych wyświetleń w eksporcie.",
    ],
    accent=BLUE, body_size=11.8,
)
kpi_box(s, 8.45, 4.78, 2.05, 1.95, dnum("×2.58"), "FB median\n(15 source sets)" if LANG == "en" else "mediana FB\n(15 zestawów)", fill=LIME, val_color=INK)
kpi_box(s, 10.68, 4.78, 2.05, 1.95, dnum("×2.65"), "IG median\n(15 source sets)" if LANG == "en" else "mediana IG\n(15 zestawów)", fill=LIME, val_color=INK)
add_footer(s, "Ridge on log(1+likes) and log(1+comments), pooled source platforms, evaluated zero-shot on held-out target." if LANG == "en" else "Ridge na log(1+lajki) i log(1+komentarze), platformy źródłowe połączone, ocena bez etykiet celu.")

# ==============================================================================
# SLIDE 13 — SIX PLATFORMS & STACK EXCHANGE NEGATIVE TEST
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "06 · NEGATIVE TEST" if LANG == "en" else "06 · TEST NEGATYWNY (6 PLATFORM)",
    "Ridge matches or beats multiplier (except X); Q&A fails level transfer"
    if LANG == "en"
    else "Ridge bije lub remisuje z mnożnikiem (poza X); Q&A zawodzi",
)
add_table(
    s,
    ["Target platform", "Trained on", "Ridge (×)", "Multiplier (×)", "Within ×2 (R/M)", "Winner"]
    if LANG == "en" else ["Platforma celu", "Trening na", "Ridge (×)", "Mnożnik (×)", "W gr. ×2 (R/M)", "Kto lepszy"],
    [
        ("TikTok", "X + YT", dnum("×2.05"), dnum("×2.22"), "57% / 52%", "Ridge (−8%)" if LANG == "en" else "Ridge (−8%)"),
        ("YouTube", "TT + X", dnum("×4.09"), dnum("×4.02"), "39% / 38%", "Tie" if LANG == "en" else "Remis"),
        ("X", "TT + YT", dnum("×4.47"), dnum("×3.42"), "27% / 37%", "Multiplier (−23%)" if LANG == "en" else "Mnożnik (−23%)"),
        ("Facebook", "X + YT", dnum("×2.43"), dnum("×2.42"), "53% / 54%", "Tie" if LANG == "en" else "Remis"),
        ("Instagram", "X + YT", dnum("×2.72"), dnum("×2.94"), "40% / 38%", "Ridge (−8%)" if LANG == "en" else "Ridge (−8%)"),
        ("Stack Exchange (538)", "X + YT", dnum("×3.14"), dnum("×5.33"), "28% / 7%", "Both lose to median ×1.96" if LANG == "en" else "Oba przegrywają z medianą ×1,96"),
    ],
    left=0.6, top=1.55, width=12.13, height=3.45,
    col_widths=[2.25, 1.5, 1.45, 1.65, 2.0, 3.28], font_size=11.8,
    hl_rows={1, 4, 5}, warn_cells={(3, 5), (6, 5)}, right_cols={2, 3, 4},
)
add_labeled_card(
    s, 0.6, 5.2, 5.9, 1.62,
    "WHY X HURTS RIDGE IN THE EXPORT" if LANG == "en" else "DLACZEGO RIDGE PRZEGRYWA NA X",
    [
        "69% of X posts miss comments (filled as 0); ridge trained on TT+YT misreads missing comments as zero engagement. Dropping comments cuts X error to ×3.82."
        if LANG == "en" else "69% postów X nie ma komentarzy (wpisujemy 0), a ridge z TT+YT traktuje to jak brak reakcji. Ridge bez komentarzy spada do ×3,82.",
    ],
    accent=WARN_TXT, body_size=11.5,
)
add_labeled_card(
    s, 6.83, 5.2, 5.9, 1.62,
    "STACK EXCHANGE = HONEST BOUNDARY OF TRANSFER" if LANG == "en" else "STACK EXCHANGE = UCZCIWA GRANICA TRANSFERU",
    [
        "538 Q&A brand questions (upvote = like): rank transfers (Spearman ρ = 0.57), but 96% of questions are underestimated — transfer holds for social video/feeds, not Q&A."
        if LANG == "en" else "538 pytań o 48 marek (głos za = lajk): przenosi się tylko kolejność (Spearman 0,57), a 96% pytań jest zaniżonych — transfer działa dla wideo/social, nie Q&A.",
    ],
    accent=BLUE, body_size=11.5,
)
add_footer(s, "Honest negative result: knowing where transfer breaks (Q&A sites, missing comment columns) defines the exact operational scope." if LANG == "en" else "Uczciwy wynik negatywny: pokazanie, gdzie transfer przestaje działać (Q&A, brak komentarzy), wyznacza realny zakres modelu.")

# ==============================================================================
# SLIDE 14 — SAME-MOMENT RE-READS CLOSE THE GAP (E238)
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "07 · FRESHNESS LEVER" if LANG == "en" else "07 · ŚWIEŻOŚĆ ODCZYTU",
    "Reading views & reactions together closes the transfer gap (E238)"
    if LANG == "en"
    else "Odczyt w jednej chwili niemal zrównuje transfer z modelem w platformie (E238)",
)
add_table(
    s,
    ["Setting (2-field ridge)", "Labels", "TikTok", "YouTube", "X", "Facebook", "Instagram"]
    if LANG == "en" else ["Tryb (ridge na 2 polach)", "Etykiety", "TikTok", "YouTube", "X", "Facebook", "Instagram"],
    [
        ("In-platform" if LANG == "en" else "W platformie", "export" if LANG == "en" else "eksport", dnum("×1.99"), dnum("×4.15"), dnum("×3.30"), "—", "—"),
        ("In-platform" if LANG == "en" else "W platformie", "same-moment read" if LANG == "en" else "odczyt razem", dnum("×2.06*"), dnum("×2.10"), dnum("×2.96"), dnum("×2.42"), dnum("×2.41")),
        ("Out-of-platform" if LANG == "en" else "Poza platformą", "export" if LANG == "en" else "eksport", dnum("×2.05"), dnum("×4.09"), dnum("×4.47"), dnum("×2.43"), dnum("×2.72")),
        ("Out-of-platform" if LANG == "en" else "Poza platformą", "same-moment read" if LANG == "en" else "odczyt razem", dnum("×2.29*"), dnum("×2.14"), dnum("×3.01"), dnum("×2.44"), dnum("×2.41")),
    ],
    left=0.6, top=1.55, width=12.13, height=2.95,
    col_widths=[2.33, 2.2, 1.52, 1.52, 1.52, 1.52, 1.52], font_size=12.2,
    hl_rows={4}, bold_rows={2}, right_cols={2, 3, 4, 5, 6},
)
kpi_box(s, 0.6, 4.82, 3.85, 1.85, dnum("×4.09 → ×2.14"), "YouTube transfer error\n(matches in-platform ×2.10!)" if LANG == "en" else "błąd transferu YouTube\n(prawie jak w platformie ×2,10!)", fill=CARD, val_color=BLUE)
kpi_box(s, 4.74, 4.82, 3.85, 1.85, dnum("×4.47 → ×3.01"), "X transfer error\n(matches in-platform ×2.96!)" if LANG == "en" else "błąd transferu X\n(prawie jak w platformie ×2,96!)", fill=CARD, val_color=BLUE)
kpi_box(s, 8.88, 4.82, 3.85, 1.85, dnum("×2.72 → ×2.41"), "Instagram transfer error\n(exact tie with IG oracle ×2.41!)" if LANG == "en" else "błąd transferu Instagram\n(dokładny remis z modelem IG ×2,41!)", fill=LIME, val_color=INK)
add_footer(s, "Same 2-field ridge, brand-grouped CV. Most of the apparent 'domain shift' in the export was simply stale view counts. *TikTok pilot: 426 posts." if LANG == "en" else "Ten sam ridge na 2 polach. Pozorna różnica między platformami w eksporcie wynikała głównie z nieświeżych wyświetleń. *TikTok: pilot 426 postów.")

# ==============================================================================
# SLIDE 15 — WHAT FIELDS IT NEEDS & FAIR BRAND24 LADDER (E176, E177, E241)
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "07 · FAIR COMPARISON" if LANG == "en" else "07 · UCZCIWE PORÓWNANIE Z BRAND24",
    "Fresh reactions drive most of the gain over Brand24's rule (E176, E241)"
    if LANG == "en"
    else "Świeże reakcje dają największy skok dokładności wobec reguły Brand24 (E176, E241)",
)
pic_fit(s, f"preprint_needs_{LANG}.png", 0.6, 1.48, 6.75, 5.25, frame=True)
add_table(
    s,
    ["Facebook (n=402) / Instagram (n=642)", "MAE", "Error"] if LANG == "en" else ["Facebook (n=402) / Instagram (n=642)", "MAE", "Błąd"],
    [
        ("FB: Brand24 all (10.7% zeros as 1)" if LANG == "en" else "FB: Brand24 wszystkie (10,7% zer jako 1)", dnum("1.119"), dnum("×13.14")),
        ("FB: Brand24 fair reach > 0 (n=359, ×4.1 hi)" if LANG == "en" else "FB: Brand24 uczciwie reach>0 (×4,1 za wys.)", dnum("0.932"), dnum("×8.56")),
        ("FB: our ridge on STALE export reactions" if LANG == "en" else "FB: nasz ridge na STARYCH reakcjach eksp.", dnum("0.831"), dnum("×6.77")),
        ("FB: our ridge on FRESH reactions (0 FB train)" if LANG == "en" else "FB: nasz ridge na ŚWIEŻYCH reakcjach", dnum("0.385"), dnum("×2.43")),
        ("IG: Brand24 all (37.5% zeros as 1)" if LANG == "en" else "IG: Brand24 wszystkie (37,5% zer jako 1)", dnum("1.422"), dnum("×26.44")),
        ("IG: Brand24 fair reach > 0 (n=401, ×7.2 lo)" if LANG == "en" else "IG: Brand24 uczciwie reach>0 (×7,2 za nis.)", dnum("0.911"), dnum("×8.16")),
        ("IG: our ridge (export / fresh X+YT source)" if LANG == "en" else "IG: nasz ridge (eksport / świeże X+YT)", dnum("0.44 / .38"), dnum("×2.72 / 2.41")),
    ],
    left=7.55, top=1.55, width=5.18, height=4.1,
    col_widths=[3.02, 0.98, 1.18], font_size=9.7,
    hl_rows={4, 7}, right_cols={1, 2},
)
box = add_card(s, 7.55, 5.82, 5.18, 0.92, fill=BLUE_TINT, border=BLUE, bw=1.1)
bp = box.text_frame.paragraphs[0]; box.text_frame.word_wrap = True; box.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
bp.alignment = PP_ALIGN.CENTER
bp.text = (
    "FB: ×8.56 (B24) → ×6.77 (stale) → ×2.43 (fresh)"
    if LANG == "en" else "FB: ×8,56 (B24) → ×6,77 (stare) → ×2,43 (świeże)"
)
bp.font.name = FONT; bp.font.size = Pt(13.5); bp.font.bold = True; bp.font.color.rgb = BLUE
add_footer(s, "Separate models per missingness pattern always beat zero-imputation; comments alone without likes give ×6.3–×7.4." if LANG == "en" else "Osobny model na wzorzec braków zawsze bije wstawianie zer; same komentarze bez lajków dają błąd ×6,3–×7,4.")

# ==============================================================================
# SLIDE 16 — BRAND24 REACH COLUMN ON X
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "07 · BRAND24 RULE" if LANG == "en" else "07 · REGUŁA BRAND24",
    "Brand24's estimated reach column is far from true views on X"
    if LANG == "en"
    else "Kolumna zasięgu Brand24 jest bardzo daleko od prawdziwych wyświetleń (X)",
)
pic_fit(s, f"final_compare_{LANG}.png", 0.6, 1.5, 12.13, 3.6, frame=True)
add_labeled_card(
    s, 0.6, 5.28, 5.9, 1.52,
    "RECONSTRUCTED RULE (E99, E111, E168)" if LANG == "en" else "ZREKONSTRUOWANA REGUŁA (E99, E111, E168)",
    [
        "b24_estimated_reach behaves like max(k · reactions, c(followers) · followers) with k ≈ 700 (X), 100 (FB), 20 (IG) — vs real medians 22 / 35 / 53."
        if LANG == "en" else "b24_estimated_reach zachowuje się jak max(k · reakcje, c(obs.) · obserwujący) z k ≈ 700 (X), 100 (FB), 20 (IG) wobec prawdziwych 22 / 35 / 53.",
    ],
    accent=BLUE, body_size=11.5,
)
add_labeled_card(
    s, 6.83, 5.28, 5.9, 1.52,
    "FAIR COMPARISON ON X (1,803 POSTS)" if LANG == "en" else "UCZCIWE PORÓWNANIE NA X (1 803 POSTY)",
    [
        "Brand24 reach > 0 misses by ×12.1 (median ×9.3 too high; ×11.47 with 9% zeros clipped). Even our zero-shot model never seeing X reaches ×4.47 (×3.01 fresh)."
        if LANG == "en" else "Brand24 dla reach > 0 myli się o ×12,1 (mediana ×9,3 za wysoko; ×11,47 z zerami). Nawet nasz model, który nigdy nie widział X, ma ×4,47 (×3,01 świeże).",
    ],
    fill=LIME, border=INK, accent=INK, body_size=11.5,
)
add_footer(s, "Note: reach (unique people) differs conceptually from views, yet a ×9–×12 gap shows the rule cannot serve as a view proxy." if LANG == "en" else "Uwaga: unikalny zasięg różni się definicyjnie od wyświetleń, ale rozbieżność ×9–×12 pokazuje skalę przeszacowania.")

# ==============================================================================
# SLIDE 17 — VALIDATION, TEMPORAL STABILITY & CQR INTERVALS
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "08 · UNCERTAINTY & VALIDATION" if LANG == "en" else "08 · WALIDACJA I PRZEDZIAŁY CQR",
    "Leak-free splits, zero temporal drift & calibrated 50% / 90% CQR bands"
    if LANG == "en"
    else "Walidacja bez przecieku, brak dryfu w czasie i trafne pasma CQR",
)
pic_fit(s, f"cqr_bands_{LANG}.png", 0.6, 1.5, 6.95, 5.25, frame=True)
add_labeled_card(
    s, 7.78, 1.5, 4.95, 1.68,
    "CONFORMAL QUANTILE REGRESSION (CQR)" if LANG == "en" else "KONFORMALNA REGRESJA KWANTYLOWA (CQR)",
    [
        "Raw 5–95% quantiles cover only 74% of posts. CQR recalibrates width on held-out folds to 87–91% coverage (FB 91.7%, width 1.83 log10)."
        if LANG == "en" else "Surowe kwantyle 5–95% pokrywały tylko 74% postów. CQR przywraca 87–91% pokrycia (FB 91,7%, szerokość 1,83 log10).",
    ],
    fill=LIME, border=INK, accent=INK, body_size=11.5,
)
add_labeled_card(
    s, 7.78, 3.35, 4.95, 1.65,
    "LEAK-FREE SPLITS (E55, E222)" if LANG == "en" else "WALIDACJA BEZ PRZECIEKU (E55, E222)",
    [
        "Posts sharing a brand, author, or exact text are merged into connected components before 5-fold splitting — every test post is an unseen brand & author."
        if LANG == "en" else "Posty tej samej marki, autora lub o identycznym tekście łączymy w komponenty przed podziałem na 5 fałdów.",
    ],
    accent=BLUE, body_size=11.5,
)
add_labeled_card(
    s, 7.78, 5.17, 4.95, 1.58,
    "TEMPORAL STABILITY (ROLLING-ORIGIN)" if LANG == "en" else "STABILNOŚĆ W CZASIE (ROLLING-ORIGIN)",
    [
        "Train on earlier months, test May–Aug 2026: MAE TT 0.270, YT 0.450, X 0.473 (Δ vs CV: −0.001 / −0.011 / −0.026 → zero drift; CQR 90–93%)."
        if LANG == "en" else "Trening wcześniej, test V–VIII 2026: MAE TT 0,270, YT 0,450, X 0,473 (różnica vs CV −0,001 / −0,011 / −0,026 → brak dryfu).",
    ],
    accent=BLUE, body_size=11.2,
)
add_footer(s, "Caveat: on 70 Facebook videos from pages with >1M followers, 90% CQR under-covers (80–84%) — report point estimates only there." if LANG == "en" else "Zastrzeżenie: na 70 filmach FB ze stron >1 mln obserwujących pasmo 90% pokrywa 80–84% — tam raportujemy tylko estymatę punktową.")

# ==============================================================================
# SLIDE 18 — EXTERNAL VALIDATION OUTSIDE BRAND24
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "08 · EXTERNAL CHECKS" if LANG == "en" else "08 · PRÓBKI SPOZA BRAND24",
    "How the Brand24-trained model behaves on external samples"
    if LANG == "en"
    else "Jak model zachowuje się na niezależnych próbkach spoza eksportu Brand24",
)
add_table(
    s,
    ["External sample (outside Brand24)", "Posts", "Observed result & diagnosis"]
    if LANG == "en" else ["Próbka zewnętrzna (spoza eksportu)", "Posty", "Wynik i diagnoza"],
    [
        ("YouTube: third-party brand mentions (60 brands, no official channels)" if LANG == "en" else "YouTube: wzmianki osób trzecich (60 marek, bez kanałów marek)", "203",
         "Small & mid posts ×3.4–×3.6, viral posts ×11; export-trained model underestimates very large videos." if LANG == "en" else "Małe i średnie posty ×3,4–×3,6, duże ×11; model uczony na eksporcie zaniża duże filmy."),
        ("X: live 7-day paid API search ($1.47)" if LANG == "en" else "X: 7-dniowe wyszukiwanie z płatnego API (1,47 USD)", "98",
         "Typical error ×3.67 (vs median ×5.6); tiny fresh posts slightly overestimated (~×2)." if LANG == "en" else "Typowy błąd ×3,67 (wobec mediany ×5,6); najmniejsze świeże posty zawyżone ok. ×2."),
        ("Stack Exchange: brand Q&A questions (48 brands)" if LANG == "en" else "Stack Exchange: pytania o marki (48 marek)", "538",
         "Level transfer fails (ridge ×3.14 vs constant median ×1.96; 96% underestimated), rank holds (ρ = 0.57)." if LANG == "en" else "Transfer poziomu zawodzi (ridge ×3,14 vs mediana ×1,96; 96% zaniżonych), kolejność zostaje (ρ = 0,57)."),
    ],
    left=0.6, top=1.65, width=12.13, height=3.35,
    col_widths=[4.2, 1.1, 6.83], font_size=12.0,
    right_cols={1},
)
add_labeled_card(
    s, 0.6, 5.25, 12.13, 1.45,
    "KEY DIAGNOSTIC: DISTRIBUTION SHIFT TOWARD SMALL POSTS" if LANG == "en" else "GŁÓWNA DIAGNOZA: EKSPORT TO PRÓBA MAŁYCH POSTÓW",
    [
        "Brand24's export is dominated by small organic mentions (median 27 views on X, 433 on YT, 729 on TT). Deploying outside that size regime requires simple level recalibration on a small labeled slice."
        if LANG == "en" else "Eksport Brand24 składa się głównie z małych wzmianek (mediana 27 wyśw. na X, 433 na YT, 729 na TT). Przeniesienie na bardzo duże konta wymaga prostej rekalibracji poziomu.",
    ],
    fill=BLUE_TINT, border=BLUE, accent=BLUE, body_size=12.5,
)
add_footer(s, "No independent external set exists for TikTok (TikTok Research API requires institutional application)." if LANG == "en" else "Dla TikToka nie mamy niezależnego zbioru zewnętrznego (TikTok Research API wymaga wniosku instytucjonalnego).")

# ==============================================================================
# SLIDE 19 — 20+ EXTRA DATA SOURCES & FEATURES TRIED
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "09 · ABLATIONS" if LANG == "en" else "09 · PRZETESTOWANE CECHY",
    "20+ extra text, graph & external sources: none improved error by >×1.04"
    if LANG == "en"
    else "Ponad 20 źródeł z tekstu, grafów i zewnątrz — żadne nie daje więcej niż ×1,04",
)
pic_fit(s, f"preprint_methods_{LANG}.png", 0.6, 1.48, 7.65, 5.3, frame=True)
add_labeled_card(
    s, 8.45, 1.48, 4.28, 2.52,
    "TEXT, AI LABELS & GRAPHS" if LANG == "en" else "TEKST, ETYKIETY AI I GRAFY",
    [
        "• Text: TF-IDF topics, multilingual e5 embeddings, VADER, CTA/giveaway keywords."
        if LANG == "en" else "• Tekst: tematy TF-IDF, osadzenia e5, VADER, słowa kluczowe CTA.",
        "• AI labels (3 blind LLM runs): mention type (κ = 0.77–0.79) & sentiment (κ = 0.71–0.73)."
        if LANG == "en" else "• Etykiety AI (3 przebiegi): typ (κ = 0,77–0,79) i sentyment (κ = 0,71–0,73).",
        "• Graphs: text kNN (GraphSAGE), author–brand–hashtag (metapath2vec)."
        if LANG == "en" else "• Grafy: podobieństwo tekstów (GraphSAGE), autor–marka–hashtag (metapath2vec).",
    ],
    accent=BLUE, body_size=11.0,
)
add_labeled_card(
    s, 8.45, 4.18, 4.28, 2.60,
    "EXTERNAL & TRAINING TRICKS" if LANG == "en" else "DANE ZEWNĘTRZNE I TRENING",
    [
        "• Wikipedia pageviews, Wikidata (revenue, headcount, firm age), stream buzz, calendar/holidays."
        if LANG == "en" else "• Wikipedia pageviews, Wikidata (przychody, zatrudnienie, wiek firmy), szum w strumieniu, kalendarz.",
        "• Tail oversampling (SMOGN) & self-supervised pretraining (SCARF)."
        if LANG == "en" else "• Nadpróbkowanie ogonów (SMOGN) i reprezentacje bez etykiet (SCARF).",
        "• Result: every single addition stays within ×1.04 of the 8-field CatBoost baseline."
        if LANG == "en" else "• Wynik: żaden dodatek nie przebija ×1,04 wobec 8-polowego CatBoost.",
    ],
    fill=LIME, border=INK, accent=INK, body_size=11.0,
)
add_footer(s, "Horizontal axis: error change after adding each feature group (right = better). Text embeddings even hurt FB transfer." if LANG == "en" else "Oś pozioma: zmiana błędu po dodaniu źródła (w prawo = lepiej). Osadzenia tekstu pogarszają wręcz transfer na FB.")

# ==============================================================================
# SLIDE 20 — LOW REACTIONS & TAILS
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "09 · ERROR ANATOMY" if LANG == "en" else "09 · ANATOMIA BŁĘDU",
    "Where the remaining error lives: zero-reaction posts & irreducible noise"
    if LANG == "en"
    else "Skąd bierze się pozostały błąd: posty bez reakcji i nieusuwalny szum",
)
pic_fit(s, f"reaction_tiers_{LANG}.png", 0.6, 1.48, 12.13, 3.05, frame=True)
add_table(
    s,
    ["Reaction tier (likes + comm. + shares)", "TikTok (share)", "YouTube (share)", "X (share)"]
    if LANG == "en" else ["Przedział reakcji (lajki + kom. + udost.)", "TikTok (udział)", "YouTube (udział)", "X (udział)"],
    [
        ("0 reactions" if LANG == "en" else "0 reakcji", dnum("×3.23 (3%)"), dnum("×4.59 (27%)"), dnum("×3.19 (54%)")),
        ("6–100 reactions" if LANG == "en" else "6–100 reakcji", dnum("×1.75 (53%)"), dnum("×2.45 (32%)"), dnum("×2.57 (9%)")),
        ("All posts" if LANG == "en" else "Wszystkie posty", dnum("×1.87 (100%)"), dnum("×2.90 (100%)"), dnum("×3.03 (100%)")),
        ("Excluding <=5 reactions" if LANG == "en" else "Bez <=5 reakcji", dnum("×1.81 (83%)"), dnum("×2.29 (54%)"), dnum("×2.56 (10%)")),
    ],
    left=0.6, top=4.72, width=7.25, height=2.12,
    col_widths=[3.05, 1.4, 1.4, 1.4], font_size=10.8,
    hl_rows={4}, right_cols={1, 2, 3},
)
add_labeled_card(
    s, 8.05, 4.72, 4.68, 2.12,
    "IRREDUCIBLE NOISE CEILING (E56)" if LANG == "en" else "SUFIT NIEUSUWALNEGO SZUMU (E56)",
    [
        "Posts with nearly identical followers and reactions still differ in views by ×2.8 (TT) / ×6.0 (YT) / ×4.6 (X) → noise floor MAE >= 0.22 / 0.39 / 0.33.",
        "Regression to the mean pulls extremes inward: top 1% is systematically underestimated.",
    ] if LANG == "en" else [
        "Posty o niemal identycznych reakcjach i obserwujących nadal różnią się w wyświetleniach o ×2,8 (TT) / ×6,0 (YT) / ×4,6 (X) → sufit szumu MAE >= 0,22 / 0,39 / 0,33.",
        "Regresja do średniej ściąga skrajności do środka: górny 1% jest systematycznie zaniżany.",
    ],
    accent=WARN_TXT, body_size=10.8,
)
add_footer(s, "On X, 62% of evaluated posts have zero likes — little visible signal means wider error bands." if LANG == "en" else "Na X aż 62% ocenianych postów nie ma ani jednego lajka — mało sygnału oznacza naturalnie większy błąd.")

# ==============================================================================
# SLIDE 21 — THREE VIEW TIERS & DEAD-END TRICKS
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "09 · TIERS & DEAD ENDS" if LANG == "en" else "09 · TRZY PRZEDZIAŁY I ŚLEPE ULICZKI",
    "Three view tiers: 65–78% balanced accuracy; extra tricks gave no gain"
    if LANG == "en"
    else "Trzy przedziały: 65–78% trafności zrównoważonej; inne triki bez zysku",
)
pic_fit(s, f"preprint_bins_{LANG}.png", 0.6, 1.48, 12.13, 3.6, frame=True)
add_labeled_card(
    s, 0.6, 5.22, 12.13, 1.62,
    "MODELLING TRICKS TESTED THAT DID NOT IMPROVE ERROR (TT / YT / X)" if LANG == "en" else "CO JESZCZE PRZETESTOWALIŚMY BEZ POPRAWY WYNIKU (TT / YT / X)",
    [
        "• Target 'views per like', upweighting extreme posts, RMSE / quantile losses, dedicated zero-reaction sub-models, and post-hoc correction: all yielded zero gain."
        if LANG == "en" else "• Cel „wyświetlenia na lajk”, większa waga skrajnych postów, inne funkcje straty (RMSE/kwantyl), osobny model dla zer i korekta po fakcie: brak zysku.",
        "• Confidence-based abstention (most confident 80%): ×1.83 / ×2.62 / ×2.92 vs ×1.87 / ×2.90 / ×3.03 — tiny gain. Two-tier errors on FB/IG/TT/YT occur in only 0.2–1.9% of posts."
        if LANG == "en" else "• Model pewności (najpewniejsze 80%): ×1,83 / ×2,62 / ×2,92 vs ×1,87 / ×2,90 / ×3,03 — śladowy zysk. Pomyłki o dwa przedziały to tylko 0,2–1,9% postów.",
    ],
    accent=BLUE, body_size=11.5,
)
add_footer(s, "Out-of-platform ridge trained on the other four platforms, cut into <1k / 1k–10k / >10k views (guessing = 33%; X fails because 95% of posts are <1k)." if LANG == "en" else "Ridge poza platformą pocięty na <1 tys. / 1–10 tys. / >10 tys. (zgadywanie 33%; na X 95% postów ma <1 tys.).")

# ==============================================================================
# SLIDE 22 — SAME-PLATFORM AUTHOR HISTORY
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "10 · AUTHOR SIGNAL" if LANG == "en" else "10 · HISTORIA AUTORA",
    "Largest untapped gain: same-platform author history (+0.10–0.16 MAE)"
    if LANG == "en"
    else "Największa rezerwa dokładności: historia autora w tej samej platformie",
)
pic_fit(s, f"author_history_{LANG}.png", 0.6, 1.5, 12.13, 3.3, frame=True)
kpi_box(s, 0.6, 5.02, 3.85, 1.72, dnum("ρ = 0.68–0.70"), "Correlation between an author's\n1st and subsequent posts (E68/E70)" if LANG == "en" else "Korelacja między pierwszym\na kolejnymi postami autora (E68/E70)", fill=CARD, val_color=BLUE)
kpi_box(s, 4.74, 5.02, 3.85, 1.72, dnum("+0.10–0.16 MAE"), "Error reduction (×1.3–×1.4)\nusing shrunk prior views (E119)" if LANG == "en" else "Spadek błędu (×1,3–×1,4)\ndzięki korekcie o wcześniejsze posty", fill=LIME, val_color=INK)
kpi_box(s, 8.88, 5.02, 3.85, 1.72, "3–16%", "Repeat-author share in a single\nBrand24 export (limits coverage)" if LANG == "en" else "Udział powtarzających się autorów\nw pojedynczym eksporcie Brand24", fill=CARD, val_color=WARN_TXT)
add_footer(s, "About two-thirds of residual error on TikTok & YouTube is a constant author-level offset — visible only if prior posts by that author are stored." if LANG == "en" else "Około dwie trzecie pozostałego błędu na TT i YT to stały poziom autora — widoczny dopiero przy zachowaniu historii konta.")

# ==============================================================================
# SLIDE 23 — CROSS-PLATFORM AUTHOR PANEL (51 CREATORS, E240/E242)
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "10 · CROSS-PLATFORM PANEL" if LANG == "en" else "10 · PANEL 51 AUTORÓW (YT ↔ X)",
    "Cross-platform prior (YT → X): helps before likes, zero gain after"
    if LANG == "en"
    else "Historia autora YT → X: pomaga przed reakcjami, 0 zysku po lajkach",
)
add_bullets(
    s,
    [
        "Of the top 200 YouTube channels in our data, 82 linked an X handle in /about; we collected 51 matched creators with both YouTube videos (1,578) and X posts (400; $2 API cost)."
        if LANG == "en" else "Z 200 najaktywniejszych kanałów YT w danych 82 linkowały X; dla 51 twórców zebraliśmy filmy YT (1 578) i posty X (400; koszt API 2 USD).",
        "Cross-platform author medians correlate moderately (Spearman ρ = 0.505) — weaker than same-platform repeatability (0.68–0.70)."
        if LANG == "en" else "Mediany wyświetleń autora korelują umiarkowanie między YT a X (Spearman 0,505) — słabiej niż w tej samej platformie (0,68–0,70).",
        "Author-grouped 5-fold CV (E242): YouTube median helps at posting time (×7.68 → ×5.75), but adds exactly zero once likes + comments arrive (−0.001 MAE)."
        if LANG == "en" else "5-krotna CV po autorach (E242): mediana YT obniża błąd w chwili publikacji (×7,68 → ×5,75), ale po pojawieniu się lajków daje zero zysku (−0,001 MAE).",
    ],
    left=0.6, top=1.52, width=6.15, size=12.4, space=8,
)
add_table(
    s,
    ["X setting (400 posts, author CV)", "Base", "+ YT", "Δ MAE [95% CI]"]
    if LANG == "en" else ["Scenariusz X (400 postów, CV po autorach)", "Baza", "+ YT", "Δ MAE [95% CI]"],
    [
        ("Posting time (no reactions)" if LANG == "en" else "Chwila publikacji (bez reakcji)", dnum("×7.68"), dnum("×5.75"), dnum("−0.125 [−0.25, 0.00]")),
        ("With likes + comments" if LANG == "en" else "Z lajkami i komentarzami", dnum("×3.13"), dnum("×3.13"), dnum("−0.001 [−0.03, +0.03]")),
        ("With likes + comm. + shares" if LANG == "en" else "Z lajkami, kom. i udostępn.", dnum("×3.08"), dnum("×3.08"), dnum("0.000 [−0.03, +0.03]")),
    ],
    left=0.6, top=4.72, width=6.25, height=2.05,
    col_widths=[2.65, 0.85, 0.85, 1.9], font_size=10.2,
    hl_rows={1}, right_cols={1, 2, 3},
)
pic_fit(s, f"brand24_author_panel_{LANG}.png", 7.1, 1.52, 5.63, 5.25, frame=True)
add_footer(s, "Engineering takeaway: once engagement arrives, likes already absorb creator scale; only same-platform author history adds views/like calibration." if LANG == "en" else "Wniosek inżynierski: ogólny rozmiar twórcy przejmują już same lajki na X — ponad reakcje pomaga wyłącznie historia na tej samej platformie.")

# ==============================================================================
# SLIDE 24 — OFF-BRAND MENTION DETECTION VIA LOUVAIN TEXT GRAPH (E224/E234)
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "11 · TEXT GRAPH (LOUVAIN + E5)" if LANG == "en" else "11 · GRAF TEKSTU (LOUVAIN + E5)",
    "Off-brand collisions detected without views via Louvain + e5 (E224/E234)"
    if LANG == "en"
    else "Wykrywanie wzmianek spoza marki grafem Louvain + e5 (E224/E234)",
)
# Left: 4-step method + KPIs
add_labeled_card(
    s, 0.6, 1.5, 5.65, 3.25,
    "4-SIGNAL LOG-LIFT DETECTOR (ZERO VIEWS NEEDED)" if LANG == "en" else "4-SYGNAŁOWY DETEKTOR LOG-LIFT (BEZ WYŚWIETLEŃ)",
    [
        "1. Lexical match: brand string absent in 6.7% of posts (weak alone: AUC 0.53)."
        if LANG == "en" else "1. Detektor leksykalny: brak nazwy marki w 6,7% postów (AUC 0,53).",
        "2. e5 centroid: leave-self-out cosine z-score vs rest of brand (AUC 0.62)."
        if LANG == "en" else "2. Centroid osadzeń e5: z-score odległości od pozostałych postów marki (AUC 0,62).",
        "3. 10-NN e5 & TF-IDF graphs + Louvain communities: negative log-lift of own-brand share among neighbours & community — strongest single signal (AUC 0.74)."
        if LANG == "en" else "3. Grafy 10-NN (e5/TF-IDF) + społeczności Louvain: ujemny log-lift udziału własnej marki wśród sąsiadów i społeczności — najsilniejszy sygnał (AUC 0,74).",
        "4. OOF brand classifier (AUC 0.69); graph + text stack reaches AUC 0.77."
        if LANG == "en" else "4. Klasyfikator marki OOF (AUC 0,69); stos graf + tekst daje AUC 0,77.",
    ],
    accent=BLUE, body_size=11.0,
)
kpi_box(s, 0.6, 4.95, 1.78, 1.8, dnum("64.3%"), "Strict off-brand\n(300 AI labels*)" if LANG == "en" else "Poza marką\n(300 etykiet AI*)", fill=CARD, val_color=WARN_TXT)
kpi_box(s, 2.53, 4.95, 1.78, 1.8, dnum("84.4%"), "Top-10% flagging\nprecision" if LANG == "en" else "Precyzja flag\n(top 10%)", fill=LIME, val_color=INK)
kpi_box(s, 4.47, 4.95, 1.78, 1.8, dnum("15% / 8.5%"), "Brands losing >10%\n/ >25% views" if LANG == "en" else "Marek tracących\n>10% / >25% wyśw.", fill=CARD, val_color=BLUE)

# Right: real anonymized collisions table
add_table(
    s,
    ["Brand (plat.)", "Anonymized collision & Louvain impact"]
    if LANG == "en" else ["Marka (platf.)", "Zanonimizowany mechanizm kolizji i skutek"],
    [
        ("Cricket Wireless", "20+ cricket sport highlight posts; top-5% filter removes 50.7% of brand views." if LANG == "en" else "20+ postów o sporcie (krykiecie); filtr top 5% usuwa 50,7% wyświetleń marki."),
        ("Gap (TT)", "Motocross rider discussing a ramp 'gap' jump; 0 clothing neighbours." if LANG == "en" else "Skok („gap”) między rampami na motocrossie; 0 sąsiadów modowych."),
        ("Mollie (FB)", "Real-estate agency thanking an agent named Mollie (9/10 off-brand)." if LANG == "en" else "Agencja nieruchomości dziękuje agentce o imieniu Mollie (9/10 off-brand)."),
        ("Staples (X)", "AI tool post: 'not workflow staples' (common English noun)." if LANG == "en" else "Wpis o AI: „not workflow staples” (zwykły rzeczownik angielski)."),
        ("Puma / Lenovo", "Fashion hashtag spam (IG) & multi-brand phone-case ad template (YT)." if LANG == "en" else "Spam hashtagowy (IG) i szablon aukcji etui z listą kilkunastu marek (YT)."),
        ("AT&T / Dunkin'", "Stadium events (50% in D10); split string 'Dunkin' vs 'Dunkin'' (−80–98%)." if LANG == "en" else "AT&T Stadium zamiast operatora; rozbita nazwa „Dunkin” i „Dunkin'” (−80–98%)."),
    ],
    left=6.48, top=1.5, width=6.25, height=5.25,
    col_widths=[1.75, 4.5], font_size=10.5,
    hl_rows={1},
)
add_footer(s, "*300 stratified posts audited across 3 blind AI runs (Fleiss κ = 0.811, 88.7% unanimous; human check of 50–100 posts pending in B31). Off-brand posts do not hurt view MAE (0.385 vs 0.398)." if LANG == "en" else "*300 postów ocenionych w 3 przebiegach AI (Fleiss κ = 0,811; czeka kontrola ręczna B31). Posty off-brand nie psują MAE modelu (0,385 vs 0,398), lecz zawyżają sumy marek.")

# ==============================================================================
# SLIDE 25 — OPERATIONAL USES & SMALL-ACCOUNT SPIKES (E185–E188, E235)
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "12 · APPLICATIONS" if LANG == "en" else "12 · ZASTOSOWANIA OPERACYJNE",
    "Operational uses: alerts, brand ranking, EMV & small-account spikes"
    if LANG == "en"
    else "Zastosowania: alerty wybić, ranking marek, EMV i skoki małych kont",
)
pic_fit(s, f"preprint_side_{LANG}.png", 0.6, 1.48, 12.13, 3.35, frame=True)
add_labeled_card(
    s, 0.6, 4.98, 6.95, 1.85,
    "SMALL-ACCOUNT BREAKOUTS WITHOUT VIEWS (E235) & VIRAL CHURN" if LANG == "en" else "SKOKI MAŁYCH KONT BEZ WYŚWIETLEŃ (E235) I WIRALE",
    [
        "• Small accounts (<=1,000 followers) spiking >=30× above normal (TikTok: 23 accounts jumping ~600 → ~185k views) are caught by likes/follower alone at AUC 0.98 (96% recall; YT 0.86; X 0.89)."
        if LANG == "en" else "• Konta <=1 000 obs. skaczące >=30× powyżej normy (TikTok: 23 konta z ok. 600 do ok. 185 tys. wyśw.) wykrywamy z ilorazu lajki/obs. z AUC 0,98 (YT 0,86; X 0,89).",
        "• Early alert from 1st view+reaction read hits 0.82 / 0.86 / 0.71 precision; for single-snapshot top-1% alerts, raw likes beat MAE regression (E104)."
        if LANG == "en" else "• Alert z 1. odczytu daje precyzję 0,82 / 0,86 / 0,71; przy pojedynczym odczycie dla top 1% lepsze są surowe lajki niż regresja MAE (E104).",
    ],
    accent=BLUE, body_size=11.0,
)
add_table(
    s,
    ["Finance May '26 (TT)", "True", "Est."] if LANG == "en" else ["Finanse V 2026 (TT)", "Prawda", "Model"],
    [
        ("Travelers", "1", "1"),
        ("U.S. Bank", "2", "3"),
        ("Wells Fargo", "3", "2"),
        ("Capital One", "4", "5"),
        ("Barclays", "5", "4"),
        ("Guardian Life", "6", "6"),
    ],
    left=7.78, top=4.98, width=4.95, height=1.85,
    col_widths=[2.75, 1.1, 1.1], font_size=9.5,
    hl_rows={1, 6}, right_cols={1, 2},
)
add_footer(s, "EMV within ±50% of truth: 61% (TT) / 57% (YT) / 47% (X) vs just 2% for Brand24's rule on X. Industry-month Kendall τ: 0.73 / 0.70 / 0.60." if LANG == "en" else "EMV w ±50% prawdy: 61% (TT) / 57% (YT) / 47% (X) wobec 2% dla reguły Brand24 na X. Ranking branża–miesiąc Kendall: 0,73 / 0,70 / 0,60.")

# ==============================================================================
# SLIDE 26 — NON-ENGLISH / POLISH CHECK & MONTHLY BRAND TOTALS (E243)
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "12 · LANGUAGE & MONTHLY TOTALS" if LANG == "en" else "12 · JĘZYK POLSKI I SUMY MIESIĘCZNE",
    "Polish transfer bias & calibrated monthly brand view totals (E243)"
    if LANG == "en"
    else "Kontrola języka polskiego (nie-EN) i miesięczne sumy marek (E243)",
)
add_table(
    s,
    ["Single-post error by language", "EN", "Non-EN", "Polish (n)"]
    if LANG == "en" else ["Błąd (pojedynczy post wg języka)", "EN", "Nie-EN", "Polski (n)"],
    [
        ("TikTok (in-platform)", dnum("×1.87"), dnum("×2.00"), "—"),
        ("YouTube (in-platform)", dnum("×2.88"), dnum("×3.52"), dnum("×3.76 (29)")),
        ("X (in-platform)", dnum("×3.04"), dnum("×2.63"), "—"),
        ("Facebook (EN-heavy transfer)", dnum("×2.22"), dnum("×3.47"), dnum("×4.41 (43)")),
        ("Instagram (EN-heavy transfer)", dnum("×2.60"), dnum("×2.96"), dnum("×2.84 (71)")),
    ],
    left=0.6, top=1.55, width=6.1, height=3.15,
    col_widths=[2.7, 0.95, 1.05, 1.4], font_size=10.8,
    warn_cells={(4, 3), (5, 3)}, right_cols={1, 2, 3},
)
add_table(
    s,
    ["Monthly totals (>=5 posts)", "Error", "W/in ×2", "80% cov."]
    if LANG == "en" else ["Sumy miesięczne (>=5 postów)", "Błąd", "W gr. ×2", "Pokr. 80%"],
    [
        ("TikTok (392 brand-mo.)" if LANG == "en" else "TikTok (392 marko-m.)", dnum("×1.68"), "76%", "79%"),
        ("YouTube (324 brand-mo.)" if LANG == "en" else "YouTube (324 marko-m.)", dnum("×2.07"), "63%", "82%"),
        ("X — our calibrated model (232)" if LANG == "en" else "X — nasz model (232)", dnum("×2.35"), "50%", "78%"),
        ("X — Brand24 reach column" if LANG == "en" else "X — zasięg Brand24", dnum("×10.39"), "7%", "—"),
    ],
    left=6.93, top=1.55, width=5.8, height=3.15,
    col_widths=[2.65, 1.05, 1.05, 1.05], font_size=10.8,
    hl_rows={3}, warn_cells={(4, 1), (4, 2)}, right_cols={1, 2, 3},
)
add_labeled_card(
    s, 0.6, 4.95, 6.1, 1.85,
    "LANGUAGE FINDING (B26)" if LANG == "en" else "WNIOSEK JĘZYKOWY (B26)",
    [
        "Polish is the #2 language in the export (606 posts). Because our source training data is 97% English, transfer systematically underestimates Polish FB (bias +0.56 log10, ×3.6) and IG (+0.42, ×2.6) → local markets need separate level calibration."
        if LANG == "en" else "Polski jest 2. językiem w eksporcie (606 postów). Trening złożony w 97% z EN zaniża polskie posty FB (bias +0,56) i IG (+0,42) — rynki lokalne wymagają osobnej kalibracji poziomu.",
    ],
    accent=WARN_TXT, body_size=11.2,
)
add_labeled_card(
    s, 6.93, 4.95, 5.8, 1.85,
    "MONTHLY REPORTING FINDING (B25)" if LANG == "en" else "WNIOSEK DLA RAPORTÓW MIESIĘCZNYCH (B25)",
    [
        "Aggregating >=5 posts shrinks error well below single-post levels (×1.68–×2.35) and keeps honest 80% conformal intervals (78–82%). On X, Brand24 hits within ×2 on only 6.9% of brand-months (median ×11.4 high)."
        if LANG == "en" else "Sumowanie >=5 postów zmniejsza błąd (×1,68–×2,35) z uczciwym pokryciem 80% (78–82%). Kolumna Brand24 na X trafia w granice ×2 tylko dla 6,9% marko-miesięcy.",
    ],
    fill=LIME, border=INK, accent=INK, body_size=11.2,
)
add_footer(s, "On Facebook overall brand totals (19 brands), one-parameter calibration gives ×2.0 error and Kendall τ = 0.80; IG (11 brands) is too small to calibrate." if LANG == "en" else "Na Facebooku łącznie (19 marek) kalibracja daje błąd ×2,0 i Kendall 0,80; Instagram (11 marek) ma za mało marek do kalibracji sum.")

# ==============================================================================
# SLIDE 27 — LIMITATIONS & NEXT STEPS
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "13 · LIMITATIONS" if LANG == "en" else "13 · OGRANICZENIA I DALSZE KROKI",
    "Honest limits of the evidence & what remains to verify next"
    if LANG == "en"
    else "Uczciwe ograniczenia wyników i co warto zweryfikować dalej",
)
add_labeled_card(
    s, 0.6, 1.55, 6.55, 5.2,
    "LIMITATIONS (NO OVERCLAIMING)" if LANG == "en" else "OGRANICZENIA (BEZ KOLORYZOWANIA)",
    [
        "• Video/reels only on FB & IG: ordinary text/photo posts expose no public view counter anywhere."
        if LANG == "en" else "• Tylko filmy i rolki na FB/IG: zwykłe posty tekstowe i zdjęcia nie mają publicznego licznika.",
        "• Small brand counts: 20 FB brands & 11 IG brands (top 3 brands = 39–44% of posts; without them error rises to ×2.89 / ×2.96)."
        if LANG == "en" else "• Mało marek: 20 na FB i 11 na IG (3 największe to 39–44% postów; bez nich błąd rośnie do ×2,89 / ×2,96).",
        "• Unverified own reads & removals: 14% FB videos and 27% IG reels were deleted; read age differs (23d export vs 310–334d FB/IG, though 137d fresh X+YT confirms ×2.44 / ×2.41)."
        if LANG == "en" else "• Własny odczyt i usunięte posty (14% FB, 27% IG); różny wiek odczytu (23 vs 310–334 dni, choć świeże X+YT 137 dni daje ×2,44 / ×2,41).",
        "• Views != unique reach; >1M-follower FB pages (70 videos) under-cover 90% CQR (80–84%)."
        if LANG == "en" else "• Wyświetlenia != unikalny zasięg; strony FB >1M obserwujących (70 filmów) nie kalibrują pasma 90%.",
        "• AI labels (64.3% off-brand, mention types; κ = 0.71–0.81) still await human audit of 50–100 posts."
        if LANG == "en" else "• Etykiety AI (64,3% poza marką, typy wzmianek; κ = 0,71–0,81) czekają na ludzką weryfikację 50–100 postów.",
        "• Observational sample (85% Apr–Aug 2026, 85% EN): correlations, not causal effects."
        if LANG == "en" else "• Próba obserwacyjna (85% IV–VIII 2026, 85% EN): korelacja, nie wnioskowanie przyczynowe.",
    ],
    fill=CARD, border=INK, accent=WARN_TXT, body_size=11.3,
)
add_labeled_card(
    s, 7.4, 1.55, 5.33, 5.2,
    "WHAT TO VERIFY NEXT" if LANG == "en" else "CO WARTO ZROBIĆ DALEJ",
    [
        "1. Independent verification of FB & IG view counts (e.g. against consented brand Creator Studio / Insights exports)."
        if LANG == "en" else "1. Niezależna weryfikacja wyświetleń FB/IG (np. wobec danych z Creator Studio / Insights za zgodą marek).",
        "2. Expand brand coverage on FB & IG beyond 20 and 11 brands, especially for non-English / Polish cohorts."
        if LANG == "en" else "2. Rozszerzenie próby marek na FB i IG, szczególnie dla języków nieanglojęzycznych (w tym PL).",
        "3. Measure non-video formats (photos, carousels, link posts) where public counters do not exist."
        if LANG == "en" else "3. Zbadanie zwykłych postów (zdjęć/karuzel), gdzie brak publicznego licznika.",
        "4. Complete human verification (50–100 posts) for off-brand Louvain graph precision and mention-type labels."
        if LANG == "en" else "4. Ludzka kontrola 50–100 postów dla grafu Louvain (off-brand) i typów wzmianek.",
        "5. Test transfer to other text/social platforms (Reddit, LinkedIn) alongside the Stack Exchange boundary."
        if LANG == "en" else "5. Test przeniesienia na kolejne platformy (Reddit, LinkedIn).",
    ],
    fill=BLUE_TINT, border=BLUE, accent=BLUE, body_size=11.5,
)
add_footer(s, "Reproducibility: all scripts in src/, saved JSON metrics in data/processed/, 238 experiment cards in agent/vault/. AI tools disclosed." if LANG == "en" else "Odtwarzalność: wszystkie skrypty w src/, wyniki JSON w data/processed/, 238 kart w agent/vault/. Jawne użycie narzędzi AI.")

# ==============================================================================
# SLIDE 28 — KEY CONCLUSIONS
# ==============================================================================
s = prs.slides.add_slide(BLANK)
add_header(
    s,
    "14 · CONCLUSIONS" if LANG == "en" else "14 · WNIOSKI KOŃCOWE",
    "Four verified conclusions from 238 experiments on Brand24 data"
    if LANG == "en"
    else "Cztery zweryfikowane wnioski z 238 eksperymentów na danych Brand24",
)
conclusions = (
    [
        ("01", "Zero-shot transfer works for FB & IG video/reels — with a simple linear model",
         "A 2-feature ridge (likes + comments) trained only on X + YouTube reaches ×2.43 on 402 FB videos and ×2.72 on 642 IG reels (×2.41 with fresh X+YT source), vs ×8.6 / ×8.2 for fair non-zero Brand24 reach."),
        ("02", "Data freshness and clean nulls matter far more than model architecture",
         "All 12 nonlinear model families and 20+ extra feature sources converge within ×1.04 of CatBoost. Meanwhile, reading fresh reactions cuts FB error ×6.77 → ×2.43 and closes the YouTube/X transfer gap."),
        ("03", "Uncertainty can be calibrated honestly — and scope has clear boundaries",
         "CQR fixes 90% coverage from 74% to 87–91% (and 78–82% on monthly brand totals >=5 posts). Transfer breaks on Q&A (Stack Exchange), underestimates Polish/non-EN posts without calibration, and stays unverified on non-video FB/IG."),
        ("04", "Same-platform author history & text graphs unlock practical side value",
         "Same-platform author history adds +0.10–0.16 MAE (cross-platform YT↔X adds 0 once likes arrive). Likes/follower flags ≥30× small-account spikes at AUC 0.98, and Louvain + e5 graphs flag off-brand collisions at 84% top-10% precision."),
    ]
    if LANG == "en"
    else [
        ("01", "Przeniesienie bez etykiet działa dla filmów FB i rolek IG — wystarcza prosty ridge",
         "Regresja ridge na lajkach i komentarzach uczona wyłącznie na X + YT daje ×2,43 na 402 filmach FB i ×2,72 na 642 rolkach IG (×2,41 ze świeżym źródłem X+YT), wobec ×8,6 / ×8,2 dla niezerowego zasięgu Brand24."),
        ("02", "Świeżość odczytu i czyste braki danych dają znacznie więcej niż złożoność modelu",
         "Wszystkie 12 rodzin modeli i 20+ źródeł cech zbiega w granicach ×1,04 od CatBoost. Natomiast świeży odczyt reakcji zbija błąd FB z ×6,77 do ×2,43 i niemal zamyka lukę transferu na YouTube i X."),
        ("03", "Niepewność można uczciwie kalibrować — przy wyraźnie zakreślonych granicach",
         "CQR naprawia pokrycie 90% z 74% do 87–91% (i 78–82% na miesięcznych sumach marek >=5 postów). Transfer zawodzi na Q&A (Stack Exchange), zaniża polskie posty bez kalibracji i nie obejmuje zdjęć/tekstu na FB i IG."),
        ("04", "Historia autora na tej samej platformie i graf tekstu dają realną wartość poboczną",
         "Historia autora na tej samej platformie daje +0,10–0,16 MAE (panel YT↔X daje 0 po pojawieniu się lajków). Lajki/obs. wykrywają skoki małych kont (AUC 0,98), a graf Louvain + e5 flaguje kolizje marek (84% precyzji w top 10%)."),
    ]
)
for idx, (num, heading, body) in enumerate(conclusions):
    y0 = 1.52 + idx * 1.32
    badge = add_card(s, 0.6, y0, 0.72, 1.12, fill=BLUE if idx == 0 else INK, border=None)
    bp = badge.text_frame.paragraphs[0]; badge.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp.alignment = PP_ALIGN.CENTER; bp.text = num
    bp.font.name = FONT; bp.font.size = Pt(20); bp.font.bold = True; bp.font.color.rgb = LIME

    card = add_card(s, 1.42, y0, 11.31, 1.12, fill=LIME if idx == 0 else CARD, border=INK if idx == 0 else LINE, bw=1.0)
    tf = card.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p1 = tf.paragraphs[0]; p1.alignment = PP_ALIGN.LEFT; p1.text = "  " + heading
    p1.font.name = FONT; p1.font.size = Pt(13.2); p1.font.bold = True; p1.font.color.rgb = INK
    p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.LEFT; p2.text = "  " + body
    p2.font.name = FONT; p2.font.size = Pt(11.0); p2.font.color.rgb = INK2 if idx > 0 else INK; p2.space_before = Pt(3)

add_footer(s, "Malwina Juchiewicz · Jędrzej Kocięcki · Mikołaj Olesiński · Wrocław University of Science and Technology (AMC 2026)" if LANG == "en" else "Malwina Juchiewicz · Jędrzej Kocięcki · Mikołaj Olesiński · Politechnika Wrocławska (AMC 2026)")

out = HERE / f"full_presentation_{LANG}.pptx"
prs.save(out)
print(f"saved {out} ({len(prs.slides)} slides)")
