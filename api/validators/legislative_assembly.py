from typing import Optional

from exceptions.legislative_assembly import (
    LegislativeAssemblySittingOutsideTermsException,
)


def get_validated_legislative_assembly_election_year(
    election_year: Optional[int],
) -> int:
    if election_year is None:
        raise LegislativeAssemblySittingOutsideTermsException
    return election_year
