from starlette.types import ASGIApp, Receive, Scope, Send

from database.engine import hold_connection_slot


# NOTE: for the MCP endpoint, whose tools open their sessions inside a worker thread, where they cannot wait for a slot without holding the thread
class ConnectionSlotMiddleware:
    def __init__(self, app: ASGIApp):
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        async with hold_connection_slot():
            await self.app(scope, receive, send)
