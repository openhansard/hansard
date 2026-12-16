import pytest

from exceptions.search import (
    SearchConnectorWithoutOperandException,
    SearchTooManyAlternativesException,
    SearchTooManyDistanceChecksException,
    SearchWildcardInNegatedProximityException,
    SearchWildcardRootTooShortException,
)
from utils.search_query import (
    SearchQueryGroup,
    SearchQueryProximity,
    SearchQueryTerm,
    _get_all_search_query_groups,
    _get_query_to_parse,
    get_exact_form_pattern,
    get_excluded_term_groups,
    get_group_websearch_query,
    get_python_exact_form_pattern,
    get_quoted_terms,
    get_search_query_distance_check_count,
    get_search_query_group_count,
    get_search_query_groups,
    get_split_phrase_websearch_query,
    get_stemmed_websearch_query,
    get_unquoted_terms,
    get_websearch_query,
    get_wildcard_leading_parts,
    get_wildcard_pattern,
    is_capitals_term,
    is_connector_without_operand_in_query,
    is_operator_word_in_query,
    is_query_only_excluded_words,
    is_quote_in_query,
    is_short_wildcard_root_in_query,
    is_wildcard_in_negated_proximity_in_query,
    is_wildcard_word_beside_another_term,
)
from validators.search import (
    MAX_SEARCH_QUERY_GROUP_COUNT,
    validate_can_get_report_matched_words,
)


@pytest.mark.parametrize(
    ("query", "expected_websearch_query"),
    [
        ("housing", "housing"),
        ("housing OR flats grants", "housing grants OR flats grants"),
        ("housing or flats", "housing flats"),
        ("housing - flats", "housing flats"),
        ("housing -flats", "housing -flats"),
        ("HEAD S - MINISTRY OF MANPOWER", "HEAD S MINISTRY OF MANPOWER"),
        ("housing -", "housing"),
        ('housing - "flats"', 'housing "flats"'),
        ("housing -OR flats", "housing flats"),
        ("OR housing", "housing"),
        ("or housing OR", "housing"),
        ("housing OR OR flats", "housing OR flats"),
        ('"housing"grants', '"housing" grants'),
        ("“housing” grants", '"housing" grants'),
        ('"unclosed housing', '"unclosed housing"'),
        ('"housing" "") x', '"housing" x'),
        ('"" housing', "housing"),
        ("(housing), flats.", "housing flats"),
        ("x-ray", "x-ray"),
        ("Ong Kian-Min", "Ong Kian-Min"),
        ("covid-19", "covid-19"),
        ("well-being", "well-being"),
        ("housing -kian-min", "housing -kian-min"),
        ('housing -"public flats" grants', "housing grants"),
        ('"housing" - "flats"', '"housing" "flats"'),
        ('"housing" -"flats"', '"housing"'),
        ('"Minister for Housing"', '"Minister for Housing"'),
        ('-"House"', ""),
        ('housing OR -"House"', "housing"),
    ],
)
def test_the_websearch_query_keeps_the_user_s_operators(
    query: str, expected_websearch_query: str
) -> None:
    assert (
        get_websearch_query(get_search_query_groups(query)) == expected_websearch_query
    )


@pytest.mark.parametrize(
    ("query", "expected_split_words"),
    [
        ("Kian-Min", ("Kian", "Min")),
        ("(Kian-Min),", ("Kian", "Min")),
        ("x-ray", ("x", "ray")),
        ("well-being", ()),
        ("follow-up", ()),
        ("to-do", ()),
        ("do-or-die", ()),
        ("covid-19", ()),
        ("housing", ()),
        ("-kian-min", ()),
    ],
)
def test_a_hyphenated_word_is_split_only_when_no_part_is_a_stop_word(
    query: str, expected_split_words: tuple[str, ...]
) -> None:
    groups = get_search_query_groups(f"ong {query}")

    assert groups[0].terms[-1].split_words == expected_split_words


def test_a_split_hyphenated_word_keeps_its_hyphen_and_gets_a_phrase_query() -> None:
    term = get_search_query_groups("Kian-Min")[0].terms[0]

    assert term.words == ("Kian-Min",)
    assert get_split_phrase_websearch_query(term) == '"Kian Min"'


def test_a_query_is_split_into_or_groups_of_terms() -> None:
    assert get_search_query_groups('housing -flats OR "public housing"') == (
        SearchQueryGroup(
            terms=(
                SearchQueryTerm(words=("housing",), is_quoted=False, is_excluded=False),
                SearchQueryTerm(words=("flats",), is_quoted=False, is_excluded=True),
            )
        ),
        SearchQueryGroup(
            terms=(
                SearchQueryTerm(words=("housing",), is_quoted=False, is_excluded=False),
                SearchQueryTerm(
                    words=("public", "housing"), is_quoted=True, is_excluded=False
                ),
            )
        ),
    )


