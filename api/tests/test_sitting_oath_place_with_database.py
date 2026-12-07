from collections import Counter

import pytest
from fastapi import status
from fastapi.testclient import TestClient

pytestmark = pytest.mark.database

_PARLIAMENT_14_OPENING_PATH = "/sittings/2020-08-24"
_PARLIAMENT_15_OPENING_PATH = "/sittings/2025-09-05"
_PARLIAMENT_HOUSE = "Parliament House"
_ARTS_HOUSE = "The Arts House"
_PARLIAMENT_HOUSE_COUNT = 46
_ARTS_HOUSE_COUNT = 46
_NAMES_WITHOUT_PLACE = ("Joan Pereira", "K Shanmugam", "Tan Chuan-Jin")


def _get_attendance(api_client: TestClient, path: str) -> list[dict]:
    response = api_client.get(path)
    if response.status_code != status.HTTP_200_OK or not response.json()["attendance"]:
        pytest.skip("The scratch database holds no attendance rows for this sitting.")
    return response.json()["attendance"]


def test_the_two_rooms_of_the_14th_opening_split_the_members_46_46_and_3_with_none(
    api_client: TestClient,
) -> None:
    attendance = _get_attendance(api_client, _PARLIAMENT_14_OPENING_PATH)

    assert Counter(member["oath_place"] for member in attendance) == {
        _PARLIAMENT_HOUSE: _PARLIAMENT_HOUSE_COUNT,
        _ARTS_HOUSE: _ARTS_HOUSE_COUNT,
        None: len(_NAMES_WITHOUT_PLACE),
    }
    member_names_without_place = sorted(
        member["person_name"] for member in attendance if member["oath_place"] is None
    )
    assert tuple(member_names_without_place) == _NAMES_WITHOUT_PLACE


def test_the_15th_opening_names_no_place_for_anyone(api_client: TestClient) -> None:
    attendance = _get_attendance(api_client, _PARLIAMENT_15_OPENING_PATH)

    assert all(member["oath_place"] is None for member in attendance)
