from dataclasses import dataclass

from sqlmodel import Session

from crud.ministry import CRUDMinistry
from crud.office_printed_range import CRUDOfficePrintedRange
from crud.office_title_ministry import CRUDOfficeTitleMinistry
from database.ministry import Ministry
from database.office_printed_range import OfficePrintedRange
from database.office_title_ministry import OfficeTitleMinistry
from utils.office_lane import OfficeLane, get_office_lanes


@dataclass(frozen=True)
class OfficeLaneRange:
    printed_range: OfficePrintedRange
    lane: OfficeLane


def _get_office_printed_to_ministry_names(
    office_title_ministries: list[OfficeTitleMinistry],
    ministry_id_to_ministry: dict[int, Ministry],
) -> dict[str, list[str]]:
    office_printed_to_ministry_names: dict[str, list[str]] = {}
    for office_title_ministry in office_title_ministries:
        office_printed_to_ministry_names.setdefault(
            office_title_ministry.office_printed, []
        ).append(ministry_id_to_ministry[office_title_ministry.ministry_id].name)
    return office_printed_to_ministry_names


def get_lane_name_to_office_lane_ranges(
    session: Session,
) -> dict[str, list[OfficeLaneRange]]:
    printed_ranges = CRUDOfficePrintedRange(session).get_all()
    ministry_id_to_ministry = {
        ministry.id: ministry for ministry in CRUDMinistry(session).get_all()
    }
    office_printed_to_ministry_names = _get_office_printed_to_ministry_names(
        CRUDOfficeTitleMinistry(session).get_all(), ministry_id_to_ministry
    )
    office_printed_to_lanes = {
        office_printed: get_office_lanes(
            office_printed, office_printed_to_ministry_names.get(office_printed, [])
        )
        for office_printed in {
            printed_range.office_printed for printed_range in printed_ranges
        }
    }
    lane_name_to_office_lane_ranges: dict[str, list[OfficeLaneRange]] = {}
    for printed_range in printed_ranges:
        for lane in office_printed_to_lanes[printed_range.office_printed]:
            lane_name_to_office_lane_ranges.setdefault(lane.name, []).append(
                OfficeLaneRange(printed_range=printed_range, lane=lane)
            )
    return lane_name_to_office_lane_ranges
