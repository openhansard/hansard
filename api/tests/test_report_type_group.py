import pytest
from sqlalchemy.dialects import postgresql
from sqlmodel import col

from crud.report import get_report_type_filter
from database.report import Report
from enums import ReportType, ReportTypeGroup, SearchReportType
from utils.report_type_group import get_report_types_in_group


def _get_filter_sql(report_type: SearchReportType) -> str:
    return str(
        get_report_type_filter(col(Report.report_type), report_type).compile(
            dialect=postgresql.dialect(), compile_kwargs={"literal_binds": True}
        )
    )


def test_every_report_type_is_in_one_group() -> None:
    grouped_report_types = [
        report_type
        for report_type_group in ReportTypeGroup
        for report_type in get_report_types_in_group(report_type_group)
    ]

    assert sorted(grouped_report_types) == sorted(ReportType)


@pytest.mark.parametrize("report_type_group", list(ReportTypeGroup))
def test_a_group_keeps_each_of_its_types(report_type_group: ReportTypeGroup) -> None:
    sql = _get_filter_sql(report_type_group)

    assert " IN (" in sql
    for report_type in get_report_types_in_group(report_type_group):
        assert f"'{report_type}'" in sql
    assert f"'{report_type_group}'" not in sql


def test_a_stored_type_keeps_that_type_only() -> None:
    assert _get_filter_sql(ReportType.BILL).endswith("= 'bill'")
