"""FastAPI entrypoint: routes only, business logic lives in the service modules."""

from fastapi import FastAPI

app = FastAPI(title="Assistente Virtual — Academia Pulse")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
