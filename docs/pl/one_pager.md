# One-pager dla Brand24

**Pytanie.** Czy widoczność (wyświetlenia) posta da się oszacować lepiej niż regułą — także na Facebooku i Instagramie,
gdzie wyświetlenia są ukryte — i z jaką niepewnością? *(Stan: 2026-12-16.)*

## Co zrobiliśmy

- 12 500 wzmianek Brand24 (po 2 500 z TikToka, YouTube, X, Facebooka, Instagrama); wyświetlenia na TikToku, YouTube i X
  służą jako dane odniesienia, walidowane na ścisłych foldach (bez wspólnych marek, autorów i skopiowanych tekstów).
- Odczyty z tej samej chwili zebrane samodzielnie wyłącznie do oceny: **402 filmy z Facebooka** (20 marek), **642 rolki z
  Instagrama** (11 marek) oraz ponowne odczyty **2 297 YouTube**, **2 013 X** i **426 TikTok** (E204/E233).
- Modele: CatBoost wewnątrz platformy (8 pól + flagi braków) oraz prosta regresja ridge na `log(1+lajki) + log(1+komentarze)`
  poza platformą (uczona wyłącznie na X + YouTube), ze skalibrowanymi przedziałami 50% i 90% CQR.

## Wyniki (uczciwe porównanie: niezerowy zasięg Brand24 `reach > 0` vs nasz model)

| platforma | scenariusz | nasze MAE | typowy błąd | w granicach ×2 | Brand24 (`reach > 0`) | Brand24 `reach = 0` |
|---|---|---:|---:|---:|---|---:|
| TikTok (2 491) | ta sama platforma | 0,273 | **×1,87** | 67% | dokładna (to wyświetlenia) | 0% |
| YouTube (2 441) | ta sama platforma | 0,462 | **×2,90** | 43% | dokładna (to wyświetlenia) | 2% |
| X (1 803) | ta sama platforma | 0,482 | **×3,03** | 40% | **×12,1** (×9,3 za wysoko) | 9% |
| Facebook (402 filmy) | poza platformą (0 FB w treningu) | 0,385 | **×2,43** | 53% | **×8,6** (×4,1 za wysoko) | 11% |
| Instagram (642 rolki) | poza platformą (0 IG w treningu) | 0,435 | **×2,72** *(×2,41 świeże źródło)* | 40% | **×8,2** (×7,2 za nisko) | **38%** |

- **Świeżość danych daje więcej niż złożony model:** na Facebooku nasz model na starych reakcjach z eksportu Brand24 ma
  MAE `0,831 (×6,8)`, a na świeżych reakcjach z tej samej chwili `0,385 (×2,43)` (E177/E241).
- **Miesięczne sumy marek (`>= 5` postów, E243):** skalibrowane sumy na X dają `×2,35` (50% w granicach ×2, pokrycie
  przedziału 80%: 78%) wobec `×10,39` dla kolumny Brand24 (tylko 7% w granicach ×2).

## Dodatkowe znaleziska istotne dla Brand24

- **Jakość eksportu (E233/E204):** połowa zer w `likes = 0` na YouTube to fałszywe zera (10/20 ma dodatnie lajki na stronie);
  wyświetlenia X w eksporcie są ×2,0 niższe niż świeży odczyt, przez co **połowa listy top 1% wirali się zmienia** (11/22 YT, 9/15 X).
- **Wzmianki spoza marki grafem tekstu (E224/E234):** 6,7% wzmianek w ogóle nie zawiera nazwy marki; ok. 64% nie przechodzi
  ścisłej definicji „marka jest tematem posta” (etykiety AI, czeka weryfikacja ręczna); top 10% flag z grafu + tekstu ma
  84% precyzji (Cricket Wireless traci 50,7% wyświetleń po odfiltrowaniu top 5%).
- **Skoki małych kont bez wyświetleń (E235):** lajki na obserwującego wykrywają skoki ≥30× ponad normę konta (AUC 0,98 na
  TikToku; 23 małe konta ze zwykłymi ~600 wyśw. skaczące do ~185 tys.).
- **Panel 51 autorów YouTube ↔ X (E240/E242):** korelacja median `ρ = 0,505` zmniejsza błąd w chwili publikacji
  (`×7,68 → ×5,75`), ale gdy są reakcje daje **zero zysku** (`−0,001` MAE). Prawdziwą dźwignią jest historia autora
  wewnątrz tej samej platformy (`+0,10–0,16` MAE, E68/E119).
- **Przesunięcie językowe (E243):** anglojęzyczny zbiór treningowy zaniża polskie/nieangielskie posty na FB i IG o ×2,1–3,6.

## Co rekomendujemy

1. **Czytać wyświetlenia i reakcje w jednym żądaniu** — największy pojedynczy zysk dokładności na FB/IG i listach viral.
2. **Nie wpisywać cichego `0` za brak danych** — odróżniać `null` od prawdziwego zera.
3. **Raportować skalibrowane przedziały (50% i 90% CQR)** i kalibrować osobno rynki nieanglojęzyczne (m.in. PL).
4. **Trzymać historię wyświetleń autora w ramach tej samej platformy**; do alertów top 1% zostawić prosty ranking lajków.
5. **Flagować klastry wzmianek spoza marki** (graf tekstu / kolizje nazw) przed sumowaniem zasięgu marki.

## Ograniczenia

- Zwykłe posty (nie wideo/rolki) na FB i IG nie mają publicznego licznika; wyniki dotyczą filmów i rolek (20 marek FB, 11 IG).
- Strony FB >1M obserwujących (70 postów) nie mają skalibrowanego pasma 90%; unikalny zasięg (osoby) nie jest publiczny.
- Odsetek wzmianek spoza marki opiera się na etykietach AI do czasu ludzkiej kontroli 50–100 postów (B31).

Raport interaktywny: `docs/brand24_interactive_report.html` · Plakat: `poster/poster_pl.pdf` · Szczegóły: `docs/pl/experiments.md`.
