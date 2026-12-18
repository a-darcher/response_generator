""" 
config
======

Configures the settings for runnining the response generator pipeline.

"""

from dataclasses import dataclass
from typing import Literal
from pathlib import Path

import yaml

from ..params import DEFAULT_SEED

Sampler = Literal["uniform", "exponential"]
ResponseMethod = Literal["linear_function", "gain_function", "threshold"]

@dataclass(frozen=True)
class SimulationConfig: 
    n_samples: int
    save_dir: Path
    save_language: str

    # baseline- or response-type
    response_type: str

    # trial params
    trial_range: int | tuple | list

    # time params
    baseline_T: float
    stimulus_T: float
    dt: float

    # response shape - beta params
    beta_a_range: tuple | list
    beta_multiplier_range: tuple | list

    # response duration params
    duration_range: float | tuple | list
    
    # delay in response onset param
    latency_range: float | tuple | list
    
    induce_refractory_period: bool

    # burst params
    include_bursts: bool = False
    burst_rate_baseline: float | bool = False
    burst_rate_factor:   float | bool = False
    burst_rate_response: float | bool = False
    burst_rate_baseline_scale: float | bool = False
    burst_rate_response_scale: float | bool = False
    burst_duration_lam: float | bool = False
    burst_response_time_factor: float | bool = False
    burst_alpha: float | bool = False
    burst_beta: float | bool = False
    burst_multiplier: float | bool = False

    # supplementary trials params
    generate_supplementary_trials: bool = False
    supplementary_default_count: int | bool = False

    seed: int = DEFAULT_SEED

    # baseline firing rate params
    baseline_threshold: int | bool = False
    baseline_scale: int | bool = False
    baseline_range: tuple | list | bool = False

    # peak response firing rate params
    response_fr_sampler: Sampler = "uniform"
    response_fr_method: ResponseMethod = "linear_function"

    response_fr_scale: float = 2
    response_fr_max: float | bool = False

    # gain response function: 
    gain_response_fixed: float | bool = False

    gain_response_y: float | bool = False
    gain_response_high: float | bool = False
    gain_response_e: float | bool = False 
    
    # linear response function
    linear_response_slope: float | bool = False
    linear_response_offset: float | bool = False

    # firing rate grid (grid_simulator only): [start, stop, step]
    fr_baseline_grid: tuple | list | bool = False
    fr_response_grid: tuple | list | bool = False

    @staticmethod
    def from_yaml(path: Path) -> "SimulationConfig":
        """Construct a SimulationConfig dataclass from a config file.

        Args:
            path (Path): path to the config file

        Returns:
            SimulationConfig: dataclass instance
        """
        with open(path, "r") as f:
            d = yaml.safe_load(f)
        
        d["save_dir"] = Path(d["save_dir"])
        return SimulationConfig(**d)
