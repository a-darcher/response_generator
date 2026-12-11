"""Preview API for the response_generator website.

Run locally from the repo root:
    pip install -e . -r web/api/requirements.txt
    uvicorn api.main:app --app-dir web --reload
"""

import logging

import numpy as np

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware

from response_generator.params import MAX_PREVIEW_TRIALS, validate_n_trials
from response_generator.preview import simulate_preview

from .render import render_preview
from .schemas import PreviewRequest, PreviewResponse, to_spike_params

log = logging.getLogger(__name__)

app = FastAPI(title="response_generator preview API")

app.add_middleware(
    GZipMiddleware,
    minimum_size=1024
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "https://a-darcher.github.io",
        "https://alanadarcher.com",
        "https://www.alanadarcher.com",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/defaults")
def defaults():
    """Initial values and limits for the website's inputs."""
    return {
        "values": PreviewRequest().model_dump(),
        "limits": {"max_n_trials": MAX_PREVIEW_TRIALS},
    }


@app.post("/preview", response_model=PreviewResponse)
def preview(req: PreviewRequest):
    params = to_spike_params(req)

    errors = params.validate() + validate_n_trials(req.n_trials)
    if errors:
        return PreviewResponse(ok=False, image_base64=None, warnings=errors)

    try:
        result = simulate_preview(params, n_trials=req.n_trials, seed=req.seed)
        image = render_preview(result, params)
    except ValueError as exc:
        return PreviewResponse(ok=False, image_base64=None, warnings=[str(exc)])
    except Exception as exc:
        log.exception("preview failed")
        raise HTTPException(status_code=500, detail=str(exc))

    return PreviewResponse(
        ok=True,
        image_base64=image,
        trial_activity=[np.round(t, 6).tolist() for t in result.trials],
        warnings=[],
    )