@pytest.mark.parametrize(
    ("query", "expected_pattern"),
    [
        (
            '"co-payment"',
            r"(?<![[:alnum:]])(?<![[:alnum:]]-)co\-payment(?![[:alnum:]])(?!-[[:alnum:]])",
        ),
        (
            '"House\'s"',
            "(?<![[:alnum:]])(?<![[:alnum:]]-)House['\u2019]s(?![[:alnum:]])(?!-[[:alnum:]])",
        ),
        (
            '"House\u2019s"',
            "(?<![[:alnum:]])(?<![[:alnum:]]-)House['\u2019]s(?![[:alnum:]])(?!-[[:alnum:]])",
        ),
        (
            '"public housing"',
            "(?<![[:alnum:]])(?<![[:alnum:]]-)public[^[:alnum:]]+housing(?![[:alnum:]])(?!-[[:alnum:]])",
        ),
        (
            '"a.b*c"',
            r"(?<![[:alnum:]])(?<![[:alnum:]]-)a\.b\*c(?![[:alnum:]])(?!-[[:alnum:]])",
        ),
        (
            '"IPOS"',
            "(?<![[:alnum:]])(?<![[:alnum:]]-)IPOS(?![[:alnum:]])(?!-[[:alnum:]])",
        ),
    ],
)
def test_a_quoted_term_becomes_an_exact_form_pattern(
    query: str, expected_pattern: str
) -> None:
    first_term = get_search_query_groups(query)[0].terms[0]

    assert get_exact_form_pattern(first_term.words) == expected_pattern


@pytest.mark.parametrize(
    "query", ['"IPOS"', "#IPOS", "\u201cIPOS\u201d", '"IPOS', '"IPOS,"', '"COVID"']
)
def test_one_quoted_word_of_two_to_five_capitals_asks_for_capitals(query: str) -> None:
    first_term = get_search_query_groups(query)[0].terms[0]

    assert first_term.is_quoted
    assert is_capitals_term(first_term.words)


@pytest.mark.parametrize(
    "query",
    [
        '"ipos"',
        '"IPOs"',
        '"S"',
        '"MINDEF"',
        '"COVID-19"',
        '"HDB\'s"',
        '"GST voucher"',
        '"LEE Kuan Yew"',
        '"LEE KUAN YEW"',
        '"8 PM"',
        '"CPF LIFE"',
        '"HDB/URA"',
        "HDB/URA",
        "A*STAR",
    ],
)
def test_every_other_quoted_term_ignores_capitals(query: str) -> None:
    first_term = get_search_query_groups(query)[0].terms[0]

    assert first_term.is_quoted
    assert not is_capitals_term(first_term.words)


@pytest.mark.parametrize(
    ("query", "text", "expected_marked_texts"),
    [
        ('"IPOS"', "IPOS, IPOs, IPOS-led and IPOS\u2019s", ["IPOS", "IPOS"]),
        ('"ipos"', "IPOS and IPOs", ["IPOS", "IPOs"]),
        ('"LEE Kuan Yew"', "Mr Lee Kuan Yew", ["Lee Kuan Yew"]),
        ('"POFMA"', "POFMA\u00b2 and POFMA\u2074 apply", ["POFMA", "POFMA"]),
        ('"to be"', "To be or not to\nbe", ["To be", "to\nbe"]),
        ('"employment"', "Re-employment", []),
        ("A*STAR", "A*STAR, STAR", ["A*STAR"]),
        (
            "Malay/Muslim",
            "Malay/Muslim, malay muslim",
            ["Malay/Muslim", "malay muslim"],
        ),
    ],
)
def test_a_quoted_term_is_marked_by_the_search_rule(
    query: str, text: str, expected_marked_texts: list[str]
) -> None:
    first_term = get_search_query_groups(query)[0].terms[0]

    assert (
        get_python_exact_form_pattern(first_term.words).findall(text)
        == expected_marked_texts
    )


def test_the_quoted_terms_keep_only_positive_quoted_terms() -> None:
    groups = get_search_query_groups('"public housing" OR "flats" grants -"House"')

    assert _get_term_words(get_quoted_terms(groups)) == ["public housing", "flats"]


def test_the_stemmed_query_and_the_unquoted_terms_leave_out_quoted_terms() -> None:
    groups = get_search_query_groups('"housing" grants OR flats -rent')

    assert get_stemmed_websearch_query(groups) == "grants OR flats"
    assert _get_term_words(get_unquoted_terms(groups)) == ["grants", "flats"]


