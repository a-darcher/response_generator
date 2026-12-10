"""
preview
=======

Simulate a small set of trials for interactive inspection.
The web API renders what this returns.
"""


from dataclasses import dataclass

import numpy as np

from .generators import PoissonSpikeGenerator
from .params import SpikeParams, validate_n_trials


@dataclass
class PreviewResult:
    trials: list[np.ndarray]  # raster asset
    time: np.ndarray          # time axis for the rate function used to generate
    rate: np.ndarray          # rate function from which spikes were drawn


def simulate_preview(params: SpikeParams, n_trials: int, seed: int) -> PreviewResult:
    """
    Run the generator for n_trials and align everything to stimulus onset.
    Raises ValueError if params or n_trials are invalid.
    """
    errors = validate_n_trials(n_trials)
    if errors:
        raise ValueError(" ".join(errors))

    generator = PoissonSpikeGenerator.from_params(params, rng=np.random.default_rng(seed))
    raw = generator.generate(n_trials, squeeze=False)

    trials = [t - params.baseline_T for t in raw]
    time = np.arange(generator.r_t.size) * params.dt - params.baseline_T
    return PreviewResult(trials=trials, time=time, rate=generator.r_t)