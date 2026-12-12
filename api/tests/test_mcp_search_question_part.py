import asyncio
from collections.abc import Callable
from functools import partial
from typing import Any

import pytest
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import Tool

from enums import QuestionPart
from routers import mcp_server as mcp_server_module

_PARAGRAPH_TOOL_NAMES = ("search_speeches", "search_report_matches")
_QUESTION_PART_PARAMETER = "question_part"
_QUESTION_PART_VALUES = ("question", "answer", "follow-up")


def _get_tool(tool_name: str) -> Tool:
    tools = asyncio.run(mcp_server_module.mcp_server.list_tools())
    return next(tool for tool in tools if tool.name == tool_name)


def _get_service_arguments(
    monkeypatch: pytest.MonkeyPatch, tool_name: str, question_part: QuestionPart
) -> tuple[Any, ...]:
    answers: list[tuple[Any, ...]] = []

    def record_service_call(
        get_response: partial, get_session_to_use: Callable, ctx: object
    ) -> str:
        answers.append(get_response.args)
        return ""

    monkeypatch.setattr(mcp_server_module, "_get_tool_answer", record_service_call)
    tool = getattr(mcp_server_module, tool_name)
    tool(None, question_part=question_part)
    return answers[0]


@pytest.mark.parametrize("tool_name", _PARAGRAPH_TOOL_NAMES)
def test_a_paragraph_search_tool_takes_the_question_part_as_a_named_string_enum(
    tool_name: str,
) -> None:
    parameter = _get_tool(tool_name).input_schema["properties"][
        _QUESTION_PART_PARAMETER
    ]

    assert parameter["anyOf"] == [
        {"type": "string", "enum": list(_QUESTION_PART_VALUES)},
        {"type": "null"},
    ]
    assert parameter["default"] is None
    assert parameter["description"] == mcp_server_module._QUESTION_PART_DESCRIPTION


def test_the_report_search_tool_takes_no_question_part() -> None:
    properties = _get_tool("search_reports").input_schema["properties"]

    assert _QUESTION_PART_PARAMETER not in properties


@pytest.mark.parametrize("tool_name", _PARAGRAPH_TOOL_NAMES)
@pytest.mark.parametrize("question_part", list(QuestionPart))
def test_a_paragraph_search_tool_hands_the_question_part_to_its_service(
    monkeypatch: pytest.MonkeyPatch, tool_name: str, question_part: QuestionPart
) -> None:
    service_arguments = _get_service_arguments(monkeypatch, tool_name, question_part)

    assert question_part in service_arguments


@pytest.mark.parametrize("tool_name", _PARAGRAPH_TOOL_NAMES)
def test_a_paragraph_search_tool_refuses_a_value_that_is_no_question_part(
    tool_name: str,
) -> None:
    with pytest.raises(ToolError):
        asyncio.run(
            mcp_server_module.mcp_server.call_tool(
                tool_name, {_QUESTION_PART_PARAMETER: "asked"}
            )
        )