@pytest.mark.parametrize("query", ['"housing"', "“housing”", '"'])
def test_a_quote_character_is_detected(query: str) -> None:
    assert is_quote_in_query(query)


def test_a_query_without_a_quote_character_is_not_detected() -> None:
    assert not is_quote_in_query("housing -flats")


def test_a_group_query_drops_excluded_quoted_terms_only() -> None:
    group = get_search_query_groups('housing -"House" -flats')[0]

    assert get_group_websearch_query(group.terms) == "housing -flats"


def test_excluded_term_groups_keep_only_the_excluded_terms_of_each_group() -> None:
    assert get_excluded_term_groups('-housing -"public flats" OR tax -grants') == (
        SearchQueryGroup(
            terms=(
                SearchQueryTerm(words=("housing",), is_quoted=False, is_excluded=True),
                SearchQueryTerm(
                    words=("public", "flats"), is_quoted=True, is_excluded=True
                ),
                SearchQueryTerm(words=("grants",), is_quoted=False, is_excluded=True),
            )
        ),
        SearchQueryGroup(
            terms=(
                SearchQueryTerm(words=("housing",), is_quoted=False, is_excluded=True),
                SearchQueryTerm(words=("grants",), is_quoted=False, is_excluded=True),
            )
        ),
    )


@pytest.mark.parametrize("query", ["", "housing", "housing OR tax"])
def test_a_query_with_no_excluded_word_has_no_excluded_term_groups(
    query: str,
) -> None:
    assert get_excluded_term_groups(query) == ()


def test_a_group_of_only_excluded_words_is_left_out_of_the_websearch_query() -> None:
    groups = get_search_query_groups("housing OR -other")

    assert len(groups) == 1
    assert get_websearch_query(groups) == "housing"


@pytest.mark.parametrize(
    ("query", "expected_websearch_query"),
    [
        ("hawker rent OR lease", "hawker rent OR hawker lease"),
        ("tax or budget", "tax budget"),
        ("not guilty", "not guilty"),
        ("CPF OR HDB", "CPF OR HDB"),
        ("POFMA NOT FICA", "POFMA -FICA"),
        (
            "SINGAPOREANS NOT COVERED BY MEDISHIELD",
            "SINGAPOREANS NOT COVERED BY MEDISHIELD",
        ),
        ("FOREIGN HONOURS OR TITLES", "FOREIGN HONOURS TITLES"),
        ('"substantive assistance" NOT courier', '"substantive assistance" -courier'),
        (
            '"substantive assistance" AND NOT courier',
            '"substantive assistance" -courier',
        ),
        (
            '"substantive assistance" BUT NOT courier',
            '"substantive assistance" -courier',
        ),
        ('"substantive assistance" % courier', '"substantive assistance" -courier'),
        (
            '"substantive assistance" NOT (courier OR trafficker)',
            '"substantive assistance" -courier -trafficker',
        ),
        (
            '"substantive assistance" AND (courier OR trafficker)',
            '"substantive assistance" courier OR "substantive assistance" trafficker',
        ),
        ("vaping (sale OR import)", "vaping sale OR vaping import"),
        ("rent /s lease", "rent lease"),
        ("rent w/s lease", "rent lease"),
        ("rent /p lease", "rent lease"),
        ("rent w/p lease", "rent lease"),
        ("rent & lease", "rent lease"),
        ("law /3 order", "law order"),
        ("law w/3 order", "law order"),
        ("law W/3 order", "law order"),
        ("law +3 order", "law order"),
        ("law pre/3 order", "law order"),
        ("law near/3 order", "law order"),
        ("law NEAR/3 order", "law order"),
        ("law onear/3 order", "law order"),
        ("law NEAR order", "law order"),
        ("hawker +s rent", "hawker rent"),
        ("hawker +p rent", "hawker rent"),
        ("hawker pre/s rent", "hawker rent"),
        ("hawker pre/p rent", "hawker rent"),
        ("law near order", "law near order"),
        (
            "OPEN SPACE NEAR BLOCK 609, YISHUN STREET 61",
            "OPEN SPACE BLOCK 609 YISHUN STREET 61",
        ),
        (
            "ROADS NEAR SINGAPORE GENERAL HOSPITAL",
            "ROADS NEAR SINGAPORE GENERAL HOSPITAL",
        ),
        ("Art 12", '"article 12"'),
        ("cl 5", '"clause 5"'),
        ("s 33B", '"section 33B"'),
    ],
)
def test_the_legal_database_operators_are_read_as_the_adr_describes(
    query: str, expected_websearch_query: str
) -> None:
    assert (
        get_websearch_query(get_search_query_groups(query)) == expected_websearch_query
    )


def test_or_binds_before_and() -> None:
    assert len(get_search_query_groups("hawker rent OR lease")) == 2


