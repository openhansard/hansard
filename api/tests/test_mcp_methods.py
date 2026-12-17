import asyncio
import json

import anyio
import pytest
from fastapi import status
from starlette.types import Message

from main import app
from routers.mcp_server import MCP_PATH, mcp_server

_RESPONSE_START_TIMEOUT_SECONDS = 10
_HOST_HEADER = (b"host", b"127.0.0.1:8000")
_EVENT_STREAM_ACCEPT_HEADER = (b"accept", b"text/event-stream")
_JSON_AND_EVENT_STREAM_ACCEPT_HEADER = (
    b"accept",
    b"application/json, text/event-stream",
)
_JSON_CONTENT_TYPE_HEADER = (b"content-type", b"application/json")
_TOOLS_LIST_BODY = json.dumps(
    {"jsonrpc": "2.0", "id": 1, "method": "tools/list"}
).encode()


def _get_header(response_start: Message, header_name: bytes) -> str:
    return next(
        value.decode("latin-1")
        for name, value in response_start["headers"]
        if name == header_name
    )


async def _get_response_start(
    method: str, headers: list[tuple[bytes, bytes]], body: bytes
) -> Message:
    request_messages = [{"type": "http.request", "body": body, "more_body": False}]
    response_starts: list[Message] = []
    is_response_started = anyio.Event()

    async def receive() -> Message:
        if len(request_messages) > 0:
            return request_messages.pop()
        await anyio.sleep_forever()
        return {"type": "http.disconnect"}

    async def send(message: Message) -> None:
        if message["type"] == "http.response.start":
            response_starts.append(message)
            is_response_started.set()

    scope = {
        "type": "http",
        "asgi": {"version": "3.0"},
        "http_version": "1.1",
        "method": method,
        "scheme": "http",
        "path": MCP_PATH,
        "raw_path": MCP_PATH.encode(),
        "root_path": "",
        "query_string": b"",
        "headers": headers,
        "client": ("127.0.0.1", 50000),
        "server": ("127.0.0.1", 8000),
    }
    async with anyio.create_task_group() as task_group:
        task_group.start_soon(app, scope, receive, send)
        with anyio.fail_after(_RESPONSE_START_TIMEOUT_SECONDS):
            await is_response_started.wait()
        task_group.cancel_scope.cancel()
    return response_starts[0]


async def _get_method_to_response_start() -> dict[str, Message]:
    async with app.router.lifespan_context(app):
        return {
            "GET": await _get_response_start(
                "GET", [_HOST_HEADER, _EVENT_STREAM_ACCEPT_HEADER], b""
            ),
            "POST": await _get_response_start(
                "POST",
                [
                    _HOST_HEADER,
                    _JSON_AND_EVENT_STREAM_ACCEPT_HEADER,
                    _JSON_CONTENT_TYPE_HEADER,
                ],
                _TOOLS_LIST_BODY,
            ),
            "DELETE": await _get_response_start("DELETE", [_HOST_HEADER], b""),
        }


@pytest.fixture(scope="module")
def method_to_response_start() -> dict[str, Message]:
    return asyncio.run(_get_method_to_response_start())


def test_a_get_that_accepts_an_event_stream_answers_405_with_the_allowed_methods(
    method_to_response_start: dict[str, Message],
) -> None:
    response_start = method_to_response_start["GET"]

    assert response_start["status"] == status.HTTP_405_METHOD_NOT_ALLOWED
    assert set(_get_header(response_start, b"allow").split(", ")) == {
        "POST",
        "DELETE",
    }


def test_a_post_still_reaches_the_server_and_answers_json(
    method_to_response_start: dict[str, Message],
) -> None:
    response_start = method_to_response_start["POST"]

    assert response_start["status"] == status.HTTP_200_OK
    assert _get_header(response_start, b"content-type") == "application/json"


def test_a_delete_still_reaches_the_server_and_answers_405(
    method_to_response_start: dict[str, Message],
) -> None:
    response_start = method_to_response_start["DELETE"]

    assert response_start["status"] == status.HTTP_405_METHOD_NOT_ALLOWED
    assert all(name != b"allow" for name, _ in response_start["headers"])


def test_every_tool_argument_has_a_description() -> None:
    tools = asyncio.run(mcp_server.list_tools())

    undescribed_arguments = [
        f"{tool.name}.{argument_name}"
        for tool in tools
        for argument_name, schema in tool.input_schema["properties"].items()
        if not schema.get("description")
    ]

    assert undescribed_arguments == []
