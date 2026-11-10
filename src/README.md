# Scripts in `src/`

194 files, one per topic. This index is generated from each module docstring; the full experiment history is in
`docs/en/experiments.md` and the cards in `agent/vault/`.

## Fetching and data

| script | what it does |
|---|---|
| `cross_accounts.py` | E223 data step: find the same account on YouTube / X for FB and IG owners, with strong evidence only |
| `cross_accounts_ig_v2.py` | E223 second attempt, login-free: IG owners only, reading the YouTube /about tab and the FxTwitter us |
| `cross_author.py` | Cross-platform author history (E120): an author's posts on *other* platforms may carry their level e |
| `cross_author_norm.py` | E221: with normalised names and profile-URL handles, do authors appear on more than one platform? |
| `cross_domain_aux.py` | E203: two ideas from the cross-domain popularity literature, tested on the Facebook (402) and Instag |
| `e223_cross_accounts.py` | E223 data step: do the owners of our FB / IG scored posts also have a YouTube or X account? |
| `external_brand.py` | External brand data as model columns (E170 daily Wikipedia attention, E171 Wikidata company facts). |
| `external_validate.py` | Model check on the external YouTube sample (E170). |
| `external_x.py` | External X sample via the pay-per-use API (E198), with a hard spending guard. |
| `external_x_validate.py` | Score the X model on the external X sample (E198). |
| `external_youtube.py` | External YouTube sample (E170): brand-related videos fetched independently of the Brand24 export. |
| `external_youtube_diverse.py` | Diverse external YouTube sample (E190): popular, recent, small and zero-view brand videos. |
| `external_youtube_mentions.py` | Third-party YouTube mentions (E191): videos about brands, not the brands' own channels. |
| `fb_full.py` | Fetch public Facebook views for the whole Facebook slice (E199), resumable. |
| `fb_refetch.py` | Facebook re-fetch (E196): how much did the public video_view_count move since 2026-11-05? |
| `fetch_views.py` | Probe: re-fetch public view counts for mention URLs (feasibility, not a data source yet). |
| `fetch_wikimedia_more.py` | Daily Wikipedia pageviews and Wikidata facts per brand (E170, E171), external brand data beyond E86' |
| `fetch_wikipedia.py` | Monthly English Wikipedia pageviews per brand (E86), a public measure of brand popularity outside th |
| `full_reread_x.py` | Full same-moment re-read of X views/likes/replies/reposts (B24/E201). |
| `full_reread_youtube.py` | Full same-moment re-read of YouTube views/likes/comments (B24/E201). |
| `manual_sample.py` | Score a manual Instagram/TikTok sample (tool for the manual protocol). |
| `panel_check.py` | E234 step 1: which X authors also have a YouTube channel (same @handle)? Local list, no names commit |
| `panel_check_yt.py` | E234 step 2: which YouTube authors (brand mentions) link an X account in their channel /about? |
| `panel_collect.py` | E234 step 3: collect paired posts for YouTube authors that link X in their /about. |
| `panel_collect2.py` | E234 step 3: collect paired posts for YouTube authors that link X in their /about. |
| `stackexchange_fetch.py` | E225: collect Stack Exchange questions that mention our brands (public official API, no key, CC BY-S |
| `youtube_refetch.py` | YouTube re-fetch (E194): compare the export's view counts with the public counts today. |
| `youtube_zeros.py` | YouTube zeros as missing (E116): 23% of YouTube posts have 0 likes and 0 comments, and they hold a t |

## Modelling and validation

| script | what it does |
|---|---|
| `aug_transfer.py` | E215: domain randomization and mixup for nonlinear transfer models (CatBoost rt.FINAL, MLP 64-64) on |
| `baselines_check.py` | E227: red-team baselines for the preprint. Likes multiplier (views = k x likes) and median vs our mo |
| `calibration_curve.py` | Calibration budget (E115, plan B): how many posts with true views does a client need before the esti |
| `extra_features.py` | Extra feature groups for notebooks/models/04_extra_features.ipynb: simple NLP, lexicon sentiment, ca |
| `extra_models.py` | Model zoo, strata and graph features (notebooks/models/03_zoo_strata_graph.ipynb). |
| `families_strict.py` | E237: the in-platform family table recomputed with the strict folds of the main result (E55: brand ∪ |
| `fb_big_model.py` | A dedicated model for the largest FB pages (E150): train only on source posts from pages above 1M fo |
| `fb_rule_vs_model.py` | FB rule vs model by follower tier (E165): Brand24's reach against the reaction-based transfer, per t |
| `fb_transfer_check.py` | First measured transfer error on Facebook (E93): models trained on X / YouTube / all three scored on |
| `foundation_strict.py` | E237 (part 2): TabPFN v2, TabICL and GraphSAGE with the strict folds of the main result (brand ∪ aut |
| `gnn.py` | GraphSAGE on the text-similarity graph (notebooks/models/28_gnn.ipynb, E65). |
| `history.py` | Snapshots of views and reactions over time from the second Brand24 file (notebooks/models/16_history |
| `history_more.py` | More from the history file (notebooks/models/26_history_more.ipynb, E59-E60). |
| `ig_transfer.py` | E202: Instagram transfer on the hand-collected reels (views, likes and comments read at the same mom |
| `label_ablation.py` | Ablation with our labels, column importance, systematic bias and communities (notebooks/models/09_ab |
| `model_selection_missing.py` | Which model to use when data is missing (E163): under a missing-reactions or missing-followers test  |
| `modeling.py` | First model ladder for views on TikTok, YouTube and X (notebooks/models/01_first_models.ipynb). |
| `more_models.py` | Pooled monotone model, YouTube drift, copy-paste campaigns, posts without reactions (notebooks/model |
| `reread_transfer.py` | E210: does same-moment re-read source data (views and reactions from one request) improve the transf |
| `stack_all.py` | Stack of every model family on the same brand-grouped folds (notebooks/models/24_stack_all.ipynb, E5 |
| `stacked_models.py` | Two-stage (stacked) models for the extremes (notebooks/models/13_stacked_models.ipynb, plan item G). |
| `stackexchange_transfer.py` | E225: does the X + YouTube ridge (log1p likes + log1p comments, as results_b) estimate Stack Exchang |
| `tabular_foundation.py` | Tabular foundation models against and with the final model (notebooks/models/19_tabular_foundation.i |
| `transfer.py` | Leave-one-platform-out transfer of a views model (notebooks/models/02_transfer_and_intervals.ipynb). |
| `transfer_cqr.py` | Out-of-platform CQR matrix (E131): train quantile models on two platforms, calibrate the 90% band on |
| `transfer_fields.py` | E230: out-of-platform transfer with more fields than likes + comments. |
| `transfer_lit.py` | Transfer methods suggested by the literature scan (notebooks/models/36_transfer_lit.ipynb, E89-E92). |
| `transfer_matrix.py` | Full out-of-platform matrix for views (notebooks/models/08_transfer_matrix.ipynb). |
| `tuning.py` | Hyperparameter search over ten model families (notebooks/models/07_tuning.ipynb). |
| `validation.py` | Shared validation: brand-grouped and temporal splits, MAE on log10, brand-cluster bootstrap CI, spli |
| `validation_audit.py` | Validation audit (E114): how stable is the final model's MAE, is it calibrated, and do two cheap cor |

## Analysis and reporting

| script | what it does |
|---|---|
| `account_clusters.py` | Account types, topic clusters, author recommendation and brand communities (notebooks/models/29_acco |
| `brand24_figures.py` | Brand24 meeting figures: export vs fresh reads, author panel, coverage, YouTube zero likes. |
| `brand24_rule.py` | Brand24's reach rule reconstructed from the data (notebooks/models/10_brand24_rule.ipynb). Unconfirm |
| `brand_mismatch.py` | Does a brand's mentions sit next to posts from its own industry in the text graph? A low score flags |
| `brand_prior.py` | If the author's history is unknown, can the brand's history substitute? (E169) |
| `brand_scorecard.py` | Brand scorecard (E102): if Brand24 ranked brands and posts by reach, how often would it be right? Co |
| `brand_stability.py` | How stable is a brand total? (E112) Reach is dominated by a few posts (E96), so a brand total comput |
| `brand_totals_cal.py` | Calibrated brand totals with intervals (E109): E107 showed the X brand totals are low by x1.5 and th |
| `context_more.py` | Country, local time, holidays, industry, where promo over-performs, and brand popularity on Wikipedi |
| `context_text.py` | Context from other posts, text embeddings and an offset target (notebooks/models/21_context_text.ipy |
| `eda_utils.py` | Reusable EDA blocks for notebooks/eda/02_platforms.ipynb: one overview of all platforms and one iden |
| `fb_brand_cal.py` | FB brand totals after calibration (E158): E157 found the totals are x2 low. Fit a one-number factor  |
| `fb_brand_interval.py` | FB brand-total interval scaled by the number of posts (E159): a constant 80% width covers only 0.737 |
| `fb_brand_totals.py` | FB brand totals and industry errors (E156/E157): with the global and hybrid models, do brand totals  |
| `fb_text.py` | Text for the Facebook transfer (E100): do multilingual-e5 embeddings of the post text add anything t |
| `finetune_text.py` | Fine-tuned multilingual transformer on TikTok / YouTube / X posts (notebooks/models/23_finetune_text |
| `graph_embed.py` | Graph embeddings (E122): spectral embeddings of the author-brand bipartite graph as features. Earlie |
| `graph_lab.py` | Graph lab (notebooks/models/05_graph_lab.ipynb): communities, centrality, spectral embeddings, label |
| `graph_more.py` | More graph ideas (notebooks/models/12_graph_more.ipynb), tested against the same base as graph_lab.e |
| `graph_signal.py` | Which graph edges actually carry signal (E128). Instead of another embedding, measure whether the re |
| `guide_figures.py` | Plain figures for the guide and slides: the default model against the baselines, and Brand24's rule  |
| `limits.py` | Limits of the final model (notebooks/models/25_limits.ipynb, E55-E58). |
| `m1_figures.py` | Figure 1 and numbers for the M1 card (docs/<lang>/m1_exploration_card.*). Run: python src/m1_figures |
| `m1_figures2.py` | Figure 2 for the M1 card (right-skewed distributions) + extra-feature test. Run: python src/m1_figur |
| `merge_labels.py` | Merges the three Haiku coders and prepares/finishes adjudication of disagreements. |
| `offbrand.py` | E224: is a mention really about its brand? A views-free off-brand detector for all 12,500 mentions,  |
| `offbrand_more.py` | E234: (1) are the outliers of the view model often off-brand mentions? (2) can the off-brand detecto |
| `platform_law.py` | Reverse-engineering the visible distribution of views (E167): fit a production function per platform |
| `platform_map.py` | Mapping reaction scales between platforms before an out-of-platform model (notebooks/models/34_platf |
| `posting_time_text.py` | Estimate at posting time with sentence embeddings and context from other posts (notebooks/models/22_ |
| `result_figures.py` | Figures for the model results (no preprint text). Run: python src/result_figures.py [pl|en] |
| `rule_law.py` | Reverse-engineering Brand24's reach rule (E168): the constants k (per reaction) and c(followers) in |
| `story_figures.py` | Five explanatory figures for the project overview (PL): figures/story_{a..e}_pl.png. Run from src/:  |
| `text_eda.py` | E239: preliminary text analysis per platform (5 platforms, 2,500 mentions each). |

## Other tools and one-offs

| script | what it does |
|---|---|
| `active_check.py` | Which posts to hand-check (E97): with a budget of k Facebook posts, which selection removes the leve |
| `age_target.py` | Age-normalised views (E101): views keep growing with the age of the check, and the check age differs |
| `agent_tools.py` | Tools for agents working in this repo. Run from the repo root. |
| `agent_tools_selftest.py` | Self-test for the agent tools (no pytest needed): where_paths parsing and register row validation. |
| `alert_budget.py` | Alert budget (E106): with a limited number of alerts per period, how many of the truly viral posts ( |
| `author_more.py` | Author history in depth, variance components, brand totals, anomalies, views per like (notebooks/mod |
| `author_next.py` | Where the remaining error sits, how much author history is needed, author level without views, live  |
| `author_te.py` | Author target encoding as a model feature (E119): the author's past views are the largest known sign |
| `b24_fb.py` | Brand24's Facebook reach against measured views (E111): the FB rule was only scored on the 130 hand- |
| `b24_segments.py` | Where Brand24's reach rule fails (E99): the rule's error by follower tier, reaction tier, age of the |
| `cadence.py` | Posting cadence and reach (E110): do brands that post more often get less per post? Two views: acros |
| `check_age.py` | Age of the view check and newer checks from the history file (notebooks/models/17_check_age.ipynb, E |
| `classification.py` | Classification views of the task (notebooks/models/20_classification.ipynb, E48). |
| `combos_table.py` | LaTeX table of all 31 training-platform combinations (E201) for the preprint. |
| `confidence.py` | E231: a confidence model on top of the final same-platform estimate: which posts can we trust? |
| `confidence_flags.py` | Confidence flags (E108): can the metadata known before the check (missing fields, age, zero reaction |
| `cqr_50.py` | A 50% CQR band (E137): the 90% band is very wide; a "likely range" at 50% may be more useful for a c |
| `cqr_intervals.py` | Conformalized quantile intervals (E118): the existing 10-90% quantile intervals under-cover (E57). C |
| `cqr_tiers.py` | CQR by reaction tier (E125): a single conformal width under-covers zero-reaction posts (E34). Calibr |
| `critical_review.py` | Critical review batch (E178-E188): validity threats and business uses not covered before. Statistics |
| `data_overview.py` | Data overview for the preprint (section 2): Table 1 and Figure 1. Descriptive only, no model. |
| `deck_figs.py` | Two simple figures for the Polish slide deck (no new experiment, numbers read from data/processed). |
| `deshrink.py` | E212: undo regression to the mean in the transfer ridge. (a) 2SLS: export log likes / comments instr |
| `dist_uncertainty.py` | Distributional model (E129): CatBoost RMSEWithUncertainty predicts a mean and a variance per post. C |
| `early_intervals.py` | What to report for a 0/0 post at the first scan (E126): empirical 10-50-90% quantiles of views for p |
| `early_zeros.py` | What a post with 0 reactions at the first scan is worth (E117): at the start a post often has 0 view |
| `error_segments.py` | Where the model fails by brand and industry (E152): out-of-fold residuals of the final model, aggreg |
| `fallback_estimator.py` | One estimator for whatever fields arrive, with calibrated confidence (E176), and Facebook on Brand24 |
| `fb_age.py` | Facebook transfer with the age of the post (E143): FB posts differ in age (2025 vs 2026) and views g |
| `fb_big_borrow.py` | E220: can borrowed large-account residuals calibrate the FB 90% band for pages above 1M followers? |
| `fb_big_cqr.py` | CQR for the >1M FB pages with a large-page model (E151): quantile models trained on source pages abo |
| `fb_bigfix.py` | Why widening does not fix the large FB pages (E147): a symmetric widening barely moves coverage (E14 |
| `fb_cqr.py` | CQR for the Facebook transfer (E123): train quantile models on X + YouTube, calibrate the 90% band o |
| `fb_cqr_hand.py` | FB intervals on the 130 hand-checked posts (E166): the 402-post CQR covers 0.925 (E123). Does the sa |
| `fb_cqr_pooled.py` | FB tier calibration with pooled splits (E145): E144 could not calibrate the >1M tier (fewer than 20  |
| `fb_cqr_tier_fix.py` | FB CQR with follower-tier widths (E144): the global band under-covers large pages (E132). Calibrate  |
| `fb_cqr_tiers.py` | FB CQR by tier (E132): does one 90% band cover small and large FB posts? Calibrate CQR on 25% of FB  |
| `fb_extend.py` | Facebook beyond the 130-post sample (E95) and intervals for the FB estimate (E98). |
| `fb_hybrid.py` | Hybrid FB model (E154): global transfer for pages below 1M followers, large-page model above 1M. Doe |
| `fb_hybrid_ci.py` | Is the hybrid FB gain real? (E155) Paired brand bootstrap of the MAE difference between the global a |
| `fb_sample_compare.py` | Hand-check sample vs the full fetched sample (E153): are the 130 hand-checked FB posts representativ |
| `fb_signal.py` | Which signal does the FB transfer use? (E162) Ridge on the source with followers only, reactions onl |
| `fb_tail_followers.py` | FB tail, two checks (E148/E149): (a) excluding pages above 1M followers, is the band calibrated? (b) |
| `fb_widen.py` | Widening the FB band for the largest pages (E146): the >1M tier is under-covered (0.83-0.86). Test a |
| `fbig_check.py` | Hand-checked view counts of Facebook / Instagram videos and Reels (plan A, B14). |
| `fbig_more.py` | Facebook / Instagram before the hand check, and a residual atlas (notebooks/models/32_fbig_more.ipyn |
| `final_compare.py` | Preprint final figure: our estimate vs Brand24's reach column, on the platforms where reach is not t |
| `final_v2.py` | Final estimator v2 (E124): author target encoding + CQR intervals on top of the final model. Does th |
| `final_v3_x.py` | Final model v3 for X (E141): add log(age) to the final features and recompute the point MAE and the  |
| `guide_build.py` | Builds the Polish project guide as one HTML page with embedded figures. Run: python src/guide_build. |
| `hurdle_zeros.py` | Hurdle model for zero views (E140): zeros are 0.4-2.5% of posts. Does a two-stage model (classify vi |
| `ig_followers.py` | E229: do Instagram follower counts (read from the owners' public profiles, 2026-11-09) improve the I |
| `info_ladder.py` | E226: how much each input buys, step by step (preprint figure replacing the old "what the model need |
| `label_utils.py` | Helpers for notebooks/eda/03_labels.ipynb: coder agreement, adjudication and label-vs-reach views. |
| `linear_penalties.py` | E236: other linear models than ridge on likes + comments, out of platform. |
| `make_label_chunks.py` | Splits mentions into chunk files for LLM labelling. Only id, platform, language, brand, content |
| `metapath2vec.py` | Metapath2vec on the author-brand-hashtag graph (E127): metapath-guided random walks (A-B-A, B-A-B, A |
| `missing_followers.py` | Robustness to missing followers (E161): followers are the other core feature and are often missing.  |
| `missing_robust.py` | Robustness to missing reactions (E138): the client's data is often incomplete. Corrupt the test set  |
| `multitask.py` | Multi-task across platforms (E113): a shared trunk with one head per platform, trained jointly, agai |
| `new_columns.py` | New columns (E121): recency, sequence and text-surface features that were not in the final model. Do |
| `new_ideas.py` | Paired comparison, engagement-as-target and brand-graph features (notebooks/models/04_extra_features |
| `partial_missing.py` | Partial missingness crossover (E164): at what share of missing reactions (or followers) does retrain |
| `portfolio_sim.py` | Brand portfolio simulation (E107): on X, where Brand24's reach is a rule that is x9 too high (E99),  |
| `posting_cqr.py` | Intervals at posting time (E130): before any reactions exist, the model sees followers, text and lab |
| `preprint_bins.py` | Preprint figure: out-of-platform estimate cut into three view ranges (<1k, 1k-10k, >10k), per platfo |
| `preprint_figs.py` | Preprint figures from stored predictions and numbers (no model fitting). Run results_a.py and result |
| `pseudo_label.py` | E217: self-training with pseudo-labels. |
| `rate_target.py` | Target definition (E139): views grow with the age of the check. Does modelling views per day (rate)  |
| `reach_shape.py` | Reach concentration and the tail (E96): how much of a platform's or a brand's reach sits in a few po |
| `reaction_tiers.py` | Error of the final models by number of reactions, and prediction intervals that depend on it (notebo |
| `recency_weights.py` | Recency weighting against temporal drift (E133): train on older posts, test on the newest 20%; do ex |
| `reread_age.py` | E211: is the E210 re-read gain just post age? Growth exponent b per platform from export / re-read p |
| `reread_matrix.py` | E238: one clean grid for the slides: ridge on log likes + comments, in platform (brand-grouped CV on |
| `results_a.py` | Preprint section 4 (Results A): the final in-platform model on TikTok, YouTube and X, re-run to get  |
| `results_b.py` | Preprint section 5 (Results B): transfer to Facebook and Instagram, never seen in training. |
| `results_b2.py` | E213: Results B re-scored with the same-moment re-read source (E210 primary: ridge on log likes + lo |
| `results_numbers.py` | Collects the numbers shown on the results slides (pitchdeck/results_build.py) into data/processed/re |
| `rolling_origin.py` | Rolling-origin validation (E136): for the last five months with enough posts, train on everything be |
| `rolling_window.py` | Rolling-window validation of the final model (notebooks/models/18_rolling_window.ipynb, E46). |
| `seed_ensemble.py` | Seed averaging (E134): CatBoost is a single-seed model. Average 5 seeds per fold; does the variance  |
| `size_slices.py` | E228: other views of the same-platform result (final CatBoost predictions, results_preds.csv). |
| `slide_graph.py` | Small picture of the TikTok text graph for the class slide: where Cricket Wireless mentions sit agai |
| `smoter_tail.py` | E214: SMOTER / SMOGN oversampling of large posts (top decile of training y), against under-predictio |
| `spike_detect.py` | E235: can we find posts that suddenly get far more views than the account normally gets (a small acc |
| `ssl_repr.py` | E216: self-supervised representations (denoising autoencoder with swap noise, SCARF contrastive) lea |
| `tail_alert.py` | Viral alert at the top 1% (E104): reach is dominated by a handful of posts (E96). Can a model flag,  |
| `temporal_cqr.py` | Temporal CQR (E142): do the 90% bands stay calibrated when the test month is in the future? Train on |
| `tier_recal.py` | Follower-tier recalibration (E135): the model over-estimates small posts and under-estimates large o |
| `time_momentum.py` | Time-varying context, past-only (E172-E175). Every column for a post at time t uses only other posts |
| `train_combos.py` | E201: every combination of training platforms, tested on every platform left out. |
| `train_combos_simple.py` | Simplified E201 figure for the preprint: train on one platform (or on all four others), test on each |
| `view_bins.py` | E199: predict a view range (bin) instead of a number. |
| `viral_no_views.py` | E232: can we flag viral / outlier posts without views, from reactions, followers and post fields? |
| `wpb_common.py` | Shared helpers for work package B (E214-E217): re-read loader, export loaders, scoring and paired br |
| `x_reread.py` | E218: does adding the X posts that had no export views change the X model? |
| `x_selection.py` | Selection in X view counts (E105): 25% of X posts have no view count. Are they different, can we pre |
| `x_zero_split.py` | E219: are X's zero-like posts what breaks X as a transfer source and target? |
| `xplat.py` | Cross-platform transfer of engagement (notebooks/models/06_engagement_transfer.ipynb). |
| `xplat_copies.py` | Cross-platform copies (E103): is the same text posted on more than one platform in the Brand24 sampl |
| `yt_reaction_flags.py` | Classify why YouTube likes/comments are missing (E204 fix): hidden likes vs disabled comments vs too |