@pytest.mark.parametrize("query", ["a (b (c OR d) OR e)", "a (b OR (c OR d))"])
def test_a_bracket_inside_a_bracket_is_not_read_as_a_second_level(
    query: str,
) -> None:
    assert get_search_query_group_count(query) == 3


def test_a_bracket_inside_a_bracket_is_flattened_into_the_outer_one() -> None:
    assert get_websearch_query(get_search_query_groups("a (b OR (c OR d))")) == (
        "a b OR a c OR a d"
    )


@pytest.mark.parametrize(
    ("query", "expected_is_only_excluded_words"),
    [
        ("NOT courier", True),
        ("% courier", True),
        ("courier NOT trafficker", False),
    ],
)
def test_a_query_of_only_excluded_words_is_detected_with_not_and_percent(
    query: str, expected_is_only_excluded_words: bool
) -> None:
    assert is_query_only_excluded_words(query) == expected_is_only_excluded_words


def test_four_bracket_pairs_of_two_alternatives_are_at_the_group_limit() -> None:
    query = "(a OR b) (c OR d) (e OR f) (g OR h)"

    assert get_search_query_group_count(query) == MAX_SEARCH_QUERY_GROUP_COUNT == 16
    validate_can_get_report_matched_words(query)


def test_five_bracket_pairs_of_two_alternatives_are_over_the_group_limit() -> None:
    query = "(a OR b) (c OR d) (e OR f) (g OR h) (i OR j)"

    assert get_search_query_group_count(query) == 32
    with pytest.raises(SearchTooManyAlternativesException):
        validate_can_get_report_matched_words(query)


def _get_term_words(terms: tuple[SearchQueryTerm, ...]) -> list[str]:
    return [" ".join(term.words) for term in terms]


def _describe_proximities(
    proximities: tuple[SearchQueryProximity, ...],
) -> list[tuple[tuple[str, ...], tuple[str, ...], int, bool, bool]]:
    return [
        (
            tuple(word for term in proximity.left_terms for word in term.words),
            tuple(word for term in proximity.right_terms for word in term.words),
            proximity.distance,
            proximity.is_ordered,
            proximity.is_negated,
        )
        for proximity in proximities
    ]


def _get_only_group(query: str) -> SearchQueryGroup:
    groups = _get_all_search_query_groups(query)
    assert len(groups) == 1
    return groups[0]


def _get_wildcard_term(query: str) -> SearchQueryTerm:
    return get_search_query_groups(query)[0].terms[0]


@pytest.mark.parametrize(
    ("query", "expected_distance", "expected_is_ordered"),
    [
        ("law /3 order", 4, False),
        ("law w/3 order", 4, False),
        ("law W/3 order", 4, False),
        ("law near/3 order", 4, False),
        ("law NEAR/3 order", 4, False),
        ("law +3 order", 4, True),
        ("law pre/3 order", 4, True),
        ("law PRE/3 order", 4, True),
        ("law onear/3 order", 4, True),
        ("law ONEAR/3 order", 4, True),
        ("law /s order", 26, False),
        ("law w/s order", 26, False),
        ("law +s order", 26, True),
        ("law pre/s order", 26, True),
        ("law /0 order", 1, False),
        ("law /25 order", 26, False),
    ],
)
def test_a_distance_checked_connector_gives_one_proximity(
    query: str, expected_distance: int, expected_is_ordered: bool
) -> None:
    group = _get_only_group(query)

    assert _get_term_words(group.terms) == ["law", "order"]
    assert _describe_proximities(group.proximities) == [
        (("law",), ("order",), expected_distance, expected_is_ordered, False)
    ]


@pytest.mark.parametrize(
    "query",
    [
        "law /p order",
        "law w/p order",
        "law +p order",
        "law pre/p order",
        "law & order",
        "law /26 order",
        "law /50 order",
    ],
)
def test_a_same_paragraph_connector_gives_no_proximity(query: str) -> None:
    group = _get_only_group(query)

    assert _get_term_words(group.terms) == ["law", "order"]
    assert group.proximities == ()


def test_near_alone_is_ten_words_in_either_order() -> None:
    assert _describe_proximities(_get_only_group("law NEAR order").proximities) == [
        (("law",), ("order",), 11, False, False)
    ]


def test_lowercase_near_is_a_word() -> None:
    group = _get_only_group("law near order")

    assert _get_term_words(group.terms) == ["law", "near", "order"]
    assert group.proximities == ()


def test_near_in_a_title_in_capitals_is_a_word() -> None:
    group = _get_only_group("ROADS NEAR SINGAPORE GENERAL HOSPITAL")

    assert _get_term_words(group.terms) == [
        "ROADS",
        "NEAR",
        "SINGAPORE",
        "GENERAL",
        "HOSPITAL",
    ]
    assert group.proximities == ()


