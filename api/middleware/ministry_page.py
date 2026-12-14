from dataclasses import dataclass
from datetime import date
from enum import StrEnum
from typing import Optional

from sqlmodel import Session

from crud.ministry import CRUDMinistry
from crud.ministry_see_also import CRUDMinistrySeeAlso
from crud.report import CRUDReport
from database.ministry import Ministry
from database.ministry_see_also import MinistrySeeAlso
from enums import MinistrySeeAlsoKind
from exceptions.office import OfficeMinistryNotFoundException
from middleware.office_lane_range import (
    OfficeLaneRange,
    get_lane_name_to_office_lane_ranges,
)
from middleware.takedown import get_taken_down_report_ids
from utils.effective_date import get_effective_date
from utils.ministry_slug import get_ministry_slug

_PORTFOLIO_ROLES = ("Coordinating Minister", "Minister-in-charge")
_ACTING_PREFIX = "Acting "
_NO_SITTING_DATE = date.min


class MinistryPageKind(StrEnum):
    MINISTRY = "MINISTRY"
    PORTFOLIO = "PORTFOLIO"
    OFFICE = "OFFICE"


@dataclass(frozen=True)
class MinistryPagePart:
    name: str
    start_date: Optional[date]
    end_date: Optional[date]
    renamed_to: Optional[MinistrySeeAlso]
    lane_ranges: list[OfficeLaneRange]


@dataclass(frozen=True)
class MinistryPage:
    slug: str
    name: str
    kind: MinistryPageKind
    parts: list[MinistryPagePart]


@dataclass(frozen=True)
class MinistryPageReading:
    ministry_pages: list[MinistryPage]
    latest_sitting_date: date
    ministry_id_to_ministry: dict[int, Ministry]
    ministry_see_alsos: list[MinistrySeeAlso]
    printed_range_id_and_lane_name_to_page_slug: dict[tuple[int, str], str]


# NOTE: replaced whole and never mutated, so a request thread never reads a half-written reading
_cached_ministry_page_reading: Optional[MinistryPageReading] = None


# NOTE: compared by identity, because one name can have several parts and the parts of a chain share no key
@dataclass(frozen=True, eq=False)
class _ChainPart:
    name: str
    start_date: Optional[date]
    end_date: Optional[date]
    renamed_to: Optional[MinistrySeeAlso]


def _get_rename_date(rename: MinistrySeeAlso) -> date:
    return get_effective_date(rename.effective_date_printed)


def _get_start_date(start_date: Optional[date]) -> date:
    if start_date is None:
        return date.min
    return start_date


def _get_part_start_date(part: _ChainPart) -> date:
    return _get_start_date(part.start_date)


def _is_date_in_window(
    start_date: Optional[date], end_date: Optional[date], target_date: date
) -> bool:
    if start_date is not None and target_date < start_date:
        return False
    return end_date is None or target_date < end_date


def _get_days_to_window(
    start_date: Optional[date], end_date: Optional[date], target_date: date
) -> int:
    if start_date is not None and target_date < start_date:
        return (start_date - target_date).days
    if end_date is not None and target_date > end_date:
        return (target_date - end_date).days
    return 0


def _is_portfolio_lane(office_lane_ranges: list[OfficeLaneRange]) -> bool:
    for office_lane_range in office_lane_ranges:
        role = office_lane_range.lane.role.removeprefix(_ACTING_PREFIX)
        if not any(role == portfolio_role for portfolio_role in _PORTFOLIO_ROLES):
            return False
    return True


def _get_page_kind(
    lane_name: str,
    office_lane_ranges: list[OfficeLaneRange],
    ministry_name_to_ministry: dict[str, Ministry],
) -> MinistryPageKind:
    if lane_name not in ministry_name_to_ministry:
        return MinistryPageKind.OFFICE
    if _is_portfolio_lane(office_lane_ranges):
        return MinistryPageKind.PORTFOLIO
    return MinistryPageKind.MINISTRY


def _get_latest_rename_before(
    renames: list[MinistrySeeAlso], end_date: Optional[date]
) -> Optional[MinistrySeeAlso]:
    candidate_renames = [
        rename
        for rename in renames
        if end_date is None or _get_rename_date(rename) < end_date
    ]
    if len(candidate_renames) == 0:
        return None
    return max(candidate_renames, key=_get_rename_date)


