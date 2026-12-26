import json
import re
from typing import Any

import pytest

from main import app
from services.openapi import _get_uncached_public_openapi_schema
from settings import settings
from utils.api_docs_text import (
    ASKER_REPEAT_OF_DESCRIPTION,
    CONTINUED_REPORTS_DESCRIPTION,
)

_RELEASE_SETTING_NAMES = (
    "is_leave_endpoints_enabled",
    "is_report_link_endpoints_enabled",
    "is_attached_file_endpoints_enabled",
    "is_division_endpoint_enabled",
    "is_minutes_endpoint_enabled",
)
_HEADING_ORDER = (
    "search",
    "reports",
    "people",
    "sittings",
    "parliaments",
    "acts",
    "budgets",
    "divisions",
    "dissents",
    "minutes",
    "offices",
    "organisations",
    "archive",
    "updates",
)
_RELEASED_OPERATION_COUNT = 39
_HELD_FEATURE_STRINGS = (
    "seat.",
    "endpoint.not_found",
    "legislative_assembly.sitting_outside_terms",
    "sitemap.not_found",
)
_SCHEMA_REFERENCE_PATTERN = re.compile(r'"\$ref": "#/components/schemas/([^"]+)"')
_OPERATION_ID_PATTERN = re.compile(r"^[a-z][A-Za-z]+$")


def _get_public_schema(
    is_released: bool, monkeypatch: pytest.MonkeyPatch
) -> dict[str, Any]:
    for setting_name in _RELEASE_SETTING_NAMES:
        monkeypatch.setattr(settings, setting_name, is_released)
    return _get_uncached_public_openapi_schema(app, "")


def _get_operation_tags(schema: dict[str, Any]) -> set[str]:
    return {
        tag
        for path_item in schema["paths"].values()
        for operation in path_item.values()
        for tag in operation["tags"]
    }


def test_the_headings_follow_the_fixed_order(monkeypatch: pytest.MonkeyPatch) -> None:
    schema = _get_public_schema(True, monkeypatch)

    assert tuple(tag["name"] for tag in schema["tags"]) == _HEADING_ORDER
    assert sum(len(path_item) for path_item in schema["paths"].values()) == (
        _RELEASED_OPERATION_COUNT
    )


def test_every_heading_holds_an_operation_while_the_gates_are_closed(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    schema = _get_public_schema(False, monkeypatch)

    assert {tag["name"] for tag in schema["tags"]} == _get_operation_tags(schema)


def test_every_operation_has_a_short_id(monkeypatch: pytest.MonkeyPatch) -> None:
    schema = _get_public_schema(True, monkeypatch)

    operation_ids = [
        operation["operationId"]
        for path_item in schema["paths"].values()
        for operation in path_item.values()
    ]

    assert len(operation_ids) == _RELEASED_OPERATION_COUNT
    assert all(
        _OPERATION_ID_PATTERN.fullmatch(operation_id) for operation_id in operation_ids
    )
    assert len(set(operation_ids)) == len(operation_ids)


def test_the_document_names_no_error_code_of_a_held_feature(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    document_text = json.dumps(_get_public_schema(True, monkeypatch))

    assert [text for text in _HELD_FEATURE_STRINGS if text in document_text] == []


def test_every_schema_reference_has_a_schema(monkeypatch: pytest.MonkeyPatch) -> None:
    schema = _get_public_schema(True, monkeypatch)

    referenced_names = set(_SCHEMA_REFERENCE_PATTERN.findall(json.dumps(schema)))

    assert referenced_names <= set(schema["components"]["schemas"])


def test_only_a_422_answer_shows_an_error_body(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    schema = _get_public_schema(True, monkeypatch)

    status_codes_with_body = {
        status_code
        for path_item in schema["paths"].values()
        for operation in path_item.values()
        for status_code, response in operation["responses"].items()
        if status_code[0] in "45" and "content" in response
    }

    assert status_codes_with_body == {"422"}


def test_report_word_search_is_in_the_document(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    schema = _get_public_schema(True, monkeypatch)

    operation_ids = [
        operation["operationId"]
        for path_item in schema["paths"].values()
        for operation in path_item.values()
    ]

    assert "searchReportMatches" in operation_ids


def test_the_report_answer_documents_where_a_repeated_question_counts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    schemas = _get_public_schema(True, monkeypatch)["components"]["schemas"]

    asker_repeat_of = schemas["AskerData"]["properties"]["repeat_of"]
    continued_reports = schemas["GetReportResponse"]["properties"]["continued_reports"]
    assert asker_repeat_of["items"] == {"$ref": "#/components/schemas/AskerRepeatData"}
    assert "repeat_of" in schemas["AskerData"]["required"]
    assert asker_repeat_of["description"] == ASKER_REPEAT_OF_DESCRIPTION
    assert continued_reports["items"] == {
        "$ref": "#/components/schemas/ContinuedReportData"
    }
    assert "continued_reports" in schemas["GetReportResponse"]["required"]
    assert continued_reports["description"] == CONTINUED_REPORTS_DESCRIPTION
    assert schemas["AskerRepeatData"]["properties"]["kind"] == {
        "$ref": "#/components/schemas/RepeatKind"
    }
    assert schemas["RepeatKind"]["enum"] == [
        "DEFERRED",
        "WRITTEN_COPY",
        "CONTINUED",
        "FURTHER_INFORMATION",
        "TAKEN_IN_STATEMENT",
    ]