def test_a_chain_resolves_the_smaller_distance_first() -> None:
    assert _describe_proximities(_get_only_group("a /3 b /5 c").proximities) == [
        (("a",), ("b",), 4, False, False),
        (("a", "b"), ("c",), 6, False, False),
    ]


def test_a_chain_resolves_the_smaller_distance_first_from_the_right() -> None:
    assert _describe_proximities(_get_only_group("a /5 b /3 c").proximities) == [
        (("b",), ("c",), 4, False, False),
        (("a",), ("b", "c"), 6, False, False),
    ]


def test_a_bracket_operand_gives_a_proximity_for_each_of_its_words() -> None:
    assert _describe_proximities(_get_only_group("(law order) /3 act").proximities) == [
        (("law",), ("act",), 4, False, False),
        (("order",), ("act",), 4, False, False),
    ]


def test_a_bracket_of_alternatives_gives_a_group_for_each_alternative() -> None:
    groups = get_search_query_groups("(law OR legal) /3 order")

    assert len(groups) == 2
    assert [_describe_proximities(group.proximities) for group in groups] == [
        [(("law",), ("order",), 4, False, False)],
        [(("legal",), ("order",), 4, False, False)],
    ]


def test_a_connector_inside_a_bracket_is_read_inside_the_bracket() -> None:
    proximities = _describe_proximities(
        _get_only_group("(impair! /5 vision) /s pedestrian").proximities
    )

    assert (("impair!",), ("vision",), 6, False, False) in proximities
    assert len(proximities) == 3


@pytest.mark.parametrize(
    "query",
    [
        "trust NOT w/5 charitable",
        "trust AND NOT w/5 charitable",
        "trust BUT NOT w/5 charitable",
    ],
)
def test_a_negated_connector_gives_one_negated_proximity(query: str) -> None:
    group = _get_only_group(query)

    assert _get_term_words(group.terms) == ["trust"]
    assert _describe_proximities(group.proximities) == [
        (("trust",), ("charitable",), 6, False, True)
    ]
    assert _get_term_words(get_unquoted_terms((group,))) == ["trust"]


@pytest.mark.parametrize(
    "query", ["trust NOT /p charitable", "trust NOT /50 charitable"]
)
def test_a_negated_same_paragraph_connector_reads_as_a_plain_exclusion(
    query: str,
) -> None:
    group = _get_only_group(query)

    assert get_websearch_query((group,)) == "trust -charitable"
    assert group.proximities == ()
    assert group.excluded_units == ()


@pytest.mark.parametrize(
    "query",
    [
        "/3 law",
        "law /3",
        "law /3 /5 order",
        "law /3 NOT order",
        "law /3 -order",
        "law NOT /3",
        "& rent",
        "law /p",
        "-(law OR legal) /3 order",
        "law OR -legal /3 order",
        "% income NOT w/3 tax",
        "% income /3 (tax -duty)",
        "-(law OR legal) /p order",
        "law OR -legal /p order",
        "% income /p (tax -duty)",
    ],
)
def test_a_connector_without_an_operand_is_detected(query: str) -> None:
    assert is_connector_without_operand_in_query(query)


@pytest.mark.parametrize(
    "query",
    [
        "law /3 order",
        "-law /3 order",
        "% income /3 tax",
        "% income /p tax",
        "% income & tax",
        "tax % income /p rate",
    ],
)
def test_a_connector_with_an_operand_on_each_side_is_not_detected(query: str) -> None:
    assert not is_connector_without_operand_in_query(query)


@pytest.mark.parametrize(
    "query",
    [
        "% income /3 tax",
        "NOT income /3 tax",
        "AND NOT income /3 tax",
        "BUT NOT income /3 tax",
        "-income /3 tax",
    ],
)
def test_an_exclusion_before_a_connector_leaves_out_the_whole_unit(
    query: str,
) -> None:
    group = _get_only_group(query)

    assert group.terms == ()
    assert group.proximities == ()
    assert len(group.excluded_units) == 1
    assert _get_term_words(group.excluded_units[0].terms) == ["income", "tax"]
    assert _describe_proximities(group.excluded_units[0].proximities) == [
        (("income",), ("tax",), 4, False, False)
    ]


def test_a_unit_is_left_out_beside_the_terms_that_follow_a_space() -> None:
    group = _get_only_group("tax taxation % income /3 tax taxation")

    assert _get_term_words(group.terms) == ["tax", "taxation", "taxation"]
    assert _get_term_words(group.excluded_units[0].terms) == ["income", "tax"]
    assert _get_term_words(get_unquoted_terms((group,))) == ["tax", "taxation"]


