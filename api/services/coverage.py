from datetime import date, datetime, timezone
from typing import Optional

from psycopg.errors import InsufficientPrivilege, UndefinedTable
from pydantic import ValidationError
from sqlalchemy.exc import OperationalError, ProgrammingError
from sqlmodel import Session

from crud.membership import CRUDMembership
from crud.person import CRUDPerson
from crud.refresh_run import CRUDRefreshRun
from crud.report import CRUDReport
from crud.sitting import CRUDSitting
from crud.speech import CRUDSpeech
from enums import RefreshRunStatus, ReportType
from schemas.coverage import (
    AttributionFiguresData,
    GetCoverageResponse,
    ParliamentGroupFiguresData,
)
from schemas.refresh import RefreshRunFiguresData, RefreshRunGroupData
from utils.parliament_group import (
    get_first_parliament_number,
    get_last_parliament_number,
)
from utils.singapore_date import get_singapore_date
from utils.sitting_date import get_date_from_datetime

_FIGURES_JSON_TYPE = "object"
# NOTE: the first sitting of the Parliament website's newer system, which publishes assent records with no text; the app's TEXTLESS_ASSENT_FIRST_SITTING is the same date
_TEXTLESS_ASSENT_FIRST_SITTING = datetime(2012, 9, 10)

# NOTE: replaced whole and never mutated, so a request thread never reads a half-written answer
_cached_coverage: Optional[GetCoverageResponse] = None


def _get_measured_on(measured_at: datetime) -> date:
    if measured_at.tzinfo is None:
        return get_singapore_date(measured_at.replace(tzinfo=timezone.utc))
    return get_singapore_date(measured_at)


def _get_attributed_count(linked_count: int, credited_count: Optional[int]) -> int:
    if credited_count is None:
        return linked_count
    return linked_count + credited_count


def _get_group_data(
    stored_group: RefreshRunGroupData,
) -> Optional[ParliamentGroupFiguresData]:
    first_parliament_number = get_first_parliament_number(stored_group.group)
    if first_parliament_number is None:
        return None
    speaker_label_row_count = (
        stored_group.linked_row_count + stored_group.named_unlinked_row_count
    )
    attributed_row_count = _get_attributed_count(
        stored_group.linked_row_count, stored_group.credited_row_count
    )
    attributed_character_count = _get_attributed_count(
        stored_group.linked_character_count, stored_group.credited_character_count
    )
    try:
        return ParliamentGroupFiguresData(
            first_parliament_number=first_parliament_number,
            last_parliament_number=get_last_parliament_number(stored_group.group),
            linked_row_count=stored_group.linked_row_count,
            speaker_label_row_count=speaker_label_row_count,
            row_count=stored_group.row_count,
            named_linked_share=stored_group.linked_row_count / speaker_label_row_count,
            all_linked_share=attributed_row_count / stored_group.row_count,
            text_share=attributed_character_count / stored_group.body_character_count,
        )
    except ZeroDivisionError:
        return None


def _get_validated_stored_figures(
    figures: Optional[dict[str, object]],
) -> Optional[RefreshRunFiguresData]:
    try:
        return RefreshRunFiguresData.model_validate(figures)
    except ValidationError:
        return None


def _get_attribution_data(
    figures: Optional[dict[str, object]],
) -> Optional[AttributionFiguresData]:
    stored_figures = _get_validated_stored_figures(figures)
    if stored_figures is None:
        return None
    groups = [
        group_data
        for group_data in map(_get_group_data, stored_figures.groups)
        if group_data is not None
    ]
    if len(groups) == 0:
        return None
    return AttributionFiguresData(
        measured_on=_get_measured_on(stored_figures.measured_at), groups=groups
    )


def _get_attribution(
    refresh_run_session: Session,
) -> Optional[AttributionFiguresData]:
    try:
        run_with_figures = CRUDRefreshRun(
            refresh_run_session
        ).get_latest_by_status_and_figures_type(
            RefreshRunStatus.SUCCEEDED, _FIGURES_JSON_TYPE
        )
    except ProgrammingError as error:
        if isinstance(error.orig, UndefinedTable):
            return None
        if isinstance(error.orig, InsufficientPrivilege):
            return None
        raise
    except OperationalError:
        # NOTE: a dropped connection or a timeout on this read leaves the counts standing, and the app shows its hand-kept figures
        return None
    if run_with_figures is None:
        return None
    return _get_attribution_data(run_with_figures.figures)


def _get_uncached_coverage(
    session: Session, refresh_run_session: Session
) -> GetCoverageResponse:
    return GetCoverageResponse(
        report_count=CRUDReport(session).get_count(),
        no_text_by_design_report_count=CRUDReport(
            session
        ).get_count_without_text_by_report_type_and_min_sitting_date(
            ReportType.ASSENT_TO_BILLS_PASSED, _TEXTLESS_ASSENT_FIRST_SITTING
        ),
        speech_count=CRUDSpeech(session).get_count(),
        linked_speech_count=CRUDSpeech(session).get_count_with_membership_id(),
        person_count=CRUDPerson(session).get_count(),
        non_member_membership_count=CRUDMembership(session).get_count_by_is_member(
            False
        ),
        non_member_person_count=CRUDMembership(session).get_never_member_person_count(),
        sitting_count=CRUDSitting(session).get_count(),
        first_sitting_date=get_date_from_datetime(
            CRUDReport(session).get_min_sitting_date()
        ),
        last_sitting_date=get_date_from_datetime(
            CRUDReport(session).get_max_sitting_date()
        ),
        text_first_sitting_date=get_date_from_datetime(
            CRUDReport(session).get_min_sitting_date_with_text()
        ),
        text_last_sitting_date=get_date_from_datetime(
            CRUDReport(session).get_max_sitting_date_with_text()
        ),
        attendance_last_sitting_date=CRUDSitting(
            session
        ).get_max_sitting_date_with_attendance(),
        attribution=_get_attribution(refresh_run_session),
    )


def fill_coverage_cache(session: Session, refresh_run_session: Session) -> None:
    global _cached_coverage
    _cached_coverage = _get_uncached_coverage(session, refresh_run_session)


def get_coverage(session: Session, refresh_run_session: Session) -> GetCoverageResponse:
    global _cached_coverage
    cached_coverage = _cached_coverage
    if cached_coverage is not None:
        return cached_coverage
    uncached_coverage = _get_uncached_coverage(session, refresh_run_session)
    _cached_coverage = uncached_coverage
    return uncached_coverage
