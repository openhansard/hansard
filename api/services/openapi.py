from pathlib import Path
from typing import Any, Optional

from fastapi import FastAPI
from fastapi.dependencies.models import Dependant
from fastapi.openapi.utils import get_openapi
from fastapi.routing import APIRoute, RouteContext, iter_route_contexts

from exceptions.endpoint import EndpointNotFoundException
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


def _get_servers(root_path: str) -> Optional[list[dict[str, str]]]:
    if root_path == "":
        return None
    return [{"url": root_path}]


def _get_uncached_public_openapi_schema(app: FastAPI, root_path: str) -> dict[str, Any]:
    return get_openapi(
        title=app.title,
        version=app.version,
        description=_GUIDE_PATH.read_text(),
        routes=[
            route_context
            for route_context in iter_route_contexts(app.routes)
            if _is_route_public(route_context)
        ],
        servers=_get_servers(root_path),
    )


# NOTE: the gates read settings, which change only on a restart, so one build per process follows them
def get_public_openapi_schema(app: FastAPI, root_path: str) -> dict[str, Any]:
    cached_schema = _root_path_to_cached_schema.get(root_path)
    if cached_schema is not None:
        return cached_schema
    uncached_schema = _get_uncached_public_openapi_schema(app, root_path)
    _root_path_to_cached_schema[root_path] = uncached_schema
    return uncached_schema
