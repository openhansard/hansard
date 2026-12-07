PARLIAMENT_KEY_PREFIX = "parliament-"
LEGISLATIVE_ASSEMBLY_KEY_PREFIX = "legislative-assembly-"
_LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER = 0


# NOTE: buildLegislatureKey in app/src/lib/legislatureSeating.ts builds the same keys for the Seats page addresses, so the two change together
def get_parliament_key(parliament_number: int) -> str:
    return f"{PARLIAMENT_KEY_PREFIX}{parliament_number}"


def get_legislative_assembly_key(election_year: int) -> str:
    return f"{LEGISLATIVE_ASSEMBLY_KEY_PREFIX}{election_year}"


# NOTE: the reports file every Assembly sitting under Parliament 0, and each Assembly term has its own Seats page keyed by election year
def get_seated_parliament_numbers(parliament_numbers: list[int]) -> list[int]:
    return sorted(
        parliament_number
        for parliament_number in parliament_numbers
        if parliament_number != _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
    )
