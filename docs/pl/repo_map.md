# Mapa repozytorium: co jest gdzie

Jedna strona dla nowej osoby. Projekt sprawdza, czy widoczność postów można oszacować lepiej niż regułą Brand24 i co dane mogą, a czego nie mogą potwierdzić.

## Od czego zacząć

| ścieżka | co to jest |
|---|---|
| `README.md` | przegląd projektu i wynik w jednym akapicie |
| `docs/en/status.md` | stan projektu (liczby, otwarte pytania) |
| `docs/en/verdict.md` | uczciwa odpowiedź: co da się przewidzieć, a co nie |
| `src/README.md` | indeks wszystkich 194 skryptów, generowany z docstringów |
| `notebooks/00_story.ipynb` | pięć głównych wyników w jednym notebooku |
| `docs/en/experiments.md` | każdy eksperyment z kartą i plikiem liczb |
| `agent/findings.md` | co wiemy, z pewnością i ID eksperymentów |
| `agent/backlog.md` | co otwarte, zablokowane, zrobione |

## Układ katalogów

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

## Pięć wyników i gdzie są liczone

| wynik | notebook / skrypt | eksperyment |
|---|---|---|
| Coverage per platform: 426 TikTok, 2,297 YouTube, 2,013 X, 402 Facebook, 694 Instagram | `src/full_reread_*`, `notebooks/00_story.ipynb` | E204 |
| The export understates X views (x2.00) and its YouTube zeros are often missing | `src/brand24_figures.py`, E233 | E233 |
| Fresh reactions cut the Facebook error from 0.93 to 0.385 | `models/02_transfer_and_intervals.ipynb` | E177, E95 |
| 51 authors with views on YouTube and X; cross-platform rank correlation 0.505 | `src/panel_check_yt.py`, `src/panel_collect2.py` | E240 |
| Off-brand flagging (221/300 labelled) and top-1% instability | `src/offbrand.py`, `src/brand24_figures.py` | E224, E233 |

## Konwencje

- Numbers live in `data/processed/<topic>_numbers.json`; every card lists the file it uses.
- Every experiment has a card in `agent/vault/E<id>.md` and a row in `docs/en|pl/experiments.md`.
- Scripts are small and named by topic; notebooks call them and keep outputs.
- Fetched samples (`*_fetched.csv`, `data/manual/`) are local and git-ignored: they contain public counters only, but the
  raw URLs and handles stay out of the repository.
