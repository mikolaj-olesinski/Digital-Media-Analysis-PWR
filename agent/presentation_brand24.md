# Brand24 presentation: what to show, with the numbers we can defend

Internal plan for the meeting, 2026-11-10. Every number links to an experiment card; nothing here is preprint text.

## 1. What we can and cannot measure (one slide)

| platform | scored posts | with views | source of views |
|---|---:|---:|---|
| TikTok | 2,500 | 426 (first 500 read) | logged-in browser, 500-post pilot |
| YouTube | 2,500 | 2,297 | yt-dlp, same-moment re-read |
| X | 2,500 | 2,013 | FxTwitter, validated against the paid API |
| Facebook | 2,500 | 402 | public watch pages (only video posts have views) |
| Instagram | 696 | 694 | logged-in browser sample |

Message: **we do not guess where the platform shows nothing**; FB/IG are the hard cases (E200, E204).

## 2. Data-quality evidence: their export vs our reads (strongest slide for the client)

- **X**: 50 posts compared across export, FxTwitter and the paid API. FxTwitter vs paid API **98% identical**
  (median ratio 1.000); **export vs paid API median ratio 1.792**, Spearman 0.926 (E233). The export is stale, not random.
- **YouTube zeros**: 20 posts with `likes = 0` in the export; the page shows **10 with positive likes**, 6 true zeros,
  4 unknown (E233). A zero in the export cannot be trusted as a zero.
- **YouTube staleness**: same-moment re-read vs export, median views **x1.35**, p90 **x20.7**, rank still 0.856 (E204).
- **X staleness**: median **x2.00**, p90 6.0, rank 0.905 (E204).
- **TikTok**: median x1.085, p90 2.35, rank 0.953 (E204).
- **Facebook**: public counters did not move at all over three days (E196), so FB is a single snapshot.

Recommendation to the client: read **views and reactions in the same request**, never write a silent 0, and keep the
author's past views.

## 3. Why reactions must be fresh (client's rule vs our model)

- Facebook: rule error **x4.1 / MAE 0.93** with the export's reactions; with **fresh** reactions the model reaches
  **MAE 0.385** (E95/E111/E177).
- The same-moment re-read files (E204) are the ground truth for this comparison; the export alone understates both
  views and reactions.

## 4. Cross-platform author history (the new idea; data step)

- Inside the export, authors almost never repeat across platforms: **0.67%** of labelled posts (E221).
- Our first external pass found **5-17** owners with a verified account on another platform (E223), not enough for a
  50-100 post test.
- **Done (E240)**: 200 YouTube authors checked for an X link in the channel `/about`; **82** link X, **51** have recent X
  posts with views. Panel: **1,578 YouTube posts + 400 X posts with views**, author medians correlate **0.505**
  (X post vs the author's YouTube median 0.494). Spend: $2.00. The same-platform author correlation is 0.68-0.70 (E68), so
  cross-platform history transfers, but weaker.
- Target of 50-100 posts is met (51 authors, 1,978 posts with views); the FB/IG application still needs a separate test.
- Why it matters: author history is the largest known lever (**+0.10-0.16 MAE** on posts with a history, E68/E119); if it
  transfers across platforms, Brand24 can use YouTube/X history to improve FB/IG estimates.

## 5. Bad posts / off-brand detection (what the client may find most useful)

- **E224**: four views-free detectors (brand string position, link mismatch, language, account type) on 300 blind posts;
  combined **AUC 0.677**, estimated **64%** off-brand under the strict "brand is the subject" definition, **7%** with no
  brand string at all. Human check of 50-100 labels is B31 (pending).
- The practical message: a large share of "brand mentions" are not really about the brand, and we can flag them
  without views; this directly changes the reach statistics the client reports.

## 6. Viral / top-reach detection

- Current classifiers (E48) and the alert comparison (E104/E106): likes and the client's rule rank the top 1% better than
  the MAE model, so for alerts we recommend the simple rank, not the regression.
- Same-moment data makes the "viral" label less noisy (stale counts misplace the top posts).

## 7. What we propose next (ask for data or a decision)

1. **Age-matched sample** (B32): X/YouTube posts from Dec 2025-Jan 2026; blocked by the archive/API-key question.
2. **Fill YouTube gaps** (B34) with the YouTube Data API.
3. **More FB/IG brands** (B35): FB public, IG needs the team's terms decision.
4. **Repeated reads** (B36) for real growth curves - the basis of any reach projection.

## Slides order

1. What visibility means per platform, coverage table.
2. Export vs our reads: X x1.79, YouTube zeros, FB static.
3. Fresh reactions: FB rule x4.1 -> model 0.385.
4. Cross-platform author panel: why, how, current coverage.
5. Off-brand detection: 64% strict, AUC 0.677, examples.
6. Viral/top-1%: rank, not regression.
7. Next steps and what we need.
