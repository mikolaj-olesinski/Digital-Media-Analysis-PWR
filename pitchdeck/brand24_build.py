"""Brand24 meeting deck (7 slides, PL/EN) from the committed figures and numbers.
Run: python pitchdeck/brand24_build.py [pl|en]"""
import sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

HERE = Path(__file__).parent
FIG = HERE.parent / "figures"
LANG = sys.argv[1] if len(sys.argv) > 1 else "en"

S = {
 "en": {
  "title": "What the Brand24 export can and cannot tell about reach",
  "sub": "Same-moment re-read of 2,500 posts per platform · 10 November 2026",
  "s2": "What we can measure",
  "s2b": ["2,500 mentions per platform in the export",
          "Views read in one request: YouTube 2,297, X 2,013",
          "Facebook 402 (only video posts expose views)",
          "Instagram 694 from a logged-in sample",
          "TikTok 426 of 500 read; the rest waits for the terms decision"],
  "s3": "Their export vs our reads",
  "s3b": ["X: export is 2.00x lower than the paid API; rankings still 0.905",
          "YouTube: of 20 export zeros, 10 have positive likes, 6 are true zeros, 4 unknown",
          "A silent 0 in the export is not a zero - it is missing data"],
  "s4": "Fresh reactions change the answer",
  "s4b": ["Facebook with export reactions: rule error 0.93 (x4.1)",
          "Facebook with fresh reactions: model MAE 0.385",
          "Read views and reactions together, in one request"],
  "s5": "Author history transfers across platforms - weaker",
  "s5b": ["51 authors with views on YouTube and X (1,578 + 400 posts)",
          "Author-level correlation 0.505 across platforms",
          "Same platform: 0.68-0.70 - a real but weaker prior"],
  "s6": "Bad posts: most 'brand mentions' are not about the brand",
  "s6b": ["221 of 300 labelled posts are not about the brand (74% of the sample; design-weighted 64%)",
          "Flagging score AUC 0.677; human check of 50-100 labels pending",
          "Usable to clean the reach statistics, not to accuse individual authors"],
  "s7": "Virality: half the top 1% changes with a fresh read",
  "s7b": ["YouTube: 11 of 22 fresh top-1% posts are also in the export top 1%",
          "X: 9 of 15; stale counts misplace the viral list",
          "Asks: read views with reactions; keep missing as missing; keep author history; YouTube Data API key"],
  "s8": "How the numbers were produced",
  "s8b": ["One request per post: views, likes, comments from the same moment",
          "Public pages only; no login except the IG sample and the TikTok 500-post pilot",
          "Paid X API used only to validate the free read (50 posts, $0.25); author panel $2.00",
          "Rank checks: Spearman and top-1% overlap; no model is fitted in this deck"],
 },
 "pl": {
  "title": "Co eksport Brand24 mówi, a czego nie mówi o zasięgu",
  "sub": "Odczyt w tym samym momencie, 2 500 postów na platformę · 10 listopada 2026",
  "s2": "Co jesteśmy w stanie zmierzyć",
  "s2b": ["2 500 wzmianek na platformę w eksporcie",
          "Wyświetlenia w jednym żądaniu: YouTube 2 297, X 2 013",
          "Facebook 402 (tylko filmy pokazują wyświetlenia)",
          "Instagram 694 z zalogowanej próbki",
          "TikTok 426 z 500; reszta czeka na decyzję o regulaminie"],
  "s3": "Ich eksport vs nasze odczyty",
  "s3b": ["X: eksport jest 2,00x niższy niż płatne API; rangi 0,905",
          "YouTube: z 20 zer w eksporcie 10 ma dodatnie lajki, 6 to prawdziwe zera, 4 nieznane",
          "Ciche 0 w eksporcie to nie zero - to brak danych"],
  "s4": "Świeże reakcje zmieniają odpowiedź",
  "s4b": ["Facebook na reakcjach z eksportu: błąd reguły 0,93 (x4,1)",
          "Facebook na świeżych reakcjach: MAE modelu 0,385",
          "Czytać wyświetlenia i reakcje razem, w jednym żądaniu"],
  "s5": "Historia autora przenosi się między platformami - słabiej",
  "s5b": ["51 autorów z wyświetleniami na YouTube i X (1 578 + 400 postów)",
          "Korelacja na poziomie autora 0,505 między platformami",
          "Ta sama platforma: 0,68-0,70 - realny, ale słabszy prior"],
  "s6": "Złe posty: większość 'wzmianek' nie jest o marce",
  "s6b": ["221 z 300 oznaczonych postów nie jest o marce (74% próbki; ważone 64%)",
          "Score flagujący AUC 0,677; czeka ręczna kontrola 50-100 etykiet",
          "Do czyszczenia statystyk zasięgu, nie do oskarżania autorów"],
  "s7": "Viral: połowa top 1% zmienia się przy świeżym odczycie",
  "s7b": ["YouTube: 11 z 22 świeżych postów top 1% jest też w top 1% eksportu",
          "X: 9 z 15; stare liczniki mylą listę viral",
          "Prośby: czytać wyświetlenia z reakcjami; brak = brak; historia autora; klucz YouTube Data API"],
  "s8": "Jak powstały te liczby",
  "s8b": ["Jedno żądanie na post: wyświetlenia, lajki, komentarze z tego samego momentu",
          "Tylko publiczne strony; bez loginu poza próbką IG i pilotem 500 postów TikToka",
          "Płatne API X tylko do walidacji darmowego odczytu (50 postów, 0,25 USD); panel autorów 2,00 USD",
          "Kontrole rang: Spearman i nakładka top 1%; w tym decku nie ma dopasowywania modelu"],
 },
}[LANG]

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]