def _get_chain_parts(
    head: Ministry,
    ministry_id_to_renamed_into: dict[int, list[MinistrySeeAlso]],
    ministry_id_to_ministry: dict[int, Ministry],
) -> list[_ChainPart]:
    reversed_parts: list[_ChainPart] = []
    ministry = head
    end_date: Optional[date] = None
    renamed_to: Optional[MinistrySeeAlso] = None
    while True:
        rename_into = _get_latest_rename_before(
            ministry_id_to_renamed_into.get(ministry.id, []), end_date
        )
        start_date = None if rename_into is None else _get_rename_date(rename_into)
        reversed_parts.append(
            _ChainPart(
                name=ministry.name,
                start_date=start_date,
                end_date=end_date,
                renamed_to=renamed_to,
            )
        )
        if rename_into is None:
            return list(reversed(reversed_parts))
        ministry = ministry_id_to_ministry[rename_into.ministry_id]
        end_date = start_date
        renamed_to = rename_into


def _get_single_part(name: str) -> _ChainPart:
    return _ChainPart(name=name, start_date=None, end_date=None, renamed_to=None)


def _get_name_to_parts(
    chains_parts: list[list[_ChainPart]],
) -> dict[str, list[_ChainPart]]:
    name_to_parts: dict[str, list[_ChainPart]] = {}
    for chain_parts in chains_parts:
        for part in chain_parts:
            name_to_parts.setdefault(part.name, []).append(part)
    return {
        name: sorted(parts, key=_get_part_start_date)
        for name, parts in name_to_parts.items()
    }


def _get_unreached_heads(
    ministries_with_lanes: list[Ministry], name_to_parts: dict[str, list[_ChainPart]]
) -> list[Ministry]:
    return [
        ministry
        for ministry in ministries_with_lanes
        if ministry.name not in name_to_parts
    ]


def _get_part_for_range(
    office_lane_range: OfficeLaneRange, name_to_parts: dict[str, list[_ChainPart]]
) -> _ChainPart:
    parts = name_to_parts[office_lane_range.lane.name]
    first_print_date = office_lane_range.printed_range.first_sitting_date.date()
    for part in parts:
        if _is_date_in_window(part.start_date, part.end_date, first_print_date):
            return part
    nearest_part = parts[0]
    nearest_days = _get_days_to_window(
        nearest_part.start_date, nearest_part.end_date, first_print_date
    )
    for part in parts[1:]:
        days = _get_days_to_window(part.start_date, part.end_date, first_print_date)
        if days < nearest_days:
            nearest_part = part
            nearest_days = days
    return nearest_part


def _get_part_to_lane_ranges(
    lane_name_to_office_lane_ranges: dict[str, list[OfficeLaneRange]],
    ministry_name_to_ministry: dict[str, Ministry],
    name_to_parts: dict[str, list[_ChainPart]],
) -> dict[_ChainPart, list[OfficeLaneRange]]:
    part_to_lane_ranges: dict[_ChainPart, list[OfficeLaneRange]] = {}
    for lane_name, office_lane_ranges in lane_name_to_office_lane_ranges.items():
        if lane_name not in ministry_name_to_ministry:
            continue
        for office_lane_range in office_lane_ranges:
            part = _get_part_for_range(office_lane_range, name_to_parts)
            part_to_lane_ranges.setdefault(part, []).append(office_lane_range)
    return part_to_lane_ranges


def _get_head_page(
    head: Ministry,
    chain_parts: list[_ChainPart],
    kind: MinistryPageKind,
    part_to_lane_ranges: dict[_ChainPart, list[OfficeLaneRange]],
) -> MinistryPage:
    return MinistryPage(
        slug=get_ministry_slug(head.name),
        name=head.name,
        kind=kind,
        parts=[
            MinistryPagePart(
                name=part.name,
                start_date=part.start_date,
                end_date=part.end_date,
                renamed_to=part.renamed_to,
                lane_ranges=part_to_lane_ranges.get(part, []),
            )
            for part in chain_parts
        ],
    )


