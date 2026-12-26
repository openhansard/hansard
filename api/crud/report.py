from datetime import date, datetime, time, timedelta
from typing import Optional

from sqlalchemy import (
    ARRAY,
    ColumnElement,
    Integer,
    and_,
    any_,
    bindparam,
    exists,
    func,
    not_,
)
from sqlalchemy.orm import Mapped, aliased, defer
from sqlmodel import Session, col, select

from database.office_title_ministry import OfficeTitleMinistry
from database.report import Report
from database.report_put_to import ReportPutTo
from database.speaker import Speaker
from database.speech import Speech
from enums import ReportType, ReportTypeGroup, SearchReportType, SearchSort
from utils.report_type_group import get_report_types_in_group
from utils.search_query import get_pattern_marked_terms, get_search_query_groups
from utils.sitting_date import ONE_DAY
from utils.text_search import (
    HEADLINE_OPTIONS,
    get_headline,
    get_match_filter,
    get_match_tsquery,
    get_unquoted_words_marked_text,
)
from utils.whole_sentence_headline import (
    get_id_to_first_match_sentence,
    get_id_to_quoted_term_headline,
    get_id_to_whole_sentence_headline,
    get_sentence_headline_statement,
)

_NO_DURATION = timedelta(0)
_TEXT_ENCODING = "UTF8"
_HASH_ENCODING = "hex"
_COLUMNS_WITHOUT_REPORT_TEXT = tuple(
    column
    for column in Report.__table__.columns
    if column.key != Report.markdown_content.key and column.key != Report.content.key
)


def get_report_type_filter(
    report_type_column: Mapped[str], report_type: SearchReportType
) -> ColumnElement:
    if isinstance(report_type, ReportTypeGroup):
        return report_type_column.in_(get_report_types_in_group(report_type))
    return report_type_column == report_type


def _get_is_text_available() -> ColumnElement:
    return exists().where(Speech.report_id == Report.id)


def _get_is_sitting_date_from_and_sitting_date_to(
    sitting_date_from: date, sitting_date_to: date
) -> ColumnElement:
    return and_(
        col(Report.sitting_date) >= datetime.combine(sitting_date_from, time.min),
        col(Report.sitting_date)
        < datetime.combine(sitting_date_to + ONE_DAY, time.min),
    )


def _get_is_id_any_of(report_ids: list[int]) -> ColumnElement:
    # NOTE: ANY on one array parameter, because an IN list of 1,504 parameters took 35.3 ms against 22.5 for the array
    return Report.id == any_(bindparam("report_ids", report_ids, type_=ARRAY(Integer)))


def _get_sitting_date_ordering(
    sort: SearchSort, sitting_date: ColumnElement
) -> ColumnElement:
    if sort == SearchSort.OLDEST:
        return sitting_date.asc()
    return sitting_date.desc()


def _get_browse_ordering(sort: SearchSort) -> list[ColumnElement]:
    if sort == SearchSort.OLDEST:
        return [Report.sitting_date.asc(), Report.id]
    return [Report.sitting_date.desc(), Report.id]


def _get_listed_report_ordering() -> list[ColumnElement | Mapped[int]]:
    # NOTE: adding zero hides the order from the sitting date index, which the planner would walk, testing every report against the id list
    unindexed_sitting_date = col(Report.sitting_date) + _NO_DURATION
    return [
        unindexed_sitting_date.desc(),
        col(Report.printed_place).nulls_last(),
        col(Report.speech_number),
        col(Report.id),
    ]


def _get_report_filters(
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    is_text_available: Optional[bool],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
) -> list[ColumnElement]:
    filters = []
    if parliament_number is not None:
        filters.append(Report.parliament_number == parliament_number)
    if date_from is not None:
        filters.append(Report.sitting_date >= date_from)
    if date_to is not None:
        filters.append(Report.sitting_date < date_to + ONE_DAY)
    if report_type is not None:
        filters.append(get_report_type_filter(col(Report.report_type), report_type))
    if is_text_available is True:
        filters.append(_get_is_text_available())
    if is_text_available is False:
        filters.append(not_(_get_is_text_available()))
    if excluded_report_ids:
        filters.append(Report.id.not_in(excluded_report_ids))
    if report_ids is not None:
        filters.append(_get_is_id_any_of(report_ids))
    return filters


