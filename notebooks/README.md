# Notebooks: what to open and in which order

Start with **[00_story.ipynb](00_story.ipynb)** - one notebook that walks from the raw export to the five headline results
(coverage, export bias, fresh reactions, author panel, off-brand/viral). It reads stored numbers and figures only, so it
runs in seconds.

The other notebooks are the experiment history. Each one corresponds to an experiment in `docs/en/experiments.md` and a
card in `agent/vault/`; the file name says what it does. They are kept for reproducibility, not for reading in order.

## EDA (start here after the story)

| notebook | what it shows |
|---|---|
| `eda/01_overview.ipynb` | the research question, the 12,500-post export, distributions, first view of the data |
| `eda/02_platforms.ipynb` | per-platform sections: missingness, reach vs followers/engagement, zeros |
| `eda/03_labels.ipynb` | mention type and sentiment labels, agreement, how the labels behave |

## Models

| notebook | theme |
|---|---|
| `models/01_first_models.ipynb` | baselines: followers, reactions, the Brand24 rule |
| `models/02_transfer_and_intervals.ipynb` | transfer to FB/IG and conformal intervals |
| `models/03_zoo_strata_graph.ipynb` | model zoo, strata, graph features |
| `models/04_extra_features.ipynb` | extra features and their (small) gains |
| `models/05_graph_lab.ipynb` - `models/12_graph_more.ipynb` | graph, embeddings, metapath2vec, GraphSAGE |
| `models/13_stacked_models.ipynb` - `models/24_stack_all.ipynb` | stacking, reaction tiers, tuning, foundation models, text |
| `models/25_limits.ipynb` - `models/36_transfer_lit.ipynb` | limits, author history, account clusters, platform map, transfer literature |

## Re-running

- Python: `.venv/bin/python`, dependencies in `requirements.txt`.
- Long jobs: Kueue (`agent/runbook.md`); data files in `data/processed/` (`*_numbers.json` are committed, raw fetched
  CSVs are git-ignored).
- Every number in the story notebook has an experiment ID in `docs/en/experiments.md`.
