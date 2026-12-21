"""Точка входа: uvicorn app.main:app"""
from __future__ import annotations

from contextlib import asynccontextmanager
from pathlib import Path
from urllib.parse import urlparse

from fastapi import FastAPI, Request
from fastapi.responses import PlainTextResponse
from fastapi.staticfiles import StaticFiles

from . import migrate
from .web import router
from .web_compat import router as compat_router



@asynccontextmanager
async def lifespan(_app: FastAPI):
    migrate.run()          # схема БД всегда актуальна при старте
    yield


app = FastAPI(title="Fatal Astro Map", docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(Path(__file__).parent / "static")), name="static")
app.include_router(router)
app.include_router(compat_router)


@app.middleware("http")
async def same_origin_posts(request: Request, call_next):
    """Защита от CSRF: POST принимаем только если Origin (или Referer) — наш же хост."""
    if request.method == "POST":
        origin = request.headers.get("origin") or request.headers.get("referer")
        if origin and urlparse(origin).netloc != request.headers.get("host"):
            return PlainTextResponse("Запрос с чужого сайта отклонён", status_code=403)
    return await call_next(request)
