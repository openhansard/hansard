from typing import Optional

from exceptions.sitting import SittingFilterRequiredException


def validate_can_list_sittings(
    parliament_number: Optional[int],
    year: Optional[int],
    assembly_election_year: Optional[int],
) -> None:
    if parliament_number is None and year is None and assembly_election_year is None:
        raise SittingFilterRequiredException
