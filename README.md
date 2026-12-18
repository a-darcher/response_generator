# response_generator

![badge](https://shieldcn.dev/badge/paper%20|-doi:%20xxx-E4A425.svg)
[![badge](https://shieldcn.dev/badge/live%20generator%20|-demo-DDCC92.svg)](https://alanadarcher.com/response_generator/)
[![badge](https://shieldcn.dev/badge/response%20tests%20|-repo-A5643B.svg)](https://github.com/BonnSpatialMemoryLab/Darcher_ConceptCellTests_2026)

Generate stimulus-aligned single-neuron spike trains with known ground truth values. 

`response_generator` simulates unit responses using an inhomogenous Poisson process for the purpose of testing and comparing methods for detecting stimulus-aligned responses. 

[Try it live!](https://alanadarcher.com/response_generator/)

## Controllable response features

The following elements of a stimulus-aligned unit responses can be varied:

- baseline firing rate [Hz]
- response firing rate [Hz]
- response latency [s]
- response duration [s]
- baseline window [s]
- stimulus window [s]
- refractoriness (on/off, strength)
- number of trials
- response rate curve 
- burstiness 

## Installation

Requires Python >= 3.11. 

```
git clone https://github.com/a-darcher/response_generator.git
cd response_generator
conda env create -f environment.yml
conda activate responsegen
```

## Simulate a single-unit response

```
import numpy as np
from response_generator.params import SpikeParams
from response_generator.generators import PoissonSpikeGenerator

params = SpikeParams(
    baseline_fr=5.0,    # Hz
    response_fr=20.0,   # Hz, peak
    latency=0.1,        # s after stimulus onset, start of the response
    duration=0.2,       # s, duration of the response period
    include_bursts=False,
)

generator = PoissonSpikeGenerator.from_params(params, rng=np.random.default_rng(73))
trials = generator.generate(n_trials=50, squeeze=False)  # list of spike-time arrays [s]
```

Produces a set of 50 simulated trials of spike trains. 

Each spike train runs from `0` to `baseline_T + stimulus_T` and stimulus "start" is at `baseline_T`. 

## Simulate a dataset

The primary purpose of `response_generator` is to simulate large sets of individually responsive and non-responsive units to check out the success and failure points of different response detection criteria. 

The codebase includes configuration files (`YAML`) through which parameter ranges can be set for generating sets of responses. To generate a dataset: 

```
python -m response_generator.pipeline.simulator --config configs/tests/example.yaml
```

or every config in a folder:

```
bash runner.sh configs/physiological_simulations/bursts
```

Example configuration files are given in `configs/`:

| folder | contents |
|---|---|
| `uniform_sampling_simulations` | response generated for each point in a grid of baseline and response firing rates spanning 0.1 to 49.1 Hz, in steps of 0.1 Hz. Remaining response properties are drawn from fixed ranges. Produces `Set 1` in the paper. |
| `physiological_simulations` | responses generated with properties sampled from physiologically-informed ranges. files are separated by trial-count range, responsive (`*_response.yaml`) and non-responsive (`*_baseline.yaml`) units. Produces `Set 2` in the paper. |
| `tests/` | an example config |

## Simulate datasets used in study

The following lines will reproduce the simulated responses used in [Darcher et al.](xxx) to compare response detection methods. By default, all results will be saved to `datasets/`. **Note: requires ~10 GB of disk space.**

`Set 1`:

```
bash runner_grid.sh configs/uniform_sampling_simulations/bursts   
bash runner_grid.sh configs/uniform_sampling_simulations/no_bursts    
```

`Set 2`:

```
bash runner.sh configs/physiological_simulations/bursts
bash runner.sh configs/physiological_simulations/no_bursts
```


## Output

Each run saves datasets to `<save_dir>/<response_type>_trials<trial_range>/`:
- `<name>.parquet` or `<name>.mat`: table with simulations. each simulated unit is saved here as a row, set by `save_language`:`"python", "matlab", "both"`
- `run_config.yaml`: saves a copy of the config used
- `example_responses/`: plots of the trial-count histogram for quick visual checks


Output table contents:
| column | description |
|---|---|
| `n_trials` | number of trials |
| `n_supp_trials` | number of supplementary trials |
| `response` | `"1"` for a responsive unit, `"0"` for a non-responsive one (stored as text) |
| `fr_baseline` | baseline firing rate [Hz] |
| `fr_response` | peak response firing rate [Hz]; equals `fr_baseline` for non-responsive units |
| `latency` | response onset after stimulus onset [s] |
| `duration` | response duration [s] |
| `time_baseline` | baseline window [s] |
| `time_stimulus` | stimulus window [s] |
| `refractory_period_induced` | `1` if refractoriness was applied, else `0` |
| `beta_a`, `beta_b` | Beta shape parameters of the response curve |
| `baseline_burst_rate` | burst rate outside the response [Hz] |
| `response_burst_rate` | burst rate during the response [Hz] |
| `burst_rate_factor` | scales the response burst rate with the response firing rate |
| `rasters` | spike times per trial [s], stimulus onset at 0 |
| `supp_rasters` | supplementary trials from the same unit, same format; only if `generate_supplementary_trials: true` |
 
In the `.mat` file these are fields of the struct `data`; `rasters` and
`supp_rasters` are cell arrays with one cell per unit.


## Repository layout
 
```
src/response_generator/   the package
  params.py               SpikeParams: parameters, defaults, validation
  generators.py           PoissonSpikeGenerator
  preview.py              small simulations for the web demo
  pipeline/               batch simulation from YAML configs
  io/                     saving to parquet / MATLAB
  plotting/               figure style and summary plots
  responses/              response detection tests
configs/                  dataset configs
web/api/                  FastAPI backend for the live demo
web/site/                 Docusaurus website (demo + How it works)
```
 
## License

Released under the MIT License. If you use the response simulator, please cite the accompanying paper.