def add_title(slide, text, sub=None):
    tb = slide.shapes.add_textbox(Inches(.6), Inches(.35), Inches(12.1), Inches(.9))
    p = tb.text_frame.paragraphs[0]; p.text = text; p.font.size = Pt(30); p.font.bold = True
    if sub:
        p2 = tb.text_frame.add_paragraph(); p2.text = sub; p2.font.size = Pt(14); p2.font.color.rgb = RGBColor(0x5E,0x58,0x78)

def add_bullets(slide, items, top=1.5, left=.7, width=5.6):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(4.6))
    tf = tb.text_frame; tf.word_wrap = True
    for i, t in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = "• " + t; p.font.size = Pt(17); p.space_after = Pt(10)

def cover():
    s = prs.slides.add_slide(BLANK)
    tb = s.shapes.add_textbox(Inches(.8), Inches(2.2), Inches(11.7), Inches(1.6))
    p = tb.text_frame.paragraphs[0]; p.text = S["title"]; p.font.size = Pt(40); p.font.bold = True
    p2 = tb.text_frame.add_paragraph(); p2.text = S["sub"]; p2.font.size = Pt(18); p2.font.color.rgb = RGBColor(0x5E,0x58,0x78)

def pic(slide, name, left, top, width):
    slide.shapes.add_picture(str(FIG / name), Inches(left), Inches(top), width=Inches(width))

