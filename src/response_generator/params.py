"""
params 

=======

Pulls together all parameter-related information for generating for the online content. 

"""

from dataclasses import dataclass, asdict, replace

DEFAULT_SEED = 73

_EPS = 1e-9

MAX_PREVIEW_TRIALS = 500 # check if this bricks the render -- student used 10k and swamped the mem

@dataclass(frozen=True)
class SpikeParams: 
    # firing rates, in Hz
    baseline_fr: float = 5.0
    response_fr: float = 20.0

    # response timing, in seconds
    latency: float = 0.1
    duration: float = 0.2

    # trial timing, in seconds
    baseline_T: float = 1.0
    stimulus_T: float = 1.0
    dt: float = 0.001

    #refractoriness (gamma-renewal thinning: every kappa-th spike kept)
    induce_refractory_period: bool = True
    kappa: int = 4

    # response shape params, Beta(a,b) specifies the pdf over the response window
    a: float | None = 2.0
    b: float | None = 5.0

    # burst params
    include_bursts: bool = True
    burst_rate_baseline: float = 1.0
    burst_rate_response: float = 2.0
    burst_rate_factor: float = 0.25   # R_r = r + factor * FR_r
    burst_duration_lam: float = 20.0  # mean burst duration, ms
    burst_alpha: float = 2.0
    burst_beta: float = 2.0
    burst_multiplier: float = 2.0

    def validate(self) -> list[str]:
        errors: list[str] = []

        if self.baseline_fr < 0:
            errors.append("Baseline firing rate must be non-negative.")
        if self.response_fr < 0:
            errors.append("Response firing rate must be non-negative.")
        if self.induce_refractory_period and self.baseline_fr <= 0:
            errors.append("Baseline firing rate must be positive when the refractory period is on.")

        if self.baseline_T <= 0:
            errors.append("Baseline window must be positive.")
        if self.stimulus_T <= 0:
            errors.append("Stimulus window must be positive.")
        if self.dt <= 0:
            errors.append("dt must be positive.")

        if self.latency < 0:
            errors.append("Latency must be non-negative.")
        if self.duration <= 0:
            errors.append("Duration must be positive.")
        if self.latency > self.stimulus_T + _EPS:
            errors.append("Latency cannot exceed stimulus window.")
        if self.latency + self.duration > self.stimulus_T + _EPS:
            errors.append("Latency + duration cannot exceed stimulus window.")

        if self.kappa < 1:
            errors.append("kappa must be at least 1.")

        if (self.a is None) != (self.b is None):
            errors.append("Beta shape needs both a and b, or neither.")
        if self.a is not None and self.a <= 0:
            errors.append("Beta a must be positive.")
        if self.b is not None and self.b <= 0:
            errors.append("Beta b must be positive.")

        if self.include_bursts:
            if self.burst_rate_baseline < 0:
                errors.append("Burst baseline rate must be non-negative.")
            if self.burst_rate_response < 0:
                errors.append("Burst response rate must be non-negative.")
            if self.burst_rate_factor < 0:
                errors.append("Burst rate factor must be non-negative.")
            if self.burst_duration_lam <= 0:
                errors.append("Burst duration λ must be positive.")
            if self.burst_alpha <= 0 or self.burst_beta <= 0:
                errors.append("Burst shape parameters must be positive.")
            if self.burst_multiplier <= 0:
                errors.append("Burst multiplier must be positive.")

        return errors

    def check(self) -> "SpikeParams":
        errors = self.validate()
        if errors:
            raise ValueError("Invalid SpikeParams: " + " ".join(errors))
        return self

    def to_dict(self) -> dict:
        return asdict(self)

    def with_(self, **changes) -> "SpikeParams":
        return replace(self, **changes)

def validate_n_trials(n_trials: int, max_trials: int = MAX_PREVIEW_TRIALS) -> list[str]:    
    errors = []
    if n_trials < 1:
        errors.append("Number of trials must be at least 1.")
    if n_trials > max_trials:
        errors.append(f"Number of trials cannot exceed {max_trials}.")
    return errors