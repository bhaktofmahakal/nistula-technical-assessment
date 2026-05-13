import logging

from fastapi import FastAPI

from src.routers.webhook import router as webhook_router

logger = logging.getLogger("uvicorn.error")
app = FastAPI()


@app.on_event("startup")
async def on_startup() -> None:
    logger.info("Nistula webhook service started.")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(webhook_router)
