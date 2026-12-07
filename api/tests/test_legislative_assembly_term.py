from datetime import date
from typing import Optional

import pytest

from exceptions.legislative_assembly import (
    LegislativeAssemblySittingOutsideTermsException,
)
from utils.legislative_assembly import get_legislative_assembly_election_year
from validators.legislative_assembly import (
    get_validated_legislative_assembly_election_year,
)

_ELECTION_YEAR_1955 = 1955
_ELECTION_YEAR_1959 = 1959
_ELECTION_YEAR_1963 = 1963
_TERM_1955_FIRST_SITTING_DATE = date(1955, 4, 22)
_TERM_1955_LAST_SITTING_DATE = date(1959, 3, 19)
_TERM_1959_FIRST_SITTING_DATE = date(1959, 7, 1)
_TERM_1959_LAST_SITTING_DATE = date(1963, 8, 1)
_TERM_1963_FIRST_SITTING_DATE = date(1963, 10, 22)
_TERM_1963_LAST_SITTING_DATE = date(1965, 6, 16)
_DATE_BETWEEN_TERMS = date(1959, 4, 1)
_DATE_AFTER_LAST_TERM = date(1965, 12, 8)
_ELECTION_YEAR_TO_FIRST_SITTING_DATE = {
    _ELECTION_YEAR_1955: _TERM_1955_FIRST_SITTING_DATE,
    _ELECTION_YEAR_1959: _TERM_1959_FIRST_SITTING_DATE,
    _ELECTION_YEAR_1963: _TERM_1963_FIRST_SITTING_DATE,
}
_ELECTION_YEAR_TO_LAST_SITTING_DATE = {
    _ELECTION_YEAR_1955: _TERM_1955_LAST_SITTING_DATE,
    _ELECTION_YEAR_1959: _TERM_1959_LAST_SITTING_DATE,
    _ELECTION_YEAR_1963: _TERM_1963_LAST_SITTING_DATE,
}


@pytest.mark.parametrize(
    ("sitting_date", "expected_election_year"),
    [
        (_TERM_1955_FIRST_SITTING_DATE, _ELECTION_YEAR_1955),
        (_TERM_1955_LAST_SITTING_DATE, _ELECTION_YEAR_1955),
        (_TERM_1959_FIRST_SITTING_DATE, _ELECTION_YEAR_1959),
        (_TERM_1959_LAST_SITTING_DATE, _ELECTION_YEAR_1959),
        (_TERM_1963_FIRST_SITTING_DATE, _ELECTION_YEAR_1963),
        (_TERM_1963_LAST_SITTING_DATE, _ELECTION_YEAR_1963),
        (_DATE_BETWEEN_TERMS, None),
        (_DATE_AFTER_LAST_TERM, None),
    ],
)
def test_a_sitting_date_maps_to_the_term_that_holds_it(
    sitting_date: date, expected_election_year: Optional[int]
) -> None:
    assert (
        get_legislative_assembly_election_year(
            sitting_date,
            _ELECTION_YEAR_TO_FIRST_SITTING_DATE,
            _ELECTION_YEAR_TO_LAST_SITTING_DATE,
        )
        == expected_election_year
    )


def test_the_validator_raises_when_no_term_holds_the_sitting() -> None:
    with pytest.raises(LegislativeAssemblySittingOutsideTermsException):
        get_validated_legislative_assembly_election_year(None)


def test_the_validator_returns_the_election_year() -> None:
    assert (
        get_validated_legislative_assembly_election_year(_ELECTION_YEAR_1959)
        == _ELECTION_YEAR_1959
    )
