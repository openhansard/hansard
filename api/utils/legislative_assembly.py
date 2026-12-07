from datetime import date
from typing import Optional


def get_legislative_assembly_election_year(
    sitting_date: date,
    election_year_to_first_sitting_date: dict[int, date],
    election_year_to_last_sitting_date: dict[int, date],
) -> Optional[int]:
    for (
        election_year,
        first_sitting_date,
    ) in election_year_to_first_sitting_date.items():
        if (
            first_sitting_date <= sitting_date
            and sitting_date <= election_year_to_last_sitting_date[election_year]
        ):
            return election_year
    return None
