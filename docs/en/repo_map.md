# Repository map: where things are

One page for a newcomer. The project asks whether the visibility of social media posts can be estimated better than the
Brand24 rule, and what the data can and cannot support.

## What matters first

| path | what it is |
|---|---|
| `README.md` | project overview and the one-paragraph result |
| `docs/en/status.md` | where the project stands today (counts, open questions) |
| `docs/en/verdict.md` | the honest answer: what is predictable, what is not |
| `src/README.md` | index of all 194 scripts, generated from their docstrings |
| `notebooks/00_story.ipynb` | the five headline results in one runnable notebook |
| `docs/en/experiments.md` | every experiment, with links to its card and numbers |
| `agent/findings.md` | what we know, with confidence and experiment IDs |
| `agent/backlog.md` | what is open, blocked, done |

## Directory layout

```
data/raw/            the Brand24 export (git-ignored, never edited)
data/processed/      derived numbers (JSON, committed) and fetched samples (CSV, git-ignored)
src/                 analysis scripts, one per topic; `agent_tools.py` builds the vault index
notebooks/           experiment notebooks (eda/, models/) + 00_story
figures/             final figures, *_en.png / *_pl.png
docs/en, docs/pl/    documents for people (status, verdict, data statement, experiments, preprint plan)
agent/               working memory: cards (vault/), findings, backlog, briefs, logs index
pitchdeck/           presentation decks and their build scripts
logs/                agent session logs (local)
```

## The five results and where they are computed

| result | notebook / script | experiment |
|---|---|---|
| Coverage per platform: 426 TikTok, 2,297 YouTube, 2,013 X, 402 Facebook, 694 Instagram | `src/full_reread_*`, `notebooks/00_story.ipynb` | E204 |
| The export understates X views (x2.00) and its YouTube zeros are often missing | `src/brand24_figures.py`, E233 | E233 |
| Fresh reactions cut the Facebook error from 0.93 to 0.385 | `models/02_transfer_and_intervals.ipynb` | E177, E95 |
| 51 authors with views on YouTube and X; cross-platform rank correlation 0.505 | `src/panel_check_yt.py`, `src/panel_collect2.py` | E240 |
| Off-brand flagging (221/300 labelled) and top-1% instability | `src/offbrand.py`, `src/brand24_figures.py` | E224, E233 |

## Conventions

- Numbers live in `data/processed/<topic>_numbers.json`; every card lists the file it uses.
- Every experiment has a card in `agent/vault/E<id>.md` and a row in `docs/en|pl/experiments.md`.
- Scripts are small and named by topic; notebooks call them and keep outputs.
- Fetched samples (`*_fetched.csv`, `data/manual/`) are local and git-ignored: they contain public counters only, but the
  raw URLs and handles stay out of the repository.
