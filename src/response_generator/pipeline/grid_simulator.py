"""
grid_simulator.py
===

simulate responsive units on a grid of (baseline FR, response FR) pairs,
using the remaining parameters from a config file. The grid includes negative responses
(response FR < baseline FR).

The grid is set by fr_baseline_grid and fr_response_grid ([start, stop, step]) in the config;
n_samples is set by the size of the grid.

Example Usage:
$ python3 -m response_generator.pipeline.grid_simulator --config configs/uniform_sampling_simulations/bursts/[5,15]_uniform_bursts.yaml

"""

from __future__ import annotations

import dataclasses
from pathlib import Path

import numpy as np

from ..plotting.config_plot import apply_style
from ..io.matlab import parse_save_by_language
from .config import SimulationConfig
from .simulator import ResponseSimulator, _parse_cli_args, _copy_config_file


class GridSimulator(ResponseSimulator): ## inheriting from main runner class 
    def __init__(self, cfg: SimulationConfig):
        baseline_frs = np.arange(*cfg.fr_baseline_grid)
        response_frs = np.arange(*cfg.fr_response_grid)
        self.fr_baseline, self.fr_response = [x.ravel() for x in np.meshgrid(baseline_frs, response_frs, indexing="ij")]

        cfg = dataclasses.replace(cfg, n_samples=len(self.fr_baseline))
        super().__init__(cfg)
        self.spike_rng = np.random.default_rng(seed=cfg.seed)
    def _handle_baseline_firing_rates(self):    
        return self.fr_baseline

    def _handle_response_type(self, n_trials_list, fr_baseline):
        _, beta_a_s, beta_b_s = super()._handle_response_type(n_trials_list, fr_baseline)
        return self.fr_response, beta_a_s, beta_b_s


def main(argv=None):
    args = _parse_cli_args(argv)
    cfg = SimulationConfig.from_yaml(args["config_path"])

    rs = GridSimulator(cfg)
    df = rs.run()

    config_fname = Path(args["config_path"]).name
    fname = f"{rs.cfg.response_type}_{rs.cfg.n_samples}samples_{config_fname}-grid-config_{rs.time_str}"
    parse_save_by_language(rs.cfg, rs.save_dir, df, fname)
    _copy_config_file(args["config_path"], rs.save_dir)

if __name__ == "__main__":
    apply_style()
    main()