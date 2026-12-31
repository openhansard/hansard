import pytest
from sqlalchemy.dialects import postgresql

from database.report import Report
from utils.text_search import get_match_filter

_ROW_CHECK = " AND ts_match_vq("


def _get_match_statement(query: str) -> str:
    return str(
        get_match_filter(query, Report.title_tsv, Report.title).compile(  # type: ignore[arg-type]
            dialect=postgresql.dialect(),
            compile_kwargs={"literal_binds": True},
        )
    )


@pytest.mark.parametrize(
    "query", ["the -housing -tax*", "(the -housing) OR durian*", "the* -housing"]
)
def test_a_wildcard_search_asks_the_index_for_no_left_out_word(query: str) -> None:
    index_condition, row_check, checked_query = _get_match_statement(query).partition(
        _ROW_CHECK
    )

    assert "@@@" in index_condition
    assert "-housing" not in index_condition
    assert row_check and "-housing" in checked_query


def test_a_dropped_wildcard_alternative_asks_for_no_positive_word() -> None:
    statement = _get_match_statement('("IT" -housing) OR -tax*')

    assert "@@@" in statement
    assert _ROW_CHECK not in statement