cover()
s = prs.slides.add_slide(BLANK); add_title(s, S["s2"]); add_bullets(s, S["s2b"], width=5.3); pic(s, f"brand24_coverage_{LANG}.png", 6.1, 1.6, 6.2)
s = prs.slides.add_slide(BLANK); add_title(s, S["s3"]); add_bullets(s, S["s3b"], width=5.2)
pic(s, f"brand24_x_export_vs_read_{LANG}.png", 5.7, 1.2, 3.4); pic(s, f"brand24_yt_zero_likes_{LANG}.png", 9.3, 1.2, 3.4)
s = prs.slides.add_slide(BLANK); add_title(s, S["s4"]); add_bullets(s, S["s4b"], width=6.5, top=1.8)
tb = s.shapes.add_textbox(Inches(7.4), Inches(1.9), Inches(5.2), Inches(2.4))
tf = tb.text_frame; p = tf.paragraphs[0]; p.text = "0.93  →  0.385"; p.font.size = Pt(48); p.font.bold = True
p2 = tf.add_paragraph(); p2.text = "MAE on Facebook"; p2.font.size = Pt(16)
s = prs.slides.add_slide(BLANK); add_title(s, S["s5"]); add_bullets(s, S["s5b"], width=5.4); pic(s, f"brand24_author_panel_{LANG}.png", 6.2, 1.2, 4.8)
s = prs.slides.add_slide(BLANK); add_title(s, S["s6"]); add_bullets(s, S["s6b"], width=5.6)
rows = [("Conagra Brands","TikTok"),("Bank of America","TikTok"),("Dodge","X"),("Budget","YouTube"),("Gallagher","X"),
        ("Vizio","TikTok"),("HBO Max","YouTube"),("IHOP","TikTok"),("Burlington","X"),("Acer","YouTube")]
tbl = s.shapes.add_table(len(rows)+1, 2, Inches(6.6), Inches(1.2), Inches(5.6), Inches(4.4)).table
tbl.cell(0,0).text = "brand"; tbl.cell(0,1).text = "platform"
for i,(b,p) in enumerate(rows,1):
    tbl.cell(i,0).text = b; tbl.cell(i,1).text = p
s = prs.slides.add_slide(BLANK); add_title(s, S["s7"]); add_bullets(s, S["s7b"], width=8.5, top=1.7)
s = prs.slides.add_slide(BLANK); add_title(s, S["s8"]); add_bullets(s, S["s8b"], width=10.5, top=1.7)

NOTES = {
 "en": [
  "Frame: we asked what Brand24 can trust in its own export; every slide is a comparison against a fresh public read.",
  "Coverage: FB only shows views on videos; IG needed a logged-in sample; TikTok is a 500-post pilot.",
  "The export is not wrong at random: it is stale. The paid API and FxTwitter agree, the export does not.",
  "With the export's reactions the Facebook rule is x4.1 off; fresh reactions bring the model to 0.385 MAE.",
  "The panel is creator-centric: 51 YouTube creators who link X. The 0.505 correlation is the cross-platform prior.",
  "Off-brand examples are real posts containing the brand string but not about the brand; labels are AI until human-checked.",
  "Stale counts reorder the viral list; do not use the export to rank the top 1%.",
  "Methods and costs; we can reproduce every number from the scripts and the local files.",
 ],
 "pl": [
  "Rama: pytamy, czemu w eksporcie Brand24 można ufać; każdy slajd to porównanie ze świeżym publicznym odczytem.",
  "Pokrycie: FB pokazuje wyświetlenia tylko dla filmów; IG wymagał zalogowanej próbki; TikTok to pilot 500 postów.",
  "Eksport nie jest losowo błędny: jest nieaktualny. Płatne API i FxTwitter się zgadzają, eksport nie.",
  "Na reakcjach z eksportu reguła FB myli się x4,1; świeże reakcje dają model 0,385 MAE.",
  "Panel jest twórczy: 51 twórców YouTube linkujących X. Korelacja 0,505 to prior między platformami.",
  "Przykłady złych postów są prawdziwe (nazwa marki jest, ale post nie jest o marce); etykiety są AI do czasu kontroli.",
  "Stare liczniki przestawiają listę viral; nie używajcie eksportu do rankingu top 1%.",
  "Metody i koszty; każdą liczbę można odtworzyć skryptami i lokalnymi plikami.",
 ],
}[LANG]
for sl, note in zip(prs.slides, NOTES):
    sl.notes_slide.notes_text_frame.text = note

out = HERE / f"brand24_meeting_{LANG}.pptx"
prs.save(out); print("saved", out, "slides", len(prs.slides))