def test_a_bracket_of_alternatives_in_a_left_out_unit_gives_a_unit_for_each() -> None:
    group = _get_only_group("% income /3 (tax OR duty)")

    assert group.terms == ()
    assert [_get_term_words(unit.terms) for unit in group.excluded_units] == [
        ["income", "tax"],
        ["income", "duty"],
    ]


def test_a_unit_after_not_keeps_the_term_before_it() -> None:
    group = _get_only_group("trust NOT income /3 tax")

    assert _get_term_words(group.terms) == ["trust"]
    assert len(group.excluded_units) == 1


@pytest.mark.parametrize(
    ("query", "expected_is_only_excluded_words"),
    [
        ("% income /3 tax", True),
        ("tax % income /3 tax", False),
        ("% income /p tax", True),
        ("tax % income /p rate", False),
    ],
)
def test_a_query_of_only_a_left_out_unit_is_only_excluded_words(
    query: str, expected_is_only_excluded_words: bool
) -> None:
    assert is_query_only_excluded_words(query) == expected_is_only_excluded_words


def test_a_same_paragraph_connector_extends_a_unit_after_a_term() -> None:
    group = _get_only_group("tax % income /p rate")

    assert _get_term_words(group.terms) == ["tax"]
    assert len(group.excluded_units) == 1
    assert _get_term_words(group.excluded_units[0].terms) == ["income", "rate"]
    assert group.excluded_units[0].proximities == ()


@pytest.mark.parametrize(
    "query",
    [
        "% income /p tax",
        "% income & tax",
        "% income w/p tax",
        "% income +p tax",
        "% income pre/p tax",
        "% income /50 tax",
    ],
)
def test_a_same_paragraph_connector_in_a_left_out_unit_leaves_out_both_words(
    query: str,
) -> None:
    group = _get_only_group(query)

    assert group.terms == ()
    assert len(group.excluded_units) == 1
    assert _get_term_words(group.excluded_units[0].terms) == ["income", "tax"]
    assert group.excluded_units[0].proximities == ()


def test_a_distance_checked_and_a_same_paragraph_connector_share_one_unit() -> None:
    group = _get_only_group("% income /3 tax /p rate")

    assert len(group.excluded_units) == 1
    assert _get_term_words(group.excluded_units[0].terms) == ["income", "tax", "rate"]
    assert _describe_proximities(group.excluded_units[0].proximities) == [
        (("income",), ("tax",), 4, False, False)
    ]


def test_a_space_ends_a_left_out_unit_that_a_same_paragraph_connector_began() -> None:
    group = _get_only_group("% income /p tax rate")

    assert _get_term_words(group.terms) == ["rate"]
    assert _get_term_words(group.excluded_units[0].terms) == ["income", "tax"]


def test_a_same_paragraph_connector_before_a_bracket_gives_a_unit_for_each() -> None:
    group = _get_only_group("% income /p (tax OR duty)")

    assert [_get_term_words(unit.terms) for unit in group.excluded_units] == [
        ["income", "tax"],
        ["income", "duty"],
    ]


def test_not_before_a_word_and_a_same_paragraph_connector_leaves_out_the_unit() -> None:
    group = _get_only_group("trust NOT charitable /p purpose")

    assert _get_term_words(group.terms) == ["trust"]
    assert _get_term_words(group.excluded_units[0].terms) == [
        "charitable",
        "purpose",
    ]


def test_not_before_a_same_paragraph_connector_excludes_the_next_word_only() -> None:
    group = _get_only_group("trust NOT /p charitable")

    assert get_websearch_query((group,)) == "trust -charitable"
    assert group.excluded_units == ()


def test_a_same_paragraph_connector_after_not_and_a_word_starts_a_unit() -> None:
    group = _get_only_group("trust NOT /p charitable /p purpose")

    assert _get_term_words(group.terms) == ["trust"]
    assert _get_term_words(group.excluded_units[0].terms) == [
        "charitable",
        "purpose",
    ]


@pytest.mark.parametrize(
    ("query", "expected_is_wildcard_in_negated_proximity"),
    [
        ("house NOT w/5 housing!", True),
        ("housing! NOT w/5 policy", True),
        ("% housing! /3 policy", True),
        ("% housing! /p policy", True),
        ("housing! /5 policy", False),
        ("housing! /p policy", False),
        ("-housing!", False),
        ("housing! -policy", False),
    ],
)
def test_a_wildcard_under_a_negation_is_detected(
    query: str, expected_is_wildcard_in_negated_proximity: bool
) -> None:
    assert (
        is_wildcard_in_negated_proximity_in_query(query)
        == expected_is_wildcard_in_negated_proximity
    )


