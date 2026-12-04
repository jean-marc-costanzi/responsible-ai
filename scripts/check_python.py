#!/usr/bin/env python3
"""Check the Python packages and a small analysis in the Codespace."""
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pysam
import pytest

# Fictional GWAS-style data; no workshop data are needed.
data = pd.DataFrame({"position": [100, 200, 300], "p_value": [0.1, 0.01, 0.001]})
data["minus_log10_p"] = -np.log10(data["p_value"])
assert np.allclose(data["minus_log10_p"], [1, 2, 3])

with TemporaryDirectory() as directory:
    output = Path(directory) / "example.png"
    fig, ax = plt.subplots()
    ax.scatter(data["position"], data["minus_log10_p"])
    ax.set(xlabel="Position", ylabel="-log10(p)")
    fig.savefig(output)
    plt.close(fig)
    assert output.stat().st_size > 0

print("Python check passed: numpy, pandas, matplotlib, pysam and pytest are available;")
print("a small table was analysed and a test plot was created in a temporary directory.")