def _get_office_page(
    lane_name: str, office_lane_ranges: list[OfficeLaneRange]
) -> MinistryPage:
    return MinistryPage(
        slug=get_ministry_slug(lane_name),
        name=lane_name,
        kind=MinistryPageKind.OFFICE,
        parts=[
            MinistryPagePart(
                name=lane_name,
                start_date=None,
                end_date=None,
                renamed_to=None,
                lane_ranges=office_lane_ranges,
            )
        ],
    )


def _get_printed_range_id_and_lane_name_to_page_slug(
    ministry_pages: list[MinistryPage],
) -> dict[tuple[int, str], str]:
    return {
        (office_lane_range.printed_range.id, office_lane_range.lane.name): (
            ministry_page.slug
        )
        for ministry_page in ministry_pages
        for part in ministry_page.parts
        for office_lane_range in part.lane_ranges
    }


def _get_uncached_ministry_page_reading(session: Session) -> MinistryPageReading:
    lane_name_to_office_lane_ranges = get_lane_name_to_office_lane_ranges(session)
    ministries = CRUDMinistry(session).get_all()
    ministry_see_alsos = CRUDMinistrySeeAlso(session).get_all()
    ministry_id_to_ministry = {ministry.id: ministry for ministry in ministries}
    ministry_name_to_ministry = {ministry.name: ministry for ministry in ministries}
    renames = [
        ministry_see_also
        for ministry_see_also in ministry_see_alsos
        if ministry_see_also.kind == MinistrySeeAlsoKind.RENAMED
    ]
    ministry_id_to_renamed_into: dict[int, list[MinistrySeeAlso]] = {}
    for rename in renames:
        ministry_id_to_renamed_into.setdefault(rename.see_also_ministry_id, []).append(
            rename
        )
    renamed_away_ministry_ids = {rename.ministry_id for rename in renames}
    ministries_with_lanes = [
        ministry
        for ministry in ministries
        if ministry.name in lane_name_to_office_lane_ranges
    ]
    head_id_to_chain_parts = {
        ministry.id: _get_chain_parts(
            ministry, ministry_id_to_renamed_into, ministry_id_to_ministry
        )
        for ministry in ministries_with_lanes
        if ministry.id not in renamed_away_ministry_ids
    }
    name_to_parts = _get_name_to_parts(list(head_id_to_chain_parts.values()))
    for unreached_head in _get_unreached_heads(ministries_with_lanes, name_to_parts):
        head_id_to_chain_parts[unreached_head.id] = [
            _get_single_part(unreached_head.name)
        ]
    name_to_parts = _get_name_to_parts(list(head_id_to_chain_parts.values()))
    part_to_lane_ranges = _get_part_to_lane_ranges(
        lane_name_to_office_lane_ranges, ministry_name_to_ministry, name_to_parts
    )
    ministry_pages: list[MinistryPage] = []
    for head_id, chain_parts in head_id_to_chain_parts.items():
        head = ministry_id_to_ministry[head_id]
        kind = _get_page_kind(
            head.name,
            lane_name_to_office_lane_ranges[head.name],
            ministry_name_to_ministry,
        )
        ministry_pages.append(
            _get_head_page(head, chain_parts, kind, part_to_lane_ranges)
        )
    for lane_name in sorted(lane_name_to_office_lane_ranges):
        if lane_name in ministry_name_to_ministry:
            continue
        ministry_pages.append(
            _get_office_page(lane_name, lane_name_to_office_lane_ranges[lane_name])
        )
    return MinistryPageReading(
        ministry_pages=ministry_pages,
        latest_sitting_date=max(
            (
                office_lane_range.printed_range.last_sitting_date.date()
                for office_lane_ranges in lane_name_to_office_lane_ranges.values()
                for office_lane_range in office_lane_ranges
            ),
            default=_NO_SITTING_DATE,
        ),
        ministry_id_to_ministry=ministry_id_to_ministry,
        ministry_see_alsos=ministry_see_alsos,
        printed_range_id_and_lane_name_to_page_slug=(
            _get_printed_range_id_and_lane_name_to_page_slug(ministry_pages)
        ),
    )


