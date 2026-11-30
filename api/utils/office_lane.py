import re
from dataclasses import dataclass
from difflib import SequenceMatcher
from os.path import commonprefix

_PRIME_MINISTERS_OFFICE = "Prime Minister's Office"
_PRIME_MINISTER = "Prime Minister"
_DEPUTY = "Deputy"
_DEPUTY_PRIME_MINISTER = "Deputy Prime Minister"
_PARLIAMENTARY_SECRETARY = "Parliamentary Secretary"
_MINISTER = "Minister"
_MINISTERS = "Ministers"
_MINISTER_OF_STATE = "Minister of State"
_MINISTRY_MISPRINT_COVERAGE = 0.5
_MINISTRY_MISPRINT_MIN_RUN = 3
_SMALL_WORDS = ("of", "the", "and", "for", "in", "to")
_ROLE = re.compile(
    r"((?:Acting |Second |First |Coordinating |Assistant )?"
    r"(?:Deputy Prime Minister|Prime Minister|Senior Minister of State|Minister of State|"
    r"Senior Parliamentary Secretary|Parliamentary Secretary|Senior Minister|Minister Mentor|Minister-in-charge|Minister))"
    r"(?= [a-z]| For | \(|,|$|\.)"
)
_DEPUTY_PRIME_MINISTER_CLAUSE = re.compile(
    r"\b(first |second )?deputy\.? prime minister", re.IGNORECASE
)
_WORD = re.compile(r"[A-Za-z]+")
_JOINED_PRIME_MINISTER = re.compile(r"(?<=\bPrime)(?=Minister)")
_MINISTER_STATE_MISPRINT = re.compile(r"\bMinister State\b")
_TITLE_PUNCTUATION = re.compile(r"[.,;]")
_HONORIFIC = re.compile(r"^(The Honourable\s+)?(Mr|Mdm)\s+", re.IGNORECASE)


@dataclass(frozen=True)
class OfficeLane:
    name: str
    role: str


@dataclass(frozen=True)
class _RoleClause:
    role: str
    text: str


def _is_minister_misprint(word: str) -> bool:
    if word == _MINISTER or word == _MINISTERS:
        return False
    shared_prefix_length = len(commonprefix((word, _MINISTER)))
    return (
        word[shared_prefix_length + 1 :] == _MINISTER[shared_prefix_length + 1 :]
        or word[shared_prefix_length:] == _MINISTER[shared_prefix_length + 1 :]
        or word[shared_prefix_length + 1 :] == _MINISTER[shared_prefix_length:]
    )


def _get_minister_word(word_match: re.Match[str]) -> str:
    word = word_match.group(0)
    return _MINISTER if _is_minister_misprint(word) else word


def _get_rank_text(office_printed: str) -> str:
    rank_text = _WORD.sub(_get_minister_word, office_printed)
    rank_text = _JOINED_PRIME_MINISTER.sub(" ", rank_text)
    return _MINISTER_STATE_MISPRINT.sub(_MINISTER_OF_STATE, rank_text)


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


def _get_ministry_coverage(ministry_name: str, clause: str) -> float:
    matching_blocks = SequenceMatcher(
        None, ministry_name.lower(), clause.lower(), autojunk=False
    ).get_matching_blocks()
    return sum(
        block.size
        for block in matching_blocks
        if block.size >= _MINISTRY_MISPRINT_MIN_RUN
    ) / len(ministry_name)


def _get_prime_minister_role(role_clauses: list[_RoleClause]) -> str:
    return next(
        (
            role_clause.role
            for role_clause in role_clauses
            if role_clause.role.endswith(_PRIME_MINISTER)
            and _DEPUTY not in role_clause.role
        ),
        "",
    )


def _get_closest_clause_role(
    role_clauses: list[_RoleClause], ministry_name: str
) -> str:
    closest_role_clause = max(
        role_clauses,
        key=lambda role_clause: _get_ministry_coverage(ministry_name, role_clause.text),
    )
    if (
        _get_ministry_coverage(ministry_name, closest_role_clause.text)
        < _MINISTRY_MISPRINT_COVERAGE
    ):
        return ""
    return closest_role_clause.role


def _get_ministry_role(
    rank_text: str, role_matches: list[re.Match[str]], ministry_name: str
) -> str:
    if not role_matches:
        return ""
    first_role = role_matches[0].group(1)
    if _PARLIAMENTARY_SECRETARY in first_role:
        return first_role
    clause_ends = [role_match.start() for role_match in role_matches[1:]] + [
        len(rank_text)
    ]
    role_clauses = [
        _RoleClause(
            role=role_match.group(1), text=rank_text[role_match.end() : clause_end]
        )
        for role_match, clause_end in zip(role_matches, clause_ends)
    ]
    printed_clause_role = next(
        (
            role_clause.role
            for role_clause in role_clauses
            if ministry_name in role_clause.text
        ),
        "",
    )
    if printed_clause_role:
        return printed_clause_role
    prime_minister_role = _get_prime_minister_role(role_clauses)
    if ministry_name == _PRIME_MINISTERS_OFFICE and prime_minister_role:
        return prime_minister_role
    if len(role_clauses) == 1:
        return first_role
    return _get_closest_clause_role(role_clauses, ministry_name)


def get_office_lanes(
    office_printed: str, ministry_names: list[str]
) -> list[OfficeLane]:
    rank_text = _get_rank_text(office_printed)
    role_matches = list(_ROLE.finditer(rank_text))
    lanes = [
        OfficeLane(
            name=ministry_name,
            role=_get_ministry_role(rank_text, role_matches, ministry_name),
        )
        for ministry_name in ministry_names
    ]
    deputy_prime_minister_match = _DEPUTY_PRIME_MINISTER_CLAUSE.search(rank_text)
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
