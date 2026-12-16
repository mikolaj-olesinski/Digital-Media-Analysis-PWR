# The project in ten sentences

Internal summary for a newcomer, not preprint text. The team writes the final text in its own words. (Updated 2026-12-16.)

1. Brand24 estimates the reach of a post via a rule on reactions and followers; the project asks whether post **views**
   can be estimated better, across platforms with hidden views, and with what uncertainty.
2. TikTok and YouTube publish views (Brand24's reach equals views there), X publishes them for 75% of export posts, and
   Facebook and Instagram have no views in the export — so we collected same-moment views and reactions on **402 Facebook
   videos** (20 brands) and **642 Instagram reels** (11 brands) strictly for evaluation.
3. The sample is 12,500 Brand24 mentions, 348 brands, 85% English and 85% from April–August 2026, so the results describe
   this mention sample rather than all social media.
4. On non-zero Brand24 estimates (`reach > 0`), the export rule is off by **×12.1 on X** (median ×9.3 too high), **×8.6 on
   Facebook** (median ×4.1 too high, plus 11% zeros) and **×8.2 on Instagram** (median ×7.2 too low, plus 38% zeros;
   with zeros clipped to 1: ×13.1 FB / ×26.4 IG; E241).
5. In-platform CatBoost (followers, likes, comments, shares, missingness flags; strict brand+author+text folds) reaches
   MAE **0.273 / 0.462 / 0.482** (typical error **×1.87 / ×2.90 / ×3.03** on TikTok / YouTube / X; E222/E237).
6. Out of platform (zero target views in training), ridge regression on likes and comments trained only on X + YouTube
   reaches **×2.43** on Facebook (matching FB's own ridge, ×2.42) and **×2.72** on Instagram (**×2.41** with same-moment
   re-read source data, E210/E238), provided reactions are read at the same moment as views.
7. CQR intervals restore honest coverage: 90% bands cover **87–91%** in-platform (and 89–93% across future months), while
   a 50% "likely" band is ×2.8–7.6 wide (E118/E137/E142).
8. What does not help: text, AI labels, graph features (GraphSAGE, metapath2vec), external Wikipedia/Wikidata or cross-
   platform author links once reactions exist (E242); same-platform author history is the main lever (+0.10–0.16 MAE,
   E68/E119), while cross-platform author medians (51-author YouTube/X panel, ρ = 0.505, E240) help only at posting time.
9. Data-quality and side findings matter for Brand24: half of YouTube export `likes = 0` are false zeros (10/20, E233),
   X export views are ×2.0 lower than fresh reads (reshuffling half of the top-1% viral list), non-English/Polish FB & IG
   posts are underestimated ×2.1–3.6 by an EN-heavy source (E243), and ~64% of mentions are off-brand under a strict
   subject definition (7% lack the brand name; AI labels awaiting human check, E224).
10. Scope limits: ordinary (non-video) FB/IG posts have no public views, the FB >1M follower band is uncalibrated (70
    posts), and the estimator is for levels and ranges — not for top-1% alerts (where raw likes win) or causal claims.

Where the numbers come from: `docs/en/evidence_map.md` and `docs/en/experiments.md`; the method: `docs/en/model_card.md`.
