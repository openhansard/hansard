from datetime import date, datetime
from typing import Optional

from database.office_printed_range import OfficePrintedRange
from enums import OfficeClass
from middleware import ministry_page as ministry_page_middleware
from middleware.ministry_page import MinistryPage, MinistryPageKind, MinistryPagePart
from middleware.office_lane_range import OfficeLaneRange
from utils.office_lane import OfficeLane

_COMMUNICATIONS_AND_INFORMATION = "Communications and Information"
_LEADER_OF_THE_HOUSE = "Leader of the House"


def _get_lane_range(
    printed_range_id: int, office_printed: str, lane_name: str, role: str
) -> OfficeLaneRange:
    return OfficeLaneRange(
        printed_range=OfficePrintedRange(
            id=printed_range_id,
            office_printed=office_printed,
            office_class=OfficeClass.MINISTER,
            sitting_count=1,
            first_sitting_date=datetime(1985, 2, 25),
            last_sitting_date=datetime(1985, 2, 25),
            speaker_id=1,
            first_attendance_office_id=1,
            last_attendance_office_id=1,
        ),
        lane=OfficeLane(name=lane_name, role=role),
    )


def _get_part(
    name: str, end_date: Optional[date], lane_ranges: list[OfficeLaneRange]
) -> MinistryPagePart:
    return MinistryPagePart(
        name=name,
        start_date=None,
        end_date=end_date,
        renamed_to=None,
        lane_ranges=lane_ranges,
    )


def test_each_range_links_to_the_page_that_lists_it_when_two_pages_share_a_name() -> (
    None
):
    yeo_ning_hong_range = _get_lane_range(
        1,
        "Minister for Communications and Information",
        _COMMUNICATIONS_AND_INFORMATION,
        "Minister",
    )
    yaacob_ibrahim_range = _get_lane_range(
        2,
        "Minister for Communications and Information",
        _COMMUNICATIONS_AND_INFORMATION,
        "Minister",
    )
    toh_chin_chye_range = _get_lane_range(
        3, "Deputy Prime Minister and Leader of the House", _LEADER_OF_THE_HOUSE, ""
    )
    ministry_pages = [
        MinistryPage(
            slug="transport",
            name="Transport",
            kind=MinistryPageKind.MINISTRY,
            parts=[
                _get_part(
                    _COMMUNICATIONS_AND_INFORMATION,
                    date(1990, 6, 30),
                    [yeo_ning_hong_range],
                )
            ],
        ),
        MinistryPage(
            slug="digital-development-and-information",
            name="Digital Development and Information",
            kind=MinistryPageKind.MINISTRY,
            parts=[
                _get_part(_COMMUNICATIONS_AND_INFORMATION, None, [yaacob_ibrahim_range])
            ],
        ),
        MinistryPage(
            slug="leader-of-the-house",
            name=_LEADER_OF_THE_HOUSE,
            kind=MinistryPageKind.OFFICE,
            parts=[_get_part(_LEADER_OF_THE_HOUSE, None, [toh_chin_chye_range])],
        ),
    ]

    assert ministry_page_middleware._get_printed_range_id_and_lane_name_to_page_slug(
        ministry_pages
    ) == {
        (1, _COMMUNICATIONS_AND_INFORMATION): "transport",
        (2, _COMMUNICATIONS_AND_INFORMATION): "digital-development-and-information",
        (3, _LEADER_OF_THE_HOUSE): "leader-of-the-house",
    }
