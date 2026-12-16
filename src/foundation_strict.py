"""E237 (part 2): TabPFN v2, TabICL and GraphSAGE with the strict folds of the main result (brand ∪ author ∪ identical-text
components, E55), same settings as E47 / E65. Writes data/processed/foundation_strict_numbers.json.
    ~/claude-sessions/homelab-kueue/amc/submit.sh found 6 8Gi -- python -W ignore src/foundation_strict.py"""
import json, sys
from pathlib import Path
import numpy as np, pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eda_utils as eu, extra_models as em, limits as lm, context_text as ct, gnn, tabular_foundation as tf  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def mae(P):
    g = P.assign(e=(P.y - P.pred).abs()).groupby(["platform", "model"]).e.mean()
    return {p: {m: {"MAE": round(float(v), 4), "factor": round(float(10 ** v), 2)} for (pp, m), v in g.items() if pp == p} for p in ["tiktok", "youtube", "twitter"]}


def main():
    f, meta = em.load(ROOT); raw = eu.load(ROOT).loc[f.index]
    comp = lm.components(meta.reset_index(drop=True), raw.reset_index(drop=True))
    m2 = meta.copy(); m2["brand"] = np.asarray(comp)
    out = {}
    P, T = tf.run(f, m2); out["tabular foundation"] = mae(P); print("foundation done", flush=True)
    (ROOT / "data/processed/foundation_strict_numbers.json").write_text(json.dumps(out, indent=1))
    E = ct.embeddings(ROOT, ROOT / "data" / "processed" / "embeddings_e5_cache.pkl"); pe, _ = ct.reduce(E, ROOT)
    G = gnn.run(f, m2, E, pe); out["gnn"] = mae(G); print("gnn done", flush=True)
    (ROOT / "data/processed/foundation_strict_numbers.json").write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
