from contextvars import ContextVar

from starlette.types import ASGIApp, Receive, Scope, Send

_HTTP_SCOPE_TYPE = "http"
_HEADERS_KEY = "headers"
_CLIENT_KEY = "client"
# NOTE: App Platform's edge writes the visitor's address here; X-Forwarded-For holds the edge's own address, and uvicorn trusts neither from a non-loopback peer
_CONNECTING_ADDRESS_HEADER = b"do-connecting-ip"
_HEADER_ENCODING = "latin-1"
_MAX_CLIENT_ADDRESS_LENGTH = 45
_UNKNOWN_CLIENT_ADDRESS = ""

_client_address: ContextVar[str] = ContextVar(
    "client_address", default=_UNKNOWN_CLIENT_ADDRESS
)


def _get_scope_client_address(scope: Scope) -> str:
    for header_name, header_value in scope[_HEADERS_KEY]:
        if header_name == _CONNECTING_ADDRESS_HEADER:
            return header_value.decode(_HEADER_ENCODING).strip()[
                :_MAX_CLIENT_ADDRESS_LENGTH
            ]
    client = scope.get(_CLIENT_KEY)
    if client is None:
        return _UNKNOWN_CLIENT_ADDRESS
    return client[0]


def get_client_address() -> str:
    return _client_address.get()


class ClientAddressMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != _HTTP_SCOPE_TYPE:
            await self.app(scope, receive, send)
            return
        client_address_token = _client_address.set(_get_scope_client_address(scope))
        try:
            await self.app(scope, receive, send)
        finally:
            _client_address.reset(client_address_token)
