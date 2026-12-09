from contextvars import copy_context

from starlette.types import ASGIApp, Receive, Scope, Send

_HTTP_SCOPE_TYPE = "http"
REQUEST_CONTEXT_SCOPE_KEY = "mcp_request_context"


# NOTE: the SDK runs every tool call in a task its session manager started at startup, so a context variable the middleware in front of the app set for this request is not visible there; the tool runs its service inside this copy instead
class McpRequestContextMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] == _HTTP_SCOPE_TYPE:
            scope[REQUEST_CONTEXT_SCOPE_KEY] = copy_context()
        await self.app(scope, receive, send)
