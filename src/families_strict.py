"""E237: the in-platform family table recomputed with the strict folds of the main result (E55: brand ∪ author ∪ identical-text
components, so the same author or copied text is never in training and test). E11 / the first table used brand folds only,
which gives slightly lower (optimistic) errors. Same nested protocol as src/tuning.py (outer 5 folds, inner 3, 40 settings,
8 fields), 10 families plus lasso and elastic net. Writes data/processed/families_strict_numbers.json.
    ~/claude-sessions/homelab-kueue/amc/submit.sh fam 6 8Gi -- .venv/bin/python -W ignore src/families_strict.py"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.stats import loguniform, uniform
from sklearn.linear_model import ElasticNet, Lasso
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eda_utils as eu, extra_models as em, limits as lm, tuning as tu  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def main():
    f, meta = em.load(ROOT); raw = eu.load(ROOT).loc[f.index]
    comp = lm.components(meta.reset_index(drop=True), raw.reset_index(drop=True))
    m2 = meta.copy(); m2["brand"] = np.asarray(comp)   # the grouping column used for folds is now the strict component
    fam = tu.families
    tu.families = lambda: {**fam(), "lasso": (make_pipeline(StandardScaler(), Lasso(max_iter=5000)), {"lasso__alpha": loguniform(1e-4, 1)}),
                           "elastic net": (make_pipeline(StandardScaler(), ElasticNet(max_iter=5000)), {"elasticnet__alpha": loguniform(1e-4, 1), "elasticnet__l1_ratio": uniform(.1, .8)})}
    out = {}
    for plat in ["tiktok", "youtube", "twitter"]:
        t, blend, _ = tu.nested(f, m2, plat)
        out[plat] = {r["model"]: {"tuned MAE": round(float(r["tuned MAE"]), 4), "tuned factor": round(float(10 ** r["tuned MAE"]), 2),
                                  "default MAE": round(float(r["default MAE"]), 4), "default factor": round(float(10 ** r["default MAE"]), 2)} for _, r in t.iterrows()}
        out[plat]["_blend of top 3 by inner MAE"] = {"members": blend["members"], "MAE": round(float(blend["MAE"]), 4), "factor": round(float(10 ** blend["MAE"]), 2)}
        (ROOT / "data/processed/families_strict_numbers.json").write_text(json.dumps(out, indent=1)); print(plat, "done", flush=True)


if __name__ == "__main__":
    main()
