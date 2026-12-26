from datetime import date

from database.party_affiliation import PartyAffiliation
from database.speaker import Speaker


def _get_party_affiliation_sort_key(
    party_affiliation: PartyAffiliation,
) -> tuple[date, int]:
    return (party_affiliation.started_on, party_affiliation.id)


def get_party_on_date(
    membership: Speaker, party_affiliations: list[PartyAffiliation], on_date: date
) -> str:
    if not membership.is_member:
        return ""
    started_party_affiliations = [
        party_affiliation
        for party_affiliation in party_affiliations
        if party_affiliation.started_on <= on_date
    ]
    if not started_party_affiliations:
        return membership.party
    return max(started_party_affiliations, key=_get_party_affiliation_sort_key).party