def fill_ministry_page_reading_cache(session: Session) -> None:
    global _cached_ministry_page_reading
    _cached_ministry_page_reading = _get_uncached_ministry_page_reading(session)


def get_ministry_page_reading(session: Session) -> MinistryPageReading:
    global _cached_ministry_page_reading
    cached_ministry_page_reading = _cached_ministry_page_reading
    if cached_ministry_page_reading is not None:
        return cached_ministry_page_reading
    uncached_ministry_page_reading = _get_uncached_ministry_page_reading(session)
    _cached_ministry_page_reading = uncached_ministry_page_reading
    return uncached_ministry_page_reading


@dataclass(frozen=True)
class _PagePart:
    ministry_page: MinistryPage
    part: MinistryPagePart


def _get_page_parts(ministry_pages: list[MinistryPage]) -> list[_PagePart]:
    return [
        _PagePart(ministry_page=ministry_page, part=part)
        for ministry_page in ministry_pages
        for part in ministry_page.parts
    ]


def _get_latest_part_page_by_slug(
    ministry_pages: list[MinistryPage], slug: str
) -> Optional[MinistryPage]:
    slug_page_parts = [
        page_part
        for page_part in _get_page_parts(ministry_pages)
        if get_ministry_slug(page_part.part.name) == slug
    ]
    if len(slug_page_parts) == 0:
        return None
    return max(
        slug_page_parts,
        key=lambda page_part: _get_start_date(page_part.part.start_date),
    ).ministry_page


def get_ministry_page_by_slug(
    ministry_page_reading: MinistryPageReading, slug: str
) -> MinistryPage:
    for ministry_page in ministry_page_reading.ministry_pages:
        if ministry_page.slug == slug:
            return ministry_page
    part_page = _get_latest_part_page_by_slug(
        ministry_page_reading.ministry_pages, slug
    )
    if part_page is None:
        raise OfficeMinistryNotFoundException
    return part_page


def get_ministry_page_ministry_ids(
    ministry_page_reading: MinistryPageReading, ministry_page: MinistryPage
) -> list[int]:
    ministry_name_to_ministry_id = {
        ministry.name: ministry_id
        for ministry_id, ministry in ministry_page_reading.ministry_id_to_ministry.items()
    }
    return sorted(
        {ministry_name_to_ministry_id[part.name] for part in ministry_page.parts}
    )


def get_ministry_page_by_name_and_date(
    ministry_page_reading: MinistryPageReading, name: str, effective_date: date
) -> MinistryPage:
    name_page_parts = [
        page_part
        for page_part in _get_page_parts(ministry_page_reading.ministry_pages)
        if page_part.part.name == name
    ]
    if len(name_page_parts) == 0:
        raise OfficeMinistryNotFoundException
    return min(
        name_page_parts,
        key=lambda page_part: (
            _get_days_to_window(
                page_part.part.start_date, page_part.part.end_date, effective_date
            ),
            _get_start_date(page_part.part.start_date),
        ),
    ).ministry_page


def is_ministry_page_printed_at(
    ministry_page: MinistryPage, latest_sitting_date: date
) -> bool:
    return any(
        office_lane_range.printed_range.last_sitting_date.date() == latest_sitting_date
        for part in ministry_page.parts
        for office_lane_range in part.lane_ranges
    )


def is_ministry_page_former(
    ministry_page: MinistryPage, ministry_page_reading: MinistryPageReading
) -> bool:
    return ministry_page.kind != MinistryPageKind.OFFICE and not (
        is_ministry_page_printed_at(
            ministry_page, ministry_page_reading.latest_sitting_date
        )
    )


def get_ministry_ids_with_questions(session: Session) -> set[int]:
    return set(
        CRUDReport(session).get_all_ministry_ids_by_report_put_to_excluding_report_ids(
            get_taken_down_report_ids(session)
        )
    )


def is_ministry_page_with_questions(
    ministry_page: MinistryPage,
    ministry_page_reading: MinistryPageReading,
    ministry_ids_with_questions: set[int],
) -> bool:
    return ministry_page.kind == MinistryPageKind.MINISTRY and any(
        ministry_id in ministry_ids_with_questions
        for ministry_id in get_ministry_page_ministry_ids(
            ministry_page_reading, ministry_page
        )
    )
