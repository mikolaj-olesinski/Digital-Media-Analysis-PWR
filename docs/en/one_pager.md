# One-pager for Brand24

**Question.** Can the visibility (views) of a post be estimated better than by a rule — including on Facebook and
Instagram where views are hidden — and with what uncertainty? *(Updated 2026-12-16.)*

## What we did

- 12,500 Brand24 mentions (2,500 each from TikTok, YouTube, X, Facebook, Instagram); public view counts on TikTok,
  YouTube and X serve as training/reference data, validated on strict folds with no shared brands, authors or copied texts.
- Same-moment reads collected by us strictly for evaluation: **402 Facebook videos** (20 brands), **642 Instagram reels**
  (11 brands), plus re-reads of **2,297 YouTube**, **2,013 X** and **426 TikTok** posts (E204/E233).
- Models: CatBoost in-platform (8 fields + missingness flags) and plain ridge on `log(1+likes) + log(1+comments)`
  out-of-platform (trained only on X + YouTube), with calibrated 50% and 90% CQR intervals.

## Results (fair comparison: Brand24 `reach > 0` vs our model)

| platform | scenario | our MAE | typical error | within ×2 | Brand24 (`reach > 0`) | Brand24 `reach = 0` |
|---|---|---:|---:|---:|---|---:|
| TikTok (2,491) | same platform | 0.273 | **×1.87** | 67% | exact (is views) | 0% |
| YouTube (2,441) | same platform | 0.462 | **×2.90** | 43% | exact (is views) | 2% |
| X (1,803) | same platform | 0.482 | **×3.03** | 40% | **×12.1** (×9.3 too high) | 9% |
| Facebook (402 videos) | out of platform (0 FB in train) | 0.385 | **×2.43** | 53% | **×8.6** (×4.1 too high) | 11% |
| Instagram (642 reels) | out of platform (0 IG in train) | 0.435 | **×2.72** *(×2.41 fresh src)* | 40% | **×8.2** (×7.2 too low) | **38%** |

- **Freshness matters more than model complexity:** on Facebook, Brand24's own stale export reactions give our model MAE
  `0.831 (×6.8)` vs `0.385 (×2.43)` with fresh reactions read alongside views (E177/E241).
- **Monthly brand totals (`>= 5` posts, E243):** calibrated X totals reach `×2.35` (50% within ×2, 80% coverage 78%)
  against Brand24's `×10.39` (only 7% within ×2).

## Additional findings useful for Brand24

- **Data quality (E233/E204):** half of YouTube export `likes = 0` are false zeros (10/20 have positive likes on the page);
  X export views are ×2.0 lower than fresh reads, reshuffling **half of the top-1% viral list** (11/22 YT, 9/15 X).
- **Off-brand mentions via text graph (E224/E234):** 6.7% of mentions lack the brand name completely; ~64% fail a strict
  "brand is the subject" test (AI labels, human check pending); top-10% graph+text flags reach 84% precision (Cricket
  Wireless loses 50.7% of views if top-5% off-brand posts are dropped).
- **Small-account spikes without views (E235):** likes-per-follower detects accounts jumping ≥30× above their usual level
  (AUC 0.98 on TikTok; 23 small accounts with ~600 usual views hitting ~185k).
- **Cross-platform author panel (E240/E242):** 51 creators with views on YouTube and X correlate `ρ = 0.505`, cutting
  posting-time X error (`×7.68 → ×5.75`), but adding **zero gain** once reactions exist (`−0.001` MAE). Same-platform
  author history remains the real lever (`+0.10–0.16` MAE, E68/E119).
- **Language bias (E243):** an EN-heavy training set underestimates Polish/non-English FB & IG posts by ×2.1–3.6.

## What we recommend

1. **Read views and reactions in the same request** — single biggest accuracy win on FB/IG and viral rankings.
2. **Never write silent `0` for missing reactions/reach** — keep `null` distinct from true zero.
3. **Report calibrated ranges (50% and 90% CQR)** and calibrate separately for non-English markets.
4. **Store same-platform author view history** for now-casting; keep simple reaction ranking for top-1% alerts.
5. **Flag off-brand clusters** (text graph / keyword collisions) before summing brand reach.

## Limits

- Ordinary (non-video) Facebook and Instagram posts have no public view counter; results cover videos/reels only (20 FB, 11 IG brands).
- Facebook pages above 1M followers (70 posts) have no calibrated 90% band; unique reach (people) is not public.
- Off-brand share rests on AI labels until 50–100 posts are human-verified (B31).

Interactive report: `docs/brand24_interactive_report.html` · Poster: `poster/poster_en.pdf` · Details: `docs/en/experiments.md`.
