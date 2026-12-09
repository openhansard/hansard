from pathlib import Path
from typing import Any

from fastapi import APIRouter, Request
from fastapi.responses import FileResponse

from services import openapi as openapi_service

_ROOT_PATH_KEY = "root_path"
_API_DOCS_PAGE_PATH = Path(__file__).parent.parent / "static" / "api-docs.html"

router = APIRouter(tags=["openapi"])


@router.get("/openapi.json", include_in_schema=False)
def get_public_openapi_schema(request: Request) -> dict[str, Any]:
    return openapi_service.get_public_openapi_schema(
        request.app, request.scope.get(_ROOT_PATH_KEY, "").rstrip("/")
    )


# NOTE: the page's links are relative to /docs with no trailing slash, so it is a route of its own and not the index of the static mount
@router.get("/docs", include_in_schema=False)
def get_api_docs_page() -> FileResponse:
    return FileResponse(_API_DOCS_PAGE_PATH)
