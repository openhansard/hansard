from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI
from fastapi.dependencies.models import Dependant
from fastapi.openapi.utils import get_openapi
from fastapi.routing import APIRoute, RouteContext, iter_route_contexts

from exceptions.endpoint import EndpointNotFoundException
from utils.api_docs_text import (
    TAG_ACTS_DESCRIPTION,
    TAG_ARCHIVE_DESCRIPTION,
    TAG_DIVISIONS_DESCRIPTION,
    TAG_OFFICES_DESCRIPTION,
    TAG_PARLIAMENTS_DESCRIPTION,
    TAG_PEOPLE_DESCRIPTION,
    TAG_REPORTS_DESCRIPTION,
    TAG_SEARCH_DESCRIPTION,
    TAG_SITTINGS_DESCRIPTION,
    TAG_UPDATES_DESCRIPTION,
)
from utils.error_responses import get_error_component_schemas
from validators import unreleased_endpoint

_HEALTH_PATH = "/health"
_SEARCH_COUNTS_PATH = "/search-counts"
_GUIDE_PATH = Path(__file__).parent.parent / "static" / "api-docs-guide.md"

_root_path_to_cached_schema: dict[str, dict[str, Any]] = {}


def _is_dependency_gate_open(dependant: Dependant) -> bool:
    if dependant.call is None:
        return True
    if dependant.call.__module__ != unreleased_endpoint.__name__:
        return True
    try:
        dependant.call()
    except EndpointNotFoundException:
        return False
    return True


def _is_dependant_released(dependant: Dependant) -> bool:
    return all(
        _is_dependency_gate_open(dependency) and _is_dependant_released(dependency)
        for dependency in dependant.dependencies
    )


def _is_route_public(route_context: RouteContext) -> bool:
    if not isinstance(route_context.original_route, APIRoute):
        return False
    if route_context.path == _HEALTH_PATH:
        return False
    if route_context.path == _SEARCH_COUNTS_PATH:
        return False
    return _is_dependant_released(route_context.dependant)


def _get_tag_description(tag: str) -> str:
    if tag == "search":
        return TAG_SEARCH_DESCRIPTION
    if tag == "reports":
        return TAG_REPORTS_DESCRIPTION
    if tag == "people":
        return TAG_PEOPLE_DESCRIPTION
    if tag == "sittings":
        return TAG_SITTINGS_DESCRIPTION
    if tag == "parliaments":
        return TAG_PARLIAMENTS_DESCRIPTION
    if tag == "acts":
        return TAG_ACTS_DESCRIPTION
    if tag == "divisions":
        return TAG_DIVISIONS_DESCRIPTION
    if tag == "offices":
        return TAG_OFFICES_DESCRIPTION
    if tag == "archive":
        return TAG_ARCHIVE_DESCRIPTION
    if tag == "updates":
        return TAG_UPDATES_DESCRIPTION
    return ""


def _get_public_tags(route_contexts: list[RouteContext]) -> list[dict[str, str]]:
    heading_order = (
        "search",
        "reports",
        "people",
        "sittings",
        "parliaments",
        "acts",
        "divisions",
        "offices",
        "archive",
        "updates",
    )
    public_tags = dict.fromkeys(
        str(tag)
        for route_context in route_contexts
        if isinstance(route_context.original_route, APIRoute)
        and route_context.original_route.include_in_schema
        for tag in route_context.original_route.tags
    )
    return [
        {"name": tag, "description": _get_tag_description(tag)}
        for tag in (
            *(tag for tag in heading_order if tag in public_tags),
            *(tag for tag in public_tags if tag not in heading_order),
        )
    ]


def _get_servers(root_path: str) -> Optional[list[dict[str, str]]]:
    if root_path == "":
        return None
    return [{"url": root_path}]


def _get_uncached_public_openapi_schema(app: FastAPI, root_path: str) -> dict[str, Any]:
    public_route_contexts = [
        route_context
        for route_context in iter_route_contexts(app.routes)
        if _is_route_public(route_context)
    ]
    public_schema = get_openapi(
        title=app.title,
        version=app.version,
        description=_GUIDE_PATH.read_text(),
        routes=public_route_contexts,
        tags=_get_public_tags(public_route_contexts),
        servers=_get_servers(root_path),
    )
    public_schema["components"]["schemas"].update(get_error_component_schemas())
    return public_schema


# NOTE: the gates read settings, which change only on a restart, so one build per process follows them
def get_public_openapi_schema(app: FastAPI, root_path: str) -> dict[str, Any]:
    cached_schema = _root_path_to_cached_schema.get(root_path)
    if cached_schema is not None:
        return cached_schema
    uncached_schema = _get_uncached_public_openapi_schema(app, root_path)
    _root_path_to_cached_schema[root_path] = uncached_schema
    return uncached_schema
