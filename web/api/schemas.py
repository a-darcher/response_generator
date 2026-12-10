"""Request/response models for the preview API.

PreviewRequest is generated from SpikeParams, so field names, types and
defaults are defined once, in the library.
"""

from dataclasses import fields
from typing import get_type_hints

from pydantic import BaseModel, ConfigDict, create_model

from response_generator.params import SpikeParams

# Website-only settings (not properties of a unit, so not in SpikeParams)
PREVIEW_N_TRIALS = 25
PREVIEW_SEED = 11

_hints = get_type_hints(SpikeParams)
_param_fields = {f.name: (_hints[f.name], f.default) for f in fields(SpikeParams)}

PreviewRequest = create_model(
    "PreviewRequest",
    __config__=ConfigDict(extra="forbid"),
    n_trials=(int, PREVIEW_N_TRIALS),
    seed=(int, PREVIEW_SEED),
    **_param_fields,
)


def to_spike_params(req: BaseModel) -> SpikeParams:
    return SpikeParams(**req.model_dump(include=set(_param_fields)))


class PreviewResponse(BaseModel):
    ok: bool
    image_base64: str | None
    trial_activity: list[list[float]] | None = None
    warnings: list[str]