"""Hash-based freeze guard for evaluation on held-out data."""

import hashlib
import json
from pathlib import Path

from .data import ROOT

ARTEFACTS = {
    "finder_params": "configs/finder_tuned.json",
    "trust_models": "models/trust.joblib",
    "unet_heatmap": "checkpoints/unet_heatmap_s0.pt",
    "unet_heatmap_s1": "checkpoints/unet_heatmap_s1.pt",
    "unet_heatmap_s2": "checkpoints/unet_heatmap_s2.pt",
    "unet_denoise": "checkpoints/unet_denoise_s0.pt",
}


def sha256(path):
    h = hashlib.sha256()
    with Path(path).open("rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def check_frozen():
    path = ROOT / "configs" / "frozen.json"
    if not path.exists():
        raise RuntimeError("Method not frozen: run scripts/freeze.py before held-out evaluation")
    frozen = json.loads(path.read_text())
    for k, rel in ARTEFACTS.items():
        if sha256(ROOT / rel) != frozen["artefacts"][k]:
            raise RuntimeError(f"Artefact {rel} changed after freezing; re-freeze and log a post-hoc change")
    return frozen
