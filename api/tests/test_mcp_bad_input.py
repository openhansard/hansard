import asyncio
import json
from contextvars import copy_context
from datetime import date
from types import SimpleNamespace
from typing import Any, cast

import pytest
from mcp.server.mcpserver import Context
from mcp.server.mcpserver.exceptions import ToolError
from mcp_types import CallToolResult, TextContent

from crud.membership import CRUDMembership
from crud.person import CRUDPerson
from middleware.mcp_request_context import REQUEST_CONTEXT_SCOPE_KEY
from routers import mcp_server as mcp_server_module
from schemas.parliament import GetAllParliamentsResponse, ParliamentData
from schemas.person import GetAllPersonsResponse
from schemas.search import SearchReportsResponse
from services import parliament as parliament_service
from services import person as person_service
from services import search as search_service

_STORED_PARLIAMENT_NUMBER = 14
_UNKNOWN_PARLIAMENT_NUMBER = 99
_UNKNOWN_PERSON_ID = 999_999
_EARLIER_DATE = "2020-01-01"
_LATER_DATE = "2021-01-01"


def _call_tool(name: str, arguments: dict[str, Any]) -> str:
    scope = {REQUEST_CONTEXT_SCOPE_KEY: copy_context()}
    context = SimpleNamespace(
        request_context=SimpleNamespace(request=SimpleNamespace(scope=scope))
    )
    result = asyncio.run(
        mcp_server_module.mcp_server.call_tool(name, arguments, cast(Context, context))
    )
    assert isinstance(result, CallToolResult)
    content = result.content[0]
    assert isinstance(content, TextContent)
    return content.text


@pytest.fixture(autouse=True)
def stored_parliament(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(
        parliament_service,
        "_cached_all_parliaments",
        GetAllParliamentsResponse(
            parliaments=[
                ParliamentData(
                    parliament_number=_STORED_PARLIAMENT_NUMBER,
                    sitting_count=1,
                    report_count=1,
                    text_report_count=1,
                    first_sitting_date=date(2020, 8, 24),
                    last_sitting_date=date(2025, 4, 8),
                )
            ],
            legislative_assemblies=[],
        ),
    )


@pytest.mark.parametrize(
    ("name", "arguments", "unknown_name"),
    [
        ("search_speeches", {"query": "rent", "start_date": "x"}, "start_date"),
        ("get_person_reports", {"person_id": 1, "filter": "asked"}, "filter"),
        ("get_all_acts", {"year": 2020}, "year"),
    ],
)
def test_a_parameter_the_tool_does_not_know_is_refused(
    name: str, arguments: dict[str, Any], unknown_name: str
) -> None:
    with pytest.raises(ToolError, match=f"Unknown parameter: {unknown_name}. {name}"):
        _call_tool(name, arguments)


@pytest.mark.parametrize(
    "name", ["search_speeches", "search_reports", "search_report_matches"]
)
def test_a_start_date_after_the_end_date_is_refused(name: str) -> None:
    with pytest.raises(ToolError, match="date_from is after date_to."):
        _call_tool(name, {"date_from": _LATER_DATE, "date_to": _EARLIER_DATE})


@pytest.mark.parametrize(
    "name",
    ["search_speeches", "search_reports", "search_report_matches", "get_all_persons"],
)
def test_an_unknown_parliament_is_refused(name: str) -> None:
    with pytest.raises(ToolError, match="Parliament not found."):
        _call_tool(name, {"parliament_number": _UNKNOWN_PARLIAMENT_NUMBER})


@pytest.mark.parametrize("name", ["search_speeches", "search_report_matches"])
def test_an_unknown_person_is_refused(
    monkeypatch: pytest.MonkeyPatch, name: str
) -> None:
    monkeypatch.setattr(CRUDPerson, "get", lambda *_: None)

    with pytest.raises(ToolError, match="Person not found."):
        _call_tool(name, {"person_id": _UNKNOWN_PERSON_ID})


@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        ({"party": "No Such Party"}, "Party not found."),
        ({"constituency": "No Such Seat"}, "Constituency not found."),
    ],
)
def test_an_unknown_party_or_constituency_is_refused(
    monkeypatch: pytest.MonkeyPatch, arguments: dict[str, str], message: str
) -> None:
    monkeypatch.setattr(CRUDMembership, "get_all_filtered", lambda *_: [])

    with pytest.raises(ToolError, match=message):
        _call_tool("get_all_persons", arguments)


def test_stored_filters_that_match_nothing_together_answer_an_empty_list(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(CRUDMembership, "get_all_filtered", lambda *_: [object()])
    monkeypatch.setattr(
        person_service,
        "get_all_persons",
        lambda *_: GetAllPersonsResponse(persons=[]),
    )

    answer = _call_tool(
        "get_all_persons",
        {"parliament_number": _STORED_PARLIAMENT_NUMBER, "party": "PAP"},
    )

    assert json.loads(answer) == {"persons": []}


def test_one_date_for_both_ends_and_a_stored_parliament_reach_the_search(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        search_service,
        "search_reports",
        lambda *_: SearchReportsResponse(
            results=[],
            page=1,
            page_size=20,
            has_next_page=False,
            total_count=0,
            is_total_capped=False,
            added_forms=[],
        ),
    )

    answer = _call_tool(
        "search_reports",
        {
            "parliament_number": _STORED_PARLIAMENT_NUMBER,
            "date_from": _EARLIER_DATE,
            "date_to": _EARLIER_DATE,
        },
    )

    assert json.loads(answer)["results"] == []
