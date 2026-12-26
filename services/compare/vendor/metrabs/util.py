"""Local stand-in for the original ``util.py`` and posepile's ``JointInfo``.

Holds the model's settings and the few joint fields the vendored code reads.
"""

import types

import numpy as np
import yaml

_cfg = None


def get_config(path=None):
    """The model's settings. The first call names the file; later ones reuse it."""
    global _cfg
    if _cfg is None:
        with open(path, encoding="utf-8") as file:
            _cfg = types.SimpleNamespace(**yaml.safe_load(file))
    return _cfg


class JointInfo:
    def __init__(self, names, edges):
        self.names = [str(name) for name in names]
        self.n_joints = len(self.names)
        self.stick_figure_edges = [(int(a), int(b)) for a, b in edges]
        index = {name: i for i, name in enumerate(self.names)}
        # Only matters for mirrored test-time copies (num_aug > 1), which we never use.
        other = {"l": "r", "r": "l"}
        self.mirror_mapping = np.array(
            [index.get(other.get(n[0], n[0]) + n[1:], i) for i, n in enumerate(self.names)]
        )
