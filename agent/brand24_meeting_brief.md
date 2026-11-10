# Brand24 meeting brief (2026-11-10): what to show, figures, numbers

Everything below is measured in this repo; experiment IDs in brackets. No author names or URLs.

## Deck

`pitchdeck/brand24_meeting_{en,pl}.pptx` (7 slides) is built by `pitchdeck/brand24_build.py` from the figures below.

## Figures (EN and PL versions in `figures/`)

| figure | message |
|---|---|
| `brand24_coverage_{en,pl}.png` | how many posts have same-moment views per platform: TikTok 426, YouTube 2,297, X 2,013, Facebook 402, Instagram 694 [E204] |
| `brand24_x_export_vs_read_{en,pl}.png` | the export understates X views: 1,508 posts, median ratio **2.00**, Spearman 0.905 [E233/E204] |
| `brand24_yt_zero_likes_{en,pl}.png` | of 20 YouTube posts with `likes = 0` in the export, **10 have positive likes**, 6 are true zeros, 4 unknown [E233] |
| `brand24_author_panel_{en,pl}.png` | 51 authors with views on YouTube and X; author medians correlate **0.505** [E240] |

## The five slides in one page

1. **Coverage.** We do not guess where the platform shows nothing: FB 402 of 2,500 (only videos), IG 694 from a logged-in
   sample, TikTok 426 of 500 read before the terms decision, YouTube 2,297 of 2,500, X 2,013 of 2,500.
2. **Their export vs our reads.** X export is **1.79-2.00x lower** than the paid API and FxTwitter (which agree 98%);
   YouTube export zeros are **half false zeros**. Recommendation: read views and reactions together, never write a silent 0.
3. **Fresh reactions change the answer.** With the export's reactions the client's rule has MAE **0.93 (x4.1)** on
   Facebook; with fresh reactions the model reaches **0.385** [E177/E95]. This is the single largest data-quality gain we
   found.
4. **Cross-platform author history.** Inside the export the overlap is 0.67% [E221]; we built a 51-author panel from
   YouTube creators who link X (1,578 YouTube + 400 X posts with views). Author-level correlation **0.505** vs
   0.68-0.70 within the same platform [E68] - a real but weaker prior.
5. **Bad posts and virality.** Off-brand detection [E224]: 221 of 300 labelled posts are not about the brand (74% of the
   labelled sample; design-weighted population estimate 64%), combined AUC 0.677, usable as a flagging score, human check
   pending (B31). For virality, stale counts are dangerous: of the fresh top 1% posts, only **11 of 22** are also in the
   export's top 1% on YouTube and **9 of 15** on X [E233/E204] - half of the "viral" list changes with a fresh read.

## Off-brand examples (brand, platform, score; no text quoted)

Top 20 flagged as `not_about_brand`, sorted by the combined score:

| brand | platform | score | brand | platform | score |
|---|---|---:|---|---|---:|
| Conagra Brands | TikTok | 0.996 | HP | X | 0.995 |
| Bank of America | TikTok | 0.995 | Spectrum | TikTok | 0.994 |
| Dodge | X | 0.995 | TJ Maxx | X | 0.994 |
| Budget | YouTube | 0.995 | Burlington | X | 0.994 |
| Gallagher | X | 0.995 | LinkedIn | X | 0.994 |
| Vizio | TikTok | 0.995 | Prudential | X | 0.994 |
| HBO Max | YouTube | 0.995 | First Watch | YouTube | 0.994 |
| IHOP | TikTok | 0.995 | Staples | YouTube | 0.994 |
| Burlington | X | 0.995 | Nationwide | X | 0.994 |
| Acer | YouTube | 0.995 | Huntington Bank | X | 0.994 |

These are posts that contain the brand string but are not about the brand (name collision, unrelated content, spam).

## What we ask the client for

1. **Read views with reactions in one request** (their export is a snapshot; the counters move).
2. **Never write 0 for a missing reaction**; keep missing as missing (the YouTube zeros prove it).
3. **Keep the author's past views**; same-platform history is worth +0.10-0.16 MAE [E68/E119], cross-platform ~0.5 rank
   correlation [E240].
4. A **YouTube Data API key** would close the 289 missing likes and 877 missing comments [E204] and enable age-matched
   samples (B32/B34).

## Caveats to say out loud

- The 51-author panel is creator-centric, not the brand-mention population; the FB/IG application is still a separate test.
- Off-brand labels are AI labels until 50-100 are human-checked (B31); report the range, not a single number.
- Instagram and TikTok are partial: IG from a logged-in sample, TikTok 500 of 2,500 pending the team's terms decision.
