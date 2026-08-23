"""Application entrypoint.

Alexis is a modular monolith: one deployable, with hard boundaries between the
catalog, playback, entitlement, watch-state and billing modules. Modules are
added as their slices land; this file wires them into a single FastAPI app.
"""

from fastapi import FastAPI

app = FastAPI(title="Alexis")


@app.get("/health")
def health() -> dict[str, str]:
    """Liveness probe. Used by docker-compose and by the nginx upstream check."""
    return {"status": "ok"}
