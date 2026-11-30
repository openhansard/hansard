import re
from dataclasses import dataclass

_PRIME_MINISTERS_OFFICE = "Prime Minister's Office"
_PRIME_MINISTER = "Prime Minister"
_DEPUTY = "Deputy"
_DEPUTY_PRIME_MINISTER = "Deputy Prime Minister"
_PARLIAMENTARY_SECRETARY = "Parliamentary Secretary"
_SMALL_WORDS = ("of", "the", "and", "for", "in", "to")
_ROLE = re.compile(
    r"((?:Acting |Second |First |Coordinating |Assistant )?"
    r"(?:Deputy Prime Minister|Prime Minister|Senior Minister of State|Minister of State|"
    r"Senior Parliamentary Secretary|Parliamentary Secretary|Senior Minister|Minister Mentor|Minister-in-charge|Minister))"
    r"(?= for | of |, | to the | and | \(|$|\.)"
)
_DEPUTY_PRIME_MINISTER_CLAUSE = re.compile(
    r"\b(first |second )?deputy\.? prime mini?ster", re.IGNORECASE
)
_TITLE_PUNCTUATION = re.compile(r"[.,;]")
_HONORIFIC = re.compile(r"^(The Honourable\s+)?(Mr|Mdm)\s+", re.IGNORECASE)


@dataclass(frozen=True)
class OfficeLane:
    name: str
    role: str


def _get_no_ministry_lane_name(office_printed: str) -> str:
    words = (
        _HONORIFIC.sub("", _TITLE_PUNCTUATION.sub("", office_printed.strip()))
        .lower()
        .split()
    )
    return " ".join(
        word if index > 0 and word in _SMALL_WORDS else word.capitalize()
        for index, word in enumerate(words)
    )


def _get_ministry_role(
    office_printed: str, role_matches: list[re.Match[str]], ministry_name: str
) -> str:
    if not role_matches:
        return ""
    first_role = role_matches[0].group(1)
    if _PARLIAMENTARY_SECRETARY in first_role:
        return first_role
    clause_ends = [role_match.start() for role_match in role_matches[1:]] + [
        len(office_printed)
    ]
    for role_match, clause_end in zip(role_matches, clause_ends):
        if ministry_name not in office_printed[role_match.end() : clause_end]:
            continue
        role = role_match.group(1)
        if (
            ministry_name != _PRIME_MINISTERS_OFFICE
            and _DEPUTY_PRIME_MINISTER_CLAUSE.search(role) is not None
        ):
            return ""
        return role
    if ministry_name != _PRIME_MINISTERS_OFFICE:
        return ""
    return next(
        (
            role_match.group(1)
            for role_match in role_matches
            if role_match.group(1).endswith(_PRIME_MINISTER)
            and _DEPUTY not in role_match.group(1)
        ),
        "",
    )


def get_office_lanes(
    office_printed: str, ministry_names: list[str]
) -> list[OfficeLane]:
    role_matches = list(_ROLE.finditer(office_printed))
    lanes = [
        OfficeLane(
            name=ministry_name,
            role=_get_ministry_role(office_printed, role_matches, ministry_name),
        )
        for ministry_name in ministry_names
    ]
    deputy_prime_minister_match = _DEPUTY_PRIME_MINISTER_CLAUSE.search(office_printed)
    if deputy_prime_minister_match is not None:
        lanes.append(
            OfficeLane(
                name=_PRIME_MINISTERS_OFFICE,
                role=(deputy_prime_minister_match.group(1) or "").capitalize()
                + _DEPUTY_PRIME_MINISTER,
            )
        )
    if lanes:
        return list(dict.fromkeys(lanes))
    return [
        OfficeLane(
            name=role_matches[0].group(1)
            if role_matches
            else _get_no_ministry_lane_name(office_printed),
            role="",
        )
    ]
