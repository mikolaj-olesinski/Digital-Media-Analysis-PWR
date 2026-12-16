# Projekt w dziesięciu zdaniach

Wewnętrzne podsumowanie dla nowej osoby, nie tekst preprintu. Finalny tekst zespół pisze własnymi słowami. (Stan: 2026-12-16.)

1. Brand24 szacuje zasięg posta regułą z reakcji i obserwujących; projekt pyta, czy **wyświetlenia** da się oszacować
   lepiej — także na platformach ukrywających licznik — i z jaką niepewnością.
2. TikTok i YouTube pokazują wyświetlenia (zasięg Brand24 jest im równy), X pokazuje je w 75% eksportu, a Facebook i
   Instagram nie mają ich w eksporcie — dlatego odczytaliśmy samodzielnie wyświetlenia i reakcje z tej samej chwili dla
   **402 filmów z Facebooka** (20 marek) i **642 rolek z Instagrama** (11 marek) wyłącznie do oceny.
3. Próbka to 12 500 wzmianek Brand24, 348 marek, 85% angielskich i 85% z kwietnia–sierpnia 2026, więc wyniki opisują tę
   próbkę wzmianek, a nie całe media społecznościowe.
4. Na niezerowych estymatach Brand24 (`reach > 0`) reguła z eksportu myli się o **×12,1 na X** (mediana ×9,3 za wysoko),
   **×8,6 na Facebooku** (mediana ×4,1 za wysoko + 11% zer) i **×8,2 na Instagramie** (mediana ×7,2 za nisko + 38% zer;
   z zerami przyciętymi do 1: ×13,1 FB / ×26,4 IG; E241).
5. Wewnątrz platformy CatBoost (obserwujący, lajki, komentarze, udostępnienia, flagi braków; ścisły podział marka+autor+tekst)
   osiąga MAE **0,273 / 0,462 / 0,482** (typowy błąd **×1,87 / ×2,90 / ×3,03** dla TikToka / YouTube / X; E222/E237).
6. Poza platformą (zero wyświetleń z celu w treningu) regresja ridge na lajkach i komentarzach uczona tylko na X + YouTube
   osiąga **×2,43** na Facebooku (tyle co ridge uczony na samym FB: ×2,42) i **×2,72** na Instagramie (**×2,41** po
   uczeniu na świeżo odczytanych X + YouTube, E210/E238) — pod warunkiem, że reakcje pochodzą z tej samej chwili.
7. Przedziały CQR przywracają uczciwe pokrycie: pasmo 90% trafia w **87–91%** postów w platformie (i 90–93% w kolejnych
   miesiącach), a pasmo 50% („prawdopodobne”) ma szerokość ×2,8–7,6 (E118/E137/E142).
8. Co nie pomaga: tekst, etykiety AI, cechy grafowe (GraphSAGE, metapath2vec), dane z Wikipedii/Wikidata ani linkowanie
   autorów między platformami, gdy są już reakcje (E242); główną dźwignią jest historia autora na tej samej platformie
   (+0,10–0,16 MAE, E68/E119), a mediana autora z YouTube (panel 51 autorów YT/X, ρ = 0,505, E240) pomaga tylko przed reakcjami.
9. Wnioski o jakości danych dla Brand24: połowa `likes = 0` na YouTube to fałszywe zera (10/20, E233), wyświetlenia X w
   eksporcie są ×2,0 niższe niż świeży odczyt (co zmienia połowę listy top 1% wirali), polskie/nieangielskie posty FB/IG
   są zaniżane ×2,1–3,6 przez anglojęzyczny trening (E243), a ok. 64% wzmianek przy ścisłej definicji nie dotyczy marki
   (6,7% nie zawiera nawet jej nazwy; etykiety AI czekają na kontrolę człowieka, E224).
10. Granice zakresu: zwykłe posty (nie wideo/rolki) na FB i IG nie mają publicznych wyświetleń, pasmo FB >1M obserwujących
    nie jest skalibrowane (70 postów), a model służy do poziomów i przedziałów — nie do alertów top 1% ani wniosków przyczynowych.

Skąd liczby: `docs/pl/evidence_map.md` i `docs/pl/experiments.md`; metoda: `docs/pl/model_card.md`.