def test_a_negated_connectors_word_joined_to_a_unit_is_required_in_the_api() -> None:
    group = _get_only_group("trust NOT w/5 charitable /3 purpose")

    assert _get_term_words(group.terms) == ["trust", "charitable", "purpose"]
    assert _get_term_words(get_unquoted_terms((group,))) == [
        "trust",
        "charitable",
        "purpose",
    ]


@pytest.mark.parametrize(
    "query", ["crim!", "crim*", "Moham*d", "organi?ation", "crim!n?l"]
)
def test_a_word_with_a_mark_after_a_root_of_three_letters_is_one_wildcard_term(
    query: str,
) -> None:
    group = _get_only_group(query)

    assert len(group.terms) == 1
    assert group.terms[0].words == (query,)
    assert group.terms[0].is_wildcard
    assert not is_short_wildcard_root_in_query(query)


@pytest.mark.parametrize(
    ("query", "expected_websearch_query"),
    [
        ("cr!m!", "cr!m"),
        ("co*op", "co*op"),
        ("re-employ!", "re-employ"),
        ("3*star", "3*star"),
        ("A*STAR/NUS", "A*STAR/NUS"),
    ],
)
def test_a_mark_inside_a_word_or_after_a_hyphen_reads_as_today(
    query: str, expected_websearch_query: str
) -> None:
    assert (
        get_websearch_query(get_search_query_groups(query)) == expected_websearch_query
    )
    assert not is_short_wildcard_root_in_query(query)
    assert not any(term.is_wildcard for term in _get_only_group(query).terms)


@pytest.mark.parametrize(
    "query",
    [
        "A*STAR",
        "A*STAR,",
        "'A*STAR'",
        "(A*STAR)",
        '"A*STAR"',
        "#A*STAR",
        "A*STAR's",
        "A*STAR\u2019s",
    ],
)
def test_a_name_that_opens_with_a_and_an_asterisk_reads_as_quoted(query: str) -> None:
    assert get_websearch_query(get_search_query_groups(query)) == '"A*STAR"'


def test_an_excluded_name_with_an_asterisk_is_an_excluded_quoted_term() -> None:
    term = _get_only_group("science -A*STAR").terms[1]

    assert term.words == ("A*STAR",)
    assert term.is_quoted
    assert term.is_excluded


def test_a_trailing_question_mark_is_punctuation() -> None:
    assert get_websearch_query(get_search_query_groups("what?")) == "what"


def test_a_lone_asterisk_is_skipped() -> None:
    assert get_search_query_groups("*") == ()


@pytest.mark.parametrize("query", ["co!", "ab*"])
def test_a_trailing_mark_after_a_short_root_is_detected(query: str) -> None:
    assert is_short_wildcard_root_in_query(query)


def test_a_wildcard_word_in_quotes_is_a_quoted_word() -> None:
    term = _get_only_group('"crim!"').terms[0]

    assert term.words == ("crim",)
    assert term.is_quoted
    assert not term.is_wildcard


def test_an_excluded_wildcard_word_is_an_excluded_wildcard_term() -> None:
    term = _get_only_group("-crim!").terms[0]

    assert term.words == ("crim!",)
    assert term.is_excluded
    assert term.is_wildcard


def test_a_wildcard_root_gives_its_leading_parts_after_the_shortest_root() -> None:
    assert get_wildcard_leading_parts(_get_wildcard_term("housing!")) == (
        "hou",
        "hous",
        "housi",
        "housin",
    )
    assert get_wildcard_leading_parts(_get_wildcard_term("con!")) == ()


@pytest.mark.parametrize("query", ["organi?ation", "Moham*d", "employ!-related"])
def test_a_wildcard_pattern_inside_a_word_has_a_start_and_one_end(
    query: str,
) -> None:
    pattern = get_wildcard_pattern(_get_wildcard_term(query))

    assert pattern.startswith("(?<![[:alnum:]])")
    assert pattern.endswith("(?![[:alnum:]])")
    assert "(?!-[[:alnum:]])" not in pattern


def test_a_wildcard_pattern_ending_in_a_mark_has_no_end() -> None:
    pattern = get_wildcard_pattern(_get_wildcard_term("crim!"))

    assert pattern.startswith("(?<![[:alnum:]])")
    assert "(?!" not in pattern


def test_an_exact_word_mark_reads_as_quotes() -> None:
    assert _get_query_to_parse("#negligence") == '"negligence"'
    term = _get_only_group("#negligence").terms[0]
    assert term.words == ("negligence",)
    assert term.is_quoted


def test_an_excluded_exact_word_mark_is_an_excluded_quoted_term() -> None:
    term = _get_only_group("-#negligence").terms[0]

    assert term.words == ("negligence",)
    assert term.is_quoted
    assert term.is_excluded


