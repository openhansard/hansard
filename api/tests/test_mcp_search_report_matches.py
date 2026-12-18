import asyncio

from mcp_types import Tool

from routers import mcp_server as mcp_server_module

_TOOL_NAME = "search_report_matches"


def _get_tool() -> Tool:
    tools = asyncio.run(mcp_server_module.mcp_server.list_tools())
    return next(tool for tool in tools if tool.name == _TOOL_NAME)


def test_the_tool_is_listed_with_its_title_and_read_only_annotations() -> None:
    tool = _get_tool()

    assert tool.title == mcp_server_module._SEARCH_REPORT_MATCHES_TITLE
    assert tool.description == mcp_server_module._SEARCH_REPORT_MATCHES_DESCRIPTION
    assert tool.annotations is not None
    assert tool.annotations.title == tool.title
    assert tool.annotations.read_only_hint is True
    assert tool.annotations.destructive_hint is False


def test_the_tool_takes_the_endpoint_parameters_and_sorts_by_relevance() -> None:
    properties = _get_tool().input_schema["properties"]

    assert set(properties) == {
        "query",
        "parliament_number",
        "date_from",
        "date_to",
        "report_type",
        "person_id",
        "act_sso_code",
        "ministry_slug",
        "asked_by_person_id",
        "sort",
        "page",
        "page_size",
    }
    assert properties["sort"]["default"] == "relevance"
    assert properties["sort"]["type"] == "string"
