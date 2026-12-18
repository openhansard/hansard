import asyncio
import logging
from contextlib import nullcontext

import pytest
import uvicorn
from fastapi import FastAPI
from fastapi.testclient import TestClient

_ACCESS_LOGGER_NAME = "uvicorn.access"


async def _run_lifespan(app: FastAPI) -> None:
    async with app.router.lifespan_context(app):
        pass


def test_the_access_log_is_off_once_the_website_has_started(
    website_client: TestClient, monkeypatch: pytest.MonkeyPatch
) -> None:
    import website

    access_logger = logging.getLogger(_ACCESS_LOGGER_NAME)
    monkeypatch.setattr(access_logger, "handlers", list(access_logger.handlers))
    monkeypatch.setattr(access_logger, "propagate", access_logger.propagate)
    monkeypatch.setattr(
        website,
        "fill_coverage_parliament_person_ministry_and_sitemap_caches_after_each_refresh",
        lambda: None,
    )
    monkeypatch.setattr(
        website.api_app.router, "lifespan_context", lambda _: nullcontext()
    )
    uvicorn.Config(app=website.app)
    assert access_logger.hasHandlers()

    asyncio.run(_run_lifespan(website.app))

    assert not access_logger.hasHandlers()
