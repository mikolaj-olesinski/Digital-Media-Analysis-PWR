# Repository cleanup plan and what was done (2026-11-11)

The repo grew to 195 scripts, 39 experiment notebooks, ~240 vault cards and 12 MB of documents. Nothing was deleted that a
card or a document references; the goal of this pass was to make the project readable in ten minutes without breaking
reproduction.

## Audit (before)

| item | count / size |
|---|---|
| `src/*.py` | 195 |
| notebooks | 39 (`eda/` 3, `models/` 36) |
| vault cards | ~240 |
| `docs/` | 12 MB, EN + PL twins |
| `figures/` | 26 MB |
| git-ignored local data (`data/`, `.tools/`) | 1.3 GB + 0.9 GB |

What made it look messy: a flat `src/` with one script per experiment, an experiment log with 240 rows, and no single
"read this first" path for a newcomer.

## Done in this pass

1. **`notebooks/00_story.ipynb`** - one runnable notebook with the five headline results (coverage, export bias, fresh
   reactions, author panel, off-brand/viral), reading stored numbers and figures. Executed, no errors, four figures.
2. **`notebooks/README.md`** - the notebook index: start with the story, then EDA, then the model themes.
3. **`docs/en/repo_map.md` + `docs/pl/repo_map.md`** - where everything lives, the five results and the files behind them.
4. **`README.md`** - a link to the map and the story notebook in the "How to read this project" list.
5. Removed the unused stub `src/panel_enrich_yt.py` (it printed "nothing to do" and nothing references it).
6. Kept the flat `src/` on purpose: scripts are imported by name across experiments and listed in the cards; renaming them
   would break the reproduction map and other sessions' work.

## Deliberately not done (and why)

- **No mass conversion of scripts to notebooks.** The 39 notebooks are experiment logs; the 195 scripts are the code
  behind them and are referenced by `docs/en/repro_map.md` and the vault cards. Converting them would duplicate code and
  break the card -> script link.
- **No deleting of old notebooks or scripts.** The course grades reproducibility and experiment history; the archive is the
  evidence.
- **No moving of `agent/vault/` cards.** Their IDs are the join key across documents, the index and the experiment log.

## Proposed next steps (only if the team agrees)

| step | risk | benefit |
|---|---|---|
| Group `src/` into `src/fetch/`, `src/models/`, `src/report/` with re-export shims | medium (imports) | easier browsing |
| Archive experiments older than E100 into `agent/vault/archive/` with the index regenerated | low | shorter vault list |
| One "client" notebook per platform with the final model and intervals | low | easier hand-over |
| Delete `browser-screenshots/` and old fetched CSVs (regenerable) | low | a few hundred MB |

The first three need one focused session each; the fourth is safe once the team confirms the files are not needed.
