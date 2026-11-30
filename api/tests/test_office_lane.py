from utils.office_lane import OfficeLane, get_office_lanes

_PRIME_MINISTERS_OFFICE = "Prime Minister's Office"
_LAW = "Law"
_HOME_AFFAIRS = "Home Affairs"
_FOREIGN_AFFAIRS = "Foreign Affairs"


def test_jayakumars_law_titles_give_three_ranks_under_law() -> None:
    assert get_office_lanes(
        "Minister of State, Ministry of Law and Ministry of Home Affairs",
        [_LAW, _HOME_AFFAIRS],
    ) == [
        OfficeLane(name=_LAW, role="Minister of State"),
        OfficeLane(name=_HOME_AFFAIRS, role="Minister of State"),
    ]
    assert get_office_lanes(
        "Minister for Home Affairs and Second Minister for Law", [_HOME_AFFAIRS, _LAW]
    ) == [
        OfficeLane(name=_HOME_AFFAIRS, role="Minister"),
        OfficeLane(name=_LAW, role="Second Minister"),
    ]
    assert get_office_lanes(
        "Minister for Law and Minister for Foreign Affairs", [_LAW, _FOREIGN_AFFAIRS]
    ) == [
        OfficeLane(name=_LAW, role="Minister"),
        OfficeLane(name=_FOREIGN_AFFAIRS, role="Minister"),
    ]


def test_a_title_naming_three_ministries_gives_a_lane_for_each() -> None:
    assert get_office_lanes(
        "Minister for Labour and Second Minister for Law and Home Affairs",
        ["Labour", _LAW, _HOME_AFFAIRS],
    ) == [
        OfficeLane(name="Labour", role="Minister"),
        OfficeLane(name=_LAW, role="Second Minister"),
        OfficeLane(name=_HOME_AFFAIRS, role="Second Minister"),
    ]


def test_a_deputy_prime_minister_clause_is_a_row_under_the_prime_ministers_office() -> (
    None
):
    assert get_office_lanes(
        "Second Deputy Prime Minister (Foreign Affairs)", [_FOREIGN_AFFAIRS]
    ) == [
        OfficeLane(name=_FOREIGN_AFFAIRS, role="Second Deputy Prime Minister"),
        OfficeLane(name=_PRIME_MINISTERS_OFFICE, role="Second Deputy Prime Minister"),
    ]
    assert get_office_lanes("Deputy Prime Minister and Minister for Law", [_LAW]) == [
        OfficeLane(name=_LAW, role="Minister"),
        OfficeLane(name=_PRIME_MINISTERS_OFFICE, role="Deputy Prime Minister"),
    ]


def test_the_misprint_minster_still_reads_as_deputy_prime_minister() -> None:
    assert get_office_lanes("Deputy Prime Minster and Leader of the House", []) == [
        OfficeLane(name=_PRIME_MINISTERS_OFFICE, role="Deputy Prime Minister")
    ]
    assert get_office_lanes(
        "Second Deputy Prime Minster (Foreign Affairs)", [_FOREIGN_AFFAIRS]
    ) == [
        OfficeLane(name=_FOREIGN_AFFAIRS, role="Second Deputy Prime Minister"),
        OfficeLane(name=_PRIME_MINISTERS_OFFICE, role="Second Deputy Prime Minister"),
    ]


def test_an_acting_rank_and_a_ministry_of_clause_each_keep_their_own_rank() -> None:
    assert get_office_lanes(
        "Acting Minister for Home Affairs and Minister of State, Ministry of Defence",
        [_HOME_AFFAIRS, "Defence"],
    ) == [
        OfficeLane(name=_HOME_AFFAIRS, role="Acting Minister"),
        OfficeLane(name="Defence", role="Minister of State"),
    ]


def test_an_acting_prime_minister_is_a_rank_under_the_prime_ministers_office() -> None:
    assert get_office_lanes(
        "Acting Prime Minister and Minister for Finance",
        [_PRIME_MINISTERS_OFFICE, "Finance"],
    ) == [
        OfficeLane(name=_PRIME_MINISTERS_OFFICE, role="Acting Prime Minister"),
        OfficeLane(name="Finance", role="Minister"),
    ]


def test_speaker_titles_share_one_lane_whatever_their_case_and_honorific() -> None:
    assert get_office_lanes("Mr SPEAKER", []) == [OfficeLane(name="Speaker", role="")]
    assert get_office_lanes("The Honourable Mr SPEAKER", []) == [
        OfficeLane(name="Speaker", role="")
    ]
    assert get_office_lanes("Mdm SPEAKER", []) == [OfficeLane(name="Speaker", role="")]
    assert get_office_lanes("Mr DEPUTY SPEAKER", []) == [
        OfficeLane(name="Deputy Speaker", role="")
    ]


def test_a_bare_senior_minister_heads_a_lane_named_for_the_role() -> None:
    assert get_office_lanes("Senior Minister", []) == [
        OfficeLane(name="Senior Minister", role="")
    ]


def test_a_parliamentary_secretary_keeps_the_rank_under_every_ministry() -> None:
    assert get_office_lanes(
        "Parliamentary Secretary to the Ministers for Culture, Community and Youth and Social and Family Development",
        ["Culture, Community and Youth", "Social and Family Development"],
    ) == [
        OfficeLane(name="Culture, Community and Youth", role="Parliamentary Secretary"),
        OfficeLane(
            name="Social and Family Development", role="Parliamentary Secretary"
        ),
    ]


def test_a_minister_misprinted_by_one_letter_still_gives_its_rank() -> None:
    assert get_office_lanes("Prime Ministdr", [_PRIME_MINISTERS_OFFICE]) == [
        OfficeLane(name=_PRIME_MINISTERS_OFFICE, role="Prime Minister")
    ]
    assert get_office_lanes(
        "PrimeMinister and Minister for Finance", [_PRIME_MINISTERS_OFFICE, "Finance"]
    ) == [
        OfficeLane(name=_PRIME_MINISTERS_OFFICE, role="Prime Minister"),
        OfficeLane(name="Finance", role="Minister"),
    ]
    assert get_office_lanes("Minister For Health", ["Health"]) == [
        OfficeLane(name="Health", role="Minister")
    ]


def test_a_misprinted_ministry_name_takes_the_rank_of_its_closest_clause() -> None:
    assert get_office_lanes("Minister of State, Ministry of Cutture", ["Culture"]) == [
        OfficeLane(name="Culture", role="Minister of State")
    ]
    assert get_office_lanes(
        "Minister for Communications and Information, Second Minister for Dgence and Second Minister for National Development",
        ["Communications and Information", "Defence", "National Development"],
    ) == [
        OfficeLane(name="Communications and Information", role="Minister"),
        OfficeLane(name="Defence", role="Second Minister"),
        OfficeLane(name="National Development", role="Second Minister"),
    ]


def test_a_misprinted_ministry_word_is_not_read_as_a_rank() -> None:
    assert get_office_lanes(
        "Minister of State, Prime Minister's Office and MinistrY of Community Development and Sports",
        [_PRIME_MINISTERS_OFFICE, "Community Development and Sports"],
    ) == [
        OfficeLane(name=_PRIME_MINISTERS_OFFICE, role="Minister of State"),
        OfficeLane(name="Community Development and Sports", role="Minister of State"),
    ]
