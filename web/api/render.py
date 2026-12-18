"""Draw the two-panel preview figure as a base64 PNG for the website.

Code to modify the appearance of the plotted simulation in the live demo.

"""

import base64
import io

import numpy as np
import matplotlib

matplotlib.use("Agg")  # no display on the server
import matplotlib.pyplot as plt

from response_generator.params import SpikeParams
from response_generator.preview import PreviewResult


def _fig_to_base64_png(fig) -> str:
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=150)
    plt.close(fig)
    return base64.b64encode(buf.getvalue()).decode("utf-8")


def render_preview(result: PreviewResult, params: SpikeParams) -> str:
    n_trials = len(result.trials)
    fig, axes = plt.subplots(2, 1, figsize=(8, 10), height_ratios=[2, 1], 
                             gridspec_kw={"hspace": 0.4})
    fig.subplots_adjust(left=0.1, right=0.97, top=0.96, bottom=0.08, hspace=0.4)

    # raster
    ax = axes[0]
    #ax.eventplot(result.trials)
    counts = [len(t) for t in result.trials]
    x = np.concatenate(result.trials) if sum(counts) else np.empty(0)
    y = np.repeat(np.arange(n_trials), counts)
    ax.vlines(x, y - 0.5, y + 0.5, color="C0", linewidth=1.5)
    ax.vlines(0, ymin=-0.5, ymax=n_trials - 0.5,
              color="darkgoldenrod", linestyle="--", label="Stimulus onset")
    ax.set_title("Trial-wise spiking activity")
    ax.set_xlabel("Time [s]\nsimulated stimulus onset at t = 0")
    ax.set_ylabel("Trials")
    ax.set_yticks([])
    for side in ("top", "right", "left"):
        ax.spines[side].set_visible(False)

    # rate function
    ax = axes[1]
    ax.plot(result.time, result.rate)
    ax.hlines(y=params.baseline_fr, xmin=-params.baseline_T, xmax=params.stimulus_T,
              color="olive", linestyle="--", alpha=0.5, label="Baseline firing rate")
    ax.vlines(0, ymin=params.baseline_fr, ymax=params.response_fr,
              color="darkgoldenrod", linestyle="--", label="Stimulus onset")
    ax.legend(frameon=False)
    ax.set_title("Rate function used to produce spiking activity")
    ax.set_xlabel("Time [s]\nsimulated stimulus onset at t = 0")
    ax.set_ylabel("Input Firing Rate [Hz]")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)

    #fig.tight_layout()
    return _fig_to_base64_png(fig)