def _get_is_put_to_any_ministry(ministry_ids: list[int]) -> ColumnElement:
    return col(Report.report_id).in_(
        select(ReportPutTo.sprs_report_id)
        .join(
            OfficeTitleMinistry,
            col(OfficeTitleMinistry.office_printed) == col(ReportPutTo.office_printed),
        )
        .where(col(OfficeTitleMinistry.ministry_id).in_(ministry_ids))
    )


def _get_title_query_filters(
    query: str,
    parliament_number: Optional[int],
    date_from: Optional[date],
    date_to: Optional[date],
    report_type: Optional[SearchReportType],
    is_text_available: Optional[bool],
    excluded_report_ids: list[int],
    report_ids: Optional[list[int]],
) -> list[ColumnElement]:
    return [
        get_match_filter(query, Report.title_tsv, Report.title),
        *_get_report_filters(
            parliament_number,
            date_from,
            date_to,
            report_type,
            is_text_available,
            excluded_report_ids,
            report_ids,
        ),
    ]


class CRUDReport:
    def __init__(self, session: Session):
        self.session = session

    def get_by_report_id(self, report_id: str) -> Optional[Report]:
        statement = (
            select(Report)
            .options(defer(Report.markdown_content))
            .where(Report.report_id == report_id)
        )
        return self.session.exec(statement).first()

    # NOTE: the scraper's get_content_hash, the SHA-256 hex of the UTF-8 text, which report_recheck.fetched_content_hash holds
    def get_content_hash_by_id(self, report_id: int) -> Optional[str]:
        statement = select(
            func.encode(
                func.sha256(func.convert_to(Report.content, _TEXT_ENCODING)),
                _HASH_ENCODING,
            )
        ).where(Report.id == report_id)
        return self.session.exec(statement).one()

    def get_by_ids(self, report_ids: list[int]) -> list[Report]:
        statement = (
            select(Report)
            .options(defer(Report.markdown_content))
            .where(Report.id.in_(report_ids))
        )
        return list(self.session.exec(statement).all())

    def get_all_by_report_ids(self, report_ids: list[str]) -> list[Report]:
        statement = (
            select(Report)
            .options(defer(Report.markdown_content))  # pyright: ignore[reportArgumentType]
            .where(col(Report.report_id).in_(report_ids))
        )
        return list(self.session.exec(statement).all())

    def get_all_report_ids_by_report_ids_with_content_matching(
        self, report_ids: list[str], content_pattern: str
    ) -> list[str]:
        statement = (
            select(Report.report_id)
            .where(col(Report.report_id).in_(report_ids))
            .where(col(Report.content).regexp_match(content_pattern, flags="i"))
        )
        return list(self.session.exec(statement).all())

    def get_all_ids_by_ids_in_sitting_date_order(
        self, report_ids: list[int], is_oldest_first: bool
    ) -> list[int]:
        # NOTE: newest or oldest sitting first, and a sitting's reports in the order the record prints them
        sitting_date = col(Report.sitting_date)
        statement = (
            select(Report.id)
            .where(col(Report.id).in_(report_ids))
            .order_by(
                sitting_date.asc() if is_oldest_first else sitting_date.desc(),
                col(Report.printed_place).nulls_last(),
                col(Report.speech_number),
                col(Report.id),
            )
        )
        return list(self.session.exec(statement).all())  # pyright: ignore[reportReturnType]

    def get_all_by_sitting_date(self, sitting_date: datetime) -> list[Report]:
        statement = (
            select(Report)
            .options(defer(Report.markdown_content))
            .where(Report.sitting_date == sitting_date)
            .order_by(
                col(Report.printed_place).nulls_last(),
                col(Report.speech_number),
                col(Report.id),
            )
        )
        return list(self.session.exec(statement).all())

    def get_all_ids_by_report_ids(self, report_ids: list[str]) -> list[int]:
        statement = select(Report.id).where(Report.report_id.in_(report_ids))
        return list(self.session.exec(statement).all())

    # NOTE: two columns, not Report rows, because the sitemap reads every report at once, and building a row object for each took about 130 MB of the container's 512 MB
    def get_report_id_to_sitting_date_with_text_not_in_report_ids(
        self, excluded_report_ids: list[str]
    ) -> dict[str, datetime]:
        statement = (
            select(Report.report_id, Report.sitting_date)
            .where(_get_is_text_available())
            .where(Report.report_id.not_in(excluded_report_ids))
            .order_by(Report.sitting_date.desc(), Report.id)
        )
        rows = self.session.exec(statement).all()
        return {report_id: sitting_date for report_id, sitting_date in rows}

    def get_all_ids_by_report_put_to_ministry_ids_excluding_report_ids(
        self, ministry_ids: list[int], excluded_report_ids: list[int]
    ) -> list[int]:
        statement = (
            select(Report.id)
            .where(_get_is_put_to_any_ministry(ministry_ids))
            .where(col(Report.id).not_in(excluded_report_ids))
        )
        return list(self.session.exec(statement).all())

    def get_all_ministry_ids_by_report_put_to_excluding_report_ids(
        self, excluded_report_ids: list[int]
    ) -> list[int]:
        statement = (
            select(OfficeTitleMinistry.ministry_id)
            .distinct()
            .join_from(
                OfficeTitleMinistry,
                ReportPutTo,
                col(OfficeTitleMinistry.office_printed)
                == col(ReportPutTo.office_printed),
            )
            .join(Report, col(Report.report_id) == col(ReportPutTo.sprs_report_id))
            .where(col(Report.id).not_in(excluded_report_ids))
        )
        return list(self.session.exec(statement).all())

    def get_all_sitting_dates(self) -> list[datetime]:
        statement = (
            select(Report.sitting_date).distinct().order_by(Report.sitting_date.desc())
        )
        return list(self.session.exec(statement).all())

    def get_previous_sitting_date(self, sitting_date: datetime) -> Optional[datetime]:
        statement = select(func.max(Report.sitting_date)).where(
            Report.sitting_date < sitting_date
        )
        return self.session.exec(statement).one()

    def get_next_sitting_date(self, sitting_date: datetime) -> Optional[datetime]:
        statement = select(func.min(Report.sitting_date)).where(
            Report.sitting_date > sitting_date
        )
        return self.session.exec(statement).one()

    def get_all_ids_by_ids(
        self, report_ids: list[int], limit: int, offset: int
    ) -> list[int]:
        statement = (
            select(Report.id)
            .where(_get_is_id_any_of(report_ids))
            .order_by(*_get_listed_report_ordering())
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.exec(statement).all())

    def get_all_ids_by_ids_and_report_type(
        self, report_ids: list[int], report_type: ReportType, limit: int, offset: int
    ) -> list[int]:
        statement = (
            select(Report.id)
            .where(_get_is_id_any_of(report_ids))
            .where(Report.report_type == report_type)
            .order_by(*_get_listed_report_ordering())
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.exec(statement).all())

    def get_report_type_to_count_by_ids(self, report_ids: list[int]) -> dict[str, int]:
        statement = (
            select(Report.report_type, func.count())
            .where(_get_is_id_any_of(report_ids))
            .group_by(Report.report_type)
        )
        rows = self.session.exec(statement).all()
        return {report_type: count for report_type, count in rows}

    def get_all_ids_with_text_by_ids(self, report_ids: list[int]) -> list[int]:
        statement = (
            select(Report.id)
            .where(Report.id.in_(report_ids))
            .where(_get_is_text_available())
        )
        return list(self.session.exec(statement).all())

    def get_all_by_ids_with_markdown_content(
        self, report_ids: list[int]
    ) -> list[Report]:
        statement = (
            select(Report).where(_get_is_id_any_of(report_ids)).order_by(col(Report.id))
        )
        return list(self.session.exec(statement).all())

    def get_id_to_parliament_number_by_ids(
        self, report_ids: list[int]
    ) -> dict[int, int]:
        statement = select(Report.id, Report.parliament_number).where(
            _get_is_id_any_of(report_ids)
        )
        rows = self.session.exec(statement).all()
        return {report_id: parliament_number for report_id, parliament_number in rows}

    def get_id_to_sitting_date_by_ids(
        self, report_ids: list[int]
    ) -> dict[int, datetime]:
        statement = select(Report.id, Report.sitting_date).where(
            _get_is_id_any_of(report_ids)
        )
        rows = self.session.exec(statement).all()
        return {report_id: sitting_date for report_id, sitting_date in rows}

    def get_parliament_number_to_sitting_count(self) -> dict[int, int]:
        statement = select(
            Report.parliament_number,
            func.count(func.distinct(Report.sitting_date)),
        ).group_by(Report.parliament_number)
        rows = self.session.exec(statement).all()
        return {
            parliament_number: sitting_count
            for parliament_number, sitting_count in rows
        }

    def get_parliament_number_to_report_count_excluding_ids(
        self, excluded_report_ids: list[int]
    ) -> dict[int, int]:
        statement = select(
            Report.parliament_number,
            func.count().filter(Report.id.not_in(excluded_report_ids)),
        ).group_by(Report.parliament_number)
        rows = self.session.exec(statement).all()
        return {
            parliament_number: report_count for parliament_number, report_count in rows
        }

    def get_parliament_number_to_text_report_count_excluding_ids(
        self, excluded_report_ids: list[int]
    ) -> dict[int, int]:
        statement = select(
            Report.parliament_number,
            func.count()
            .filter(_get_is_text_available())
            .filter(Report.id.not_in(excluded_report_ids)),
        ).group_by(Report.parliament_number)
        rows = self.session.exec(statement).all()
        return {
            parliament_number: text_report_count
            for parliament_number, text_report_count in rows
        }

    def get_parliament_number_to_first_sitting_date(self) -> dict[int, datetime]:
        statement = select(
            Report.parliament_number, func.min(Report.sitting_date)
        ).group_by(Report.parliament_number)
        rows = self.session.exec(statement).all()
        return {
            parliament_number: first_sitting_date
            for parliament_number, first_sitting_date in rows
        }

    def get_parliament_number_to_last_sitting_date(self) -> dict[int, datetime]:
        statement = select(
            Report.parliament_number, func.max(Report.sitting_date)
        ).group_by(Report.parliament_number)
        rows = self.session.exec(statement).all()
        return {
            parliament_number: last_sitting_date
            for parliament_number, last_sitting_date in rows
        }

    def get_sitting_count_by_sitting_date_from_and_sitting_date_to(
        self, sitting_date_from: date, sitting_date_to: date
    ) -> int:
        statement = select(func.count(func.distinct(Report.sitting_date))).where(
            _get_is_sitting_date_from_and_sitting_date_to(
                sitting_date_from, sitting_date_to
            )
        )
        return self.session.exec(statement).one()

    def get_report_count_by_sitting_date_from_and_sitting_date_to_excluding_ids(
        self,
        sitting_date_from: date,
        sitting_date_to: date,
        excluded_report_ids: list[int],
    ) -> int:
        statement = select(
            func.count().filter(col(Report.id).not_in(excluded_report_ids))
        ).where(
            _get_is_sitting_date_from_and_sitting_date_to(
                sitting_date_from, sitting_date_to
            )
        )
        return self.session.exec(statement).one()

    def get_text_report_count_by_sitting_date_from_and_sitting_date_to_excluding_ids(
        self,
        sitting_date_from: date,
        sitting_date_to: date,
        excluded_report_ids: list[int],
    ) -> int:
        statement = select(
            func.count()
            .filter(_get_is_text_available())
            .filter(col(Report.id).not_in(excluded_report_ids))
        ).where(
            _get_is_sitting_date_from_and_sitting_date_to(
                sitting_date_from, sitting_date_to
            )
        )
        return self.session.exec(statement).one()

    def get_person_id_to_last_sitting_date_not_in_report_ids(
        self, excluded_report_ids: list[str]
    ) -> dict[Optional[int], datetime]:
        statement = (
            select(Speaker.person_id, func.max(Report.sitting_date))
            .select_from(Speech)
            .join(Report, col(Report.id) == col(Speech.report_id))
            .join(Speaker, col(Speaker.id) == col(Speech.speaker_id))
            .where(col(Report.report_id).not_in(excluded_report_ids))
            .group_by(col(Speaker.person_id))
        )
        rows = self.session.exec(statement).all()
        return {person_id: last_sitting_date for person_id, last_sitting_date in rows}

    def get_sitting_date_to_volume_number_by_parliament_number_and_year_and_sitting_date_from_and_sitting_date_to(
        self,
        parliament_number: Optional[int],
        year: Optional[int],
        sitting_date_from: Optional[date],
        sitting_date_to: Optional[date],
    ) -> dict[datetime, int]:
        statement = (
            select(Report.sitting_date, func.max(Report.volume_number))
            .group_by(Report.sitting_date)
            .order_by(Report.sitting_date)
        )
        if parliament_number is not None:
            statement = statement.where(Report.parliament_number == parliament_number)
        if year is not None:
            statement = statement.where(
                Report.sitting_date >= datetime(year, 1, 1),
                Report.sitting_date < datetime(year + 1, 1, 1),
            )
        if sitting_date_from is not None:
            statement = statement.where(
                col(Report.sitting_date)
                >= datetime.combine(sitting_date_from, time.min)
            )
        if sitting_date_to is not None:
            statement = statement.where(
                col(Report.sitting_date)
                < datetime.combine(sitting_date_to + ONE_DAY, time.min)
            )
        rows = self.session.exec(statement).all()
        return {sitting_date: volume_number for sitting_date, volume_number in rows}

    def get_sitting_date_to_parliament_number_by_sitting_dates(
        self, sitting_dates: list[datetime]
    ) -> dict[datetime, int]:
        statement = (
            select(Report.sitting_date, func.max(Report.parliament_number))
            .where(col(Report.sitting_date).in_(sitting_dates))
            .group_by(Report.sitting_date)
        )
        rows = self.session.exec(statement).all()
        return {
            sitting_date: parliament_number for sitting_date, parliament_number in rows
        }

    def get_sitting_date_to_sitting_number_by_sitting_dates(
        self, sitting_dates: list[datetime]
    ) -> dict[datetime, Optional[int]]:
        statement = (
            select(Report.sitting_date, func.max(Report.sitting_number))
            .where(col(Report.sitting_date).in_(sitting_dates))
            .group_by(Report.sitting_date)
        )
        rows = self.session.exec(statement).all()
        return {sitting_date: sitting_number for sitting_date, sitting_number in rows}

    def get_sitting_date_to_report_count_by_sitting_dates_excluding_ids(
        self, sitting_dates: list[datetime], excluded_report_ids: list[int]
    ) -> dict[datetime, int]:
        statement = (
            select(
                Report.sitting_date,
                func.count().filter(col(Report.id).not_in(excluded_report_ids)),
            )
            .where(col(Report.sitting_date).in_(sitting_dates))
            .group_by(Report.sitting_date)
        )
        rows = self.session.exec(statement).all()
        return {sitting_date: report_count for sitting_date, report_count in rows}

    def get_sitting_date_to_report_count_by_sitting_dates_and_report_types_excluding_ids(
        self,
        sitting_dates: list[datetime],
        report_types: tuple[ReportType, ...],
        excluded_report_ids: list[int],
    ) -> dict[datetime, int]:
        statement = (
            select(Report.sitting_date, func.count())
            .where(col(Report.sitting_date).in_(sitting_dates))
            .where(col(Report.report_type).in_(report_types))
            .where(col(Report.id).not_in(excluded_report_ids))
            .group_by(Report.sitting_date)
        )
        rows = self.session.exec(statement).all()
        return {sitting_date: report_count for sitting_date, report_count in rows}

    def get_all_by_sitting_dates_excluding_report_types_and_ids(
        self,
        sitting_dates: list[datetime],
        excluded_report_types: tuple[ReportType, ...],
        excluded_report_ids: list[int],
    ) -> list[Report]:
        statement = (
            select(Report)
            .options(defer(Report.markdown_content))  # pyright: ignore[reportArgumentType]
            .where(col(Report.sitting_date).in_(sitting_dates))
            .where(col(Report.report_type).not_in(excluded_report_types))
            .where(col(Report.id).not_in(excluded_report_ids))
            .order_by(
                col(Report.sitting_date),
                col(Report.printed_place).nulls_last(),
                col(Report.speech_number),
                col(Report.id),
            )
        )
        return list(self.session.exec(statement).all())

    def get_all_by_sitting_dates_and_report_types(
        self, sitting_dates: list[datetime], report_types: tuple[ReportType, ...]
    ) -> list[Report]:
        statement = (
            select(Report)
            .options(defer(Report.markdown_content))  # pyright: ignore[reportArgumentType]
            .where(col(Report.sitting_date).in_(sitting_dates))
            .where(col(Report.report_type).in_(report_types))
            .order_by(
                col(Report.sitting_date),
                col(Report.printed_place).nulls_last(),
                col(Report.speech_number),
                col(Report.id),
            )
        )
        return list(self.session.exec(statement).all())

    def get_min_sitting_date(self) -> Optional[datetime]:
        statement = select(func.min(Report.sitting_date))
        return self.session.exec(statement).one()

    def get_max_sitting_date(self) -> Optional[datetime]:
        statement = select(func.max(Report.sitting_date))
        return self.session.exec(statement).one()

    def get_latest_parliament_number_by_max_sitting_date(
        self, max_sitting_date: Optional[date]
    ) -> Optional[int]:
        statement = (
            select(Report.parliament_number)
            .where(
                *(
                    []
                    if max_sitting_date is None
                    else [Report.sitting_date < max_sitting_date + ONE_DAY]
                )
            )
            .order_by(col(Report.sitting_date).desc())
            .limit(1)
        )
        return self.session.exec(statement).first()

    def get_min_sitting_date_by_parliament_number(
        self, parliament_number: int
    ) -> Optional[datetime]:
        statement = select(func.min(Report.sitting_date)).where(
            Report.parliament_number == parliament_number
        )
        return self.session.exec(statement).one()

    def get_max_sitting_date_by_parliament_number(
        self, parliament_number: int
    ) -> Optional[datetime]:
        statement = select(func.max(Report.sitting_date)).where(
            Report.parliament_number == parliament_number
        )
        return self.session.exec(statement).one()

    def get_count(self) -> int:
        statement = select(func.count()).select_from(Report)
        return self.session.exec(statement).one()

    def get_all_by_title_query_filtered(
        self,
        query: str,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        is_text_available: Optional[bool],
        excluded_report_ids: list[int],
        report_ids: Optional[list[int]],
        sort: SearchSort,
        limit: int,
        offset: int,
    ) -> list[Report]:
        match_tsquery = get_match_tsquery(query)
        title_query_filters = _get_title_query_filters(
            query,
            parliament_number,
            date_from,
            date_to,
            report_type,
            is_text_available,
            excluded_report_ids,
            report_ids,
        )
        if sort == SearchSort.RELEVANCE:
            statement = (
                select(Report)
                .options(defer(Report.markdown_content))
                .where(*title_query_filters)
                .order_by(
                    func.ts_rank(Report.title_tsv, match_tsquery).desc(),
                    Report.sitting_date.desc(),
                    Report.id,
                )
                .limit(limit)
                .offset(offset)
            )
            return list(self.session.exec(statement).all())
        # NOTE: adding zero hides the order from the sitting date index, which the planner would walk, testing every report against the title
        unindexed_sitting_date = Report.sitting_date + _NO_DURATION
        # NOTE: WITH TIES keeps every match on the cut-off date, so ranking sees all of them and the page equals ordering every match
        first_matching_reports = (
            select(*_COLUMNS_WITHOUT_REPORT_TEXT)
            .where(*title_query_filters)
            .order_by(_get_sitting_date_ordering(sort, unindexed_sitting_date))
            .fetch(limit + offset, with_ties=True)
            .subquery()
        )
        first_matching_report = aliased(Report, first_matching_reports)
        statement = (
            select(first_matching_report)
            .options(defer(first_matching_report.markdown_content))
            .order_by(
                _get_sitting_date_ordering(sort, first_matching_report.sitting_date),
                func.ts_rank(first_matching_report.title_tsv, match_tsquery).desc(),
                first_matching_report.id,
            )
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.exec(statement).all())

    def get_all_filtered(
        self,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        is_text_available: Optional[bool],
        excluded_report_ids: list[int],
        report_ids: Optional[list[int]],
        sort: SearchSort,
        limit: int,
        offset: int,
    ) -> list[Report]:
        statement = (
            select(Report)
            .options(defer(Report.markdown_content))
            .where(
                *_get_report_filters(
                    parliament_number,
                    date_from,
                    date_to,
                    report_type,
                    is_text_available,
                    excluded_report_ids,
                    report_ids,
                )
            )
            .order_by(*_get_browse_ordering(sort))
            .limit(limit)
            .offset(offset)
        )
        return list(self.session.exec(statement).all())

    def get_count_by_title_query_filtered(
        self,
        query: str,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        is_text_available: Optional[bool],
        excluded_report_ids: list[int],
        report_ids: Optional[list[int]],
        limit: int,
    ) -> int:
        matching_ids = (
            select(Report.id)
            .where(
                *_get_title_query_filters(
                    query,
                    parliament_number,
                    date_from,
                    date_to,
                    report_type,
                    is_text_available,
                    excluded_report_ids,
                    report_ids,
                )
            )
            .limit(limit)
        )
        statement = select(func.count()).select_from(matching_ids.subquery())
        return self.session.exec(statement).one()

    def get_count_filtered(
        self,
        parliament_number: Optional[int],
        date_from: Optional[date],
        date_to: Optional[date],
        report_type: Optional[SearchReportType],
        is_text_available: Optional[bool],
        excluded_report_ids: list[int],
        report_ids: Optional[list[int]],
        limit: int,
    ) -> int:
        matching_ids = (
            select(Report.id)
            .where(
                *_get_report_filters(
                    parliament_number,
                    date_from,
                    date_to,
                    report_type,
                    is_text_available,
                    excluded_report_ids,
                    report_ids,
                )
            )
            .limit(limit)
        )
        statement = select(func.count()).select_from(matching_ids.subquery())
        return self.session.exec(statement).one()

    def get_id_to_title_headline_by_ids(
        self, report_ids: list[int], query: str
    ) -> dict[int, str]:
        marked_terms = get_pattern_marked_terms(get_search_query_groups(query))
        if marked_terms != ():
            return get_id_to_quoted_term_headline(
                self.session.exec(
                    select(
                        Report.id,
                        Report.title,
                        get_headline(
                            query,
                            Report.title,  # pyright: ignore[reportArgumentType]
                            HEADLINE_OPTIONS,
                        ),
                        get_unquoted_words_marked_text(
                            query,
                            Report.title,  # pyright: ignore[reportArgumentType]
                        ),
                    ).where(col(Report.id).in_(report_ids))
                ).all(),
                marked_terms,
            )
        statement = select(
            Report.id,
            Report.title,
            get_headline(query, Report.title, HEADLINE_OPTIONS),
        ).where(Report.id.in_(report_ids))
        rows = self.session.exec(statement).all()
        id_to_sentence = get_id_to_first_match_sentence(
            {report_id: (title, headline) for report_id, title, headline in rows}
        )
        sentence_rows = (
            self.session.exec(
                get_sentence_headline_statement(query, id_to_sentence)
            ).all()
            if id_to_sentence != {}
            else []
        )
        return get_id_to_whole_sentence_headline(
            {report_id: headline for report_id, _, headline in rows},
            id_to_sentence,
            {report_id: headline for report_id, headline, _ in sentence_rows},
        )

    def get_all_by_report_id_prefix(
        self, report_id_prefix: str, limit: int
    ) -> list[Report]:
        statement = (
            select(Report)
            .options(defer(Report.markdown_content))  # pyright: ignore[reportArgumentType]
            .where(col(Report.report_id).startswith(report_id_prefix, autoescape=True))
            .limit(limit)
        )
        return list(self.session.exec(statement).all())
