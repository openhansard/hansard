import pytest

from utils.oath import Oath, get_oaths, is_oath_of_attendance

_PARLIAMENT_HOUSE = "Parliament House"
_ARTS_HOUSE = "The Arts House"
_REPORT_11294_LINES = (
    "**Mr Speaker** : Hon Members in Parliament House and the Arts House will now proceed to take their Oath or Affirmation of Allegiance at the respective Tables, starting with the Prime Minister and thereafter in the order as arranged.",
    "[(proc text) Members took and subscribed the Oath of Allegiance, or made Affirmation of Allegiance, in the order below: (proc text)]",
    "[(proc text) _At Parliament House_ (proc text)]",
    "[(proc text) Mr Lee Hsien Loong (Ang Mo Kio) (proc text)]",
    "  ",
    "[(proc text) _At The Arts House_ (proc text)]",
    "[(proc text) Mr Heng Swee Keat (East Coast) (proc text)]",
    "  ",
    "[(proc text) _Group 1_ – _at Parliament House_ (proc text)]",
    "[(proc text) Ms Indranee Rajah (Tanjong Pagar) (proc text)]",
    "  ",
    "[(proc text) _Group 2_ – _The Arts House_ (proc text)]",
    "[(proc text) Mr S Iswaran (West Coast) (proc text)]",
    "  ",
    "[(proc text) _Group 3 – The Arts House_ (proc text)]",
    "[(proc text) Mr Edwin Tong Chun Fai (Marine Parade) (proc text)]",
    "  ",
    "[(proc text) _Group 14 – Parliament House (In Malay)_ (proc text)]",
    "[(proc text) Ms Rahayu Mahzam (Jurong) (proc text)]",
    "  ",
    "[(proc text) _Group 15 – The Arts House_ _(In Malay)_ (proc text)]",
    "[(proc text) Mr Fahmi bin Aliman (Marine Parade) (proc text)]",
    "  ",
    "[(proc text) _Group 20 – Parliament House_ (proc text)]",
    "[(proc text) Ms Hazel Poa (Non-Constituency) (proc text)]",
    "[(proc text) Assoc Prof Dr Muhammad Faishal Ibrahim (Nee Soon) (proc text)]",
)
_REPORT_47940_LINES = (
    "[(proc text) Members took and subscribed the Oath of Allegiance, or made Affirmation of Allegiance, in the order below: (proc text)]",
    "[(proc text) _Group 1_ (proc text)]",
    "[(proc text) Mr Lawrence Wong (Marsiling-Yew Tee) (proc text)]",
    "[(proc text) _Group 10 (In Malay)_ (proc text)]",
    "[(proc text) Mr Saktiandi Supaat (Bishan-Toa Payoh) (proc text)]",
)


def test_each_heading_shape_of_report_11294_sets_its_place() -> None:
    oaths = get_oaths("\n".join(_REPORT_11294_LINES))

    assert [(oath.place, oath.name, oath.constituency) for oath in oaths] == [
        (_PARLIAMENT_HOUSE, "Mr Lee Hsien Loong", "Ang Mo Kio"),
        (_ARTS_HOUSE, "Mr Heng Swee Keat", "East Coast"),
        (_PARLIAMENT_HOUSE, "Ms Indranee Rajah", "Tanjong Pagar"),
        (_ARTS_HOUSE, "Mr S Iswaran", "West Coast"),
        (_ARTS_HOUSE, "Mr Edwin Tong Chun Fai", "Marine Parade"),
        (_PARLIAMENT_HOUSE, "Ms Rahayu Mahzam", "Jurong"),
        (_ARTS_HOUSE, "Mr Fahmi bin Aliman", "Marine Parade"),
        (_PARLIAMENT_HOUSE, "Ms Hazel Poa", "Non-Constituency"),
        (_PARLIAMENT_HOUSE, "Assoc Prof Dr Muhammad Faishal Ibrahim", "Nee Soon"),
    ]


def test_a_heading_that_names_no_place_gives_its_oaths_no_place() -> None:
    assert get_oaths("\n".join(_REPORT_47940_LINES)) == []


def test_an_oath_before_any_heading_has_no_place() -> None:
    assert get_oaths("[(proc text) Mr Lee Hsien Loong (Ang Mo Kio) (proc text)]") == []


@pytest.mark.parametrize(
    ("oath_name", "oath_constituency", "attendance_name", "attendance_constituency"),
    [
        ("Mr Lee Hsien Loong", "Ang Mo Kio", "Lee Hsien Loong", "Ang Mo Kio"),
        (
            "Mr Fahmi bin Aliman",
            "Marine Parade",
            "Mohd Fahmi Bin Aliman",
            "Marine Parade",
        ),
        ("Mr Sharael Taha", "Pasir Ris", "Sharael Bin Mohd Taha", "Pasir Ris-Punggol"),
        ("Ms Hazel Poa", "Non-Constituency", "Hazel Poa", "Non-Constituency Member"),
        (
            "Assoc Prof Dr Muhammad Faishal Ibrahim",
            "Nee Soon",
            "Muhammad Faishal Ibrahim",
            "Nee Soon",
        ),
    ],
)
def test_an_oath_matches_the_attendance_row_it_names(
    oath_name: str,
    oath_constituency: str,
    attendance_name: str,
    attendance_constituency: str,
) -> None:
    oath = Oath(_PARLIAMENT_HOUSE, oath_name, oath_constituency)

    assert is_oath_of_attendance(oath, attendance_name, attendance_constituency)


@pytest.mark.parametrize(
    ("oath_name", "attendance_name", "attendance_constituency"),
    [
        ("Mr Desmond Lee", "Desmond Tan", "West Coast"),
        ("Mr Desmond Lee", "Desmond Lee", "Tampines"),
        ("Mr Desmond Lee", "", "West Coast"),
        ("Mr", "Desmond Lee", "West Coast"),
    ],
)
def test_an_oath_does_not_match_another_member_or_constituency(
    oath_name: str, attendance_name: str, attendance_constituency: str
) -> None:
    oath = Oath(_ARTS_HOUSE, oath_name, "West Coast")

    assert not is_oath_of_attendance(oath, attendance_name, attendance_constituency)
