import gc
import logging
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from threading import Thread

from fastapi import FastAPI
from fastapi.middleware.gzip import GZipMiddleware

from main import GZIP_COMPRESSION_LEVEL
from main import app as api_app
from middleware.basic_auth import BasicAuthMiddleware
from middleware.cache_fill import (
    fill_coverage_parliament_ministry_and_sitemap_caches_after_each_refresh,
)
from middleware.client_address import ClientAddressMiddleware
from middleware.frontend import FrontendFiles
from middleware.page_redirect import PageRedirectMiddleware
from middleware.security_headers import SecurityHeadersMiddleware
from middleware.takedown import TakedownMiddleware
from routers import embed, person_feed, sitemap
from settings import WebsiteSettings

_ACCESS_LOGGER_NAME = "uvicorn.access"

website_settings = WebsiteSettings()


# NOTE: uvicorn's access log would write every request's path and query string, search words included, to the platform log; it is turned off at startup, not at import, because uvicorn configures its loggers after `fastapi run` has imported this module
def _turn_off_access_log() -> None:
    access_logger = logging.getLogger(_ACCESS_LOGGER_NAME)
    access_logger.handlers = []
    access_logger.propagate = False


# NOTE: the fill runs on a thread so the platform's health check never waits for it; the lifespan is here, not in main.py, because Starlette does not run a mounted app's lifespan, which is also why it enters the API app's own
@asynccontextmanager
async def _fill_caches_at_startup(_: FastAPI) -> AsyncIterator[None]:
    _turn_off_access_log()
    # NOTE: a full collection fires on about 1 request in 20 and scans every object made at startup; freezing moves them out of the collector, and the pause falls from 25.7 to 1.9 ms
    gc.freeze()
    Thread(
        target=fill_coverage_parliament_ministry_and_sitemap_caches_after_each_refresh,
        daemon=True,
    ).start()
    async with api_app.router.lifespan_context(api_app):
        yield


app = FastAPI(
    docs_url=None,
    redoc_url=None,
    openapi_url=None,
    lifespan=_fill_caches_at_startup,
)

app.add_middleware(
    TakedownMiddleware,
    frontend_dist_path=website_settings.frontend_dist_path,
)

app.add_middleware(PageRedirectMiddleware)

if not website_settings.is_public_mode:
    app.add_middleware(
        BasicAuthMiddleware,
        username=website_settings.basic_auth_username,
        password=website_settings.basic_auth_password,
    )

app.add_middleware(GZipMiddleware, compresslevel=GZIP_COMPRESSION_LEVEL)

app.add_middleware(SecurityHeadersMiddleware)

app.add_middleware(ClientAddressMiddleware)

app.include_router(sitemap.router)
app.include_router(embed.router)
app.include_router(person_feed.router)
app.mount("/api", api_app)
app.mount(
    "/",
    FrontendFiles(
        directory=website_settings.frontend_dist_path,
        site_url=website_settings.site_url,
    ),
    name="frontend",
)