def test_an_exact_word_mark_inside_quotes_is_left_as_typed() -> None:
    assert _get_query_to_parse('"#negligence"') == '"#negligence"'


@pytest.mark.parametrize(
    ("query", "expected_distance_check_count"),
    [
        ("government /25 policy", 52),
        ("(a OR b) /25 c", 104),
        ("a /3 b /5 c", 32),
        ("a /25 b /25 c", 156),
        ("(a OR b) /25 (c OR d)", 208),
        ("law +3 order", 4),
        ("% income /3 tax", 8),
        ("% income /3 (tax OR duty)", 16),
        ("% income /p tax", 0),
        ("% income /3 tax /p rate", 8),
    ],
)
def test_the_distance_check_count_sums_the_phrase_checks(
    query: str, expected_distance_check_count: int
) -> None:
    assert get_search_query_distance_check_count(query) == expected_distance_check_count


@pytest.mark.parametrize(
    ("words", "expected_exception"),
    [
        ("law /3", SearchConnectorWithoutOperandException),
        ("co!", SearchWildcardRootTooShortException),
        ("house NOT w/5 housing!", SearchWildcardInNegatedProximityException),
        ("(a OR b) /25 (c OR d)", SearchTooManyDistanceChecksException),
        ("a /25 b /25 c", SearchTooManyDistanceChecksException),
    ],
)
def test_the_matched_words_validator_refuses_each_new_failure_mode(
    words: str, expected_exception: type[Exception]
) -> None:
    with pytest.raises(expected_exception):
        validate_can_get_report_matched_words(words)


def test_the_matched_words_validator_passes_distance_checks_at_the_limit() -> None:
    validate_can_get_report_matched_words("(a OR b) /12 (c OR d)")


@pytest.mark.parametrize(
    "query", ["law /3 order", "law NEAR order", "crim!", "#negligence", "co!"]
)
def test_a_connector_a_mark_or_near_is_an_operator_word(query: str) -> None:
    assert is_operator_word_in_query(query)


def test_near_in_a_title_in_capitals_is_not_an_operator_word() -> None:
    assert not is_operator_word_in_query("ROADS NEAR SINGAPORE GENERAL HOSPITAL")


@pytest.mark.parametrize(
    ("query", "expected_is_wildcard_beside_another_term"),
    [
        ("crim!", False),
        ("crim! OR crim", True),
        ("crim! -crim", True),
        ("crim! /3 law", True),
        ("house NOT w/5 housing!", True),
        ("con NOT w/5 con!", True),
        ("crim! % crim /3 law", True),
        ("crim! % crim /p law", True),
    ],
)
def test_a_wildcard_word_beside_another_term_needs_the_guard(
    query: str, expected_is_wildcard_beside_another_term: bool
) -> None:
    assert (
        is_wildcard_word_beside_another_term(get_search_query_groups(query))
        == expected_is_wildcard_beside_another_term
    )


@pytest.mark.parametrize(
    ("query", "expected_required_words"),
    [
        ("hawker AND rent increase", [["hawker", "rent"]]),
        ("hawker rent AND increase", [["rent", "increase"]]),
        ("hawker AND rent AND increase", [["hawker", "rent", "increase"]]),
        ("(hawker OR market) AND rent", [["hawker", "rent"], ["market", "rent"]]),
        ("hawker AND (rent OR lease)", [["hawker", "rent"], ["hawker", "lease"]]),
        ("(hawker AND rent) stall", [["hawker", "rent"]]),
    ],
)
def test_a_typed_and_marks_the_words_on_both_sides_required(
    query: str, expected_required_words: list[list[str]]
) -> None:
    groups = _get_all_search_query_groups(query)

    assert [
        [word for term in group.terms if term.is_required for word in term.words]
        for group in groups
    ] == expected_required_words


@pytest.mark.parametrize(
    "query",
    [
        "hawker rent",
        "hawker and rent",
        "hawker AND NOT rent",
        "hawker BUT NOT rent",
        "hawker AND -rent",
        "AND hawker rent",
        "hawker rent AND",
        "hawker AND OR rent",
        "hawker AND /3 rent",
        "trust AND NOT w/5 charitable",
    ],
)
def test_an_and_without_a_word_on_each_side_marks_nothing(query: str) -> None:
    groups = _get_all_search_query_groups(query)

    assert [term for group in groups for term in group.terms if term.is_required] == []


def test_a_typed_and_leaves_the_paragraph_search_words_as_they_were() -> None:
    assert get_websearch_query(
        _get_all_search_query_groups("hawker AND rent increase")
    ) == get_websearch_query(_get_all_search_query_groups("hawker rent increase"))
