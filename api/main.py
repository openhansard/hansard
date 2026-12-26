from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from starlette.routing import Route

from middleware.client_address import ClientAddressMiddleware
from middleware.request_log import RequestLogMiddleware
from middleware.response_cache import ResponseCacheMiddleware
from routers import (
    act,
    attached_file,
    budget,
    coverage,
    dissent,
    division,
    embed,
    health,
    leave_period,
    minutes,
    office_ministry,
    openapi,
    organisation,
    parliament,
    person,
    person_bill,
    person_division,
    person_office,
    person_put_forward,
    refresh,
    report,
    report_link,
    search,
    search_count,
    seat,
    sitting,
)
from routers.mcp_server import MCP_PATH, mcp_endpoint, mcp_server
from settings import settings

_OPENAPI_URL = "/openapi.json"
_API_DOCS_PATH = "/docs"
_API_DOCS_DIRECTORY = Path(__file__).parent / "static" / "api-docs"
_ANY_METHOD_OR_HEADER = ("*",)
# NOTE: GET is left out so it answers 405, which the MCP spec allows; the SDK would hold a GET open as an event stream that a stateless server never writes to
_MCP_METHODS = ("POST", "DELETE")
GZIP_COMPRESSION_LEVEL = 4


# NOTE: Starlette does not run a mounted app's lifespan, so website.py enters this one for the container
@asynccontextmanager
async def _run_mcp_session_manager(_: FastAPI) -> AsyncIterator[None]:
    async with mcp_server.session_manager.run():
        yield


app = FastAPI(
    title="Open Hansard API",
    openapi_url=None if settings.is_public_mode else _OPENAPI_URL,
    lifespan=_run_mcp_session_manager,
)

# NOTE: level 4, not the default 9, because a long report then compresses in about 40% of the time for 6 to 9% more bytes
app.add_middleware(GZipMiddleware, compresslevel=GZIP_COMPRESSION_LEVEL)

app.add_middleware(ResponseCacheMiddleware)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.allowed_cors_origin],
    allow_methods=_ANY_METHOD_OR_HEADER,
    allow_headers=_ANY_METHOD_OR_HEADER,
)

app.add_middleware(ClientAddressMiddleware)

app.add_middleware(RequestLogMiddleware)

app.include_router(health.router)
app.include_router(embed.router)
app.include_router(report.router)
app.include_router(report_link.router)
app.include_router(sitting.router)
app.include_router(parliament.router)
app.include_router(person.router)
app.include_router(leave_period.router)
app.include_router(seat.router)
app.include_router(search.router)
app.include_router(coverage.router)
app.include_router(refresh.router)
app.include_router(search_count.router)
app.include_router(person_bill.router)
app.include_router(person_office.router)
app.include_router(person_put_forward.router)
app.include_router(person_division.router)
app.include_router(act.router)
app.include_router(office_ministry.router)
app.include_router(organisation.router)
app.include_router(attached_file.router)
app.include_router(division.router)
app.include_router(dissent.router)
app.include_router(minutes.router)
app.include_router(budget.router)
app.routes.append(Route(MCP_PATH, mcp_endpoint, methods=_MCP_METHODS))

if settings.is_public_mode:
    app.include_router(openapi.router)
    app.mount(
        _API_DOCS_PATH,
        StaticFiles(directory=_API_DOCS_DIRECTORY),
        name="api-docs",
    )
