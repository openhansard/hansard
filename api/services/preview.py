import re
from dataclasses import dataclass
from datetime import date, datetime, time
from time import monotonic
from typing import Optional
from urllib.parse import quote, urlencode

from sqlmodel import Session

from crud.act import CRUDAct
from crud.act_history_entry import CRUDActHistoryEntry
from crud.attendance import CRUDAttendance
from crud.bill_stage_line import CRUDBillStageLine
from crud.budget_line import CRUDBudgetLine
from crud.budget_report import CRUDBudgetReport
from crud.legislative_assembly import CRUDLegislativeAssembly
from crud.membership import CRUDMembership
from crud.person import CRUDPerson
from crud.person_name_spelling import CRUDPersonNameSpelling
from crud.repealed_act_entry import CRUDRepealedActEntry
from crud.report import CRUDReport
from crud.report_asker import CRUDReportAsker
from crud.report_participant import CRUDReportParticipant
from crud.sitting import CRUDSitting
from crud.speech import CRUDSpeech
from database.act import Act
from database.bill_stage_line import BillStageLine
from database.report import Report
from database.speaker import Speaker
from database.speech import Speech
from enums import (
    BillReportPart,
    BillStage,
    BudgetReportKind,
    ParticipantRole,
    PersonNameSpellingKind,
    PreviewType,
    ReportType,
)
from exceptions.act import ActNotFoundException
from exceptions.office import OfficeMinistryNotFoundException
from middleware.bill import get_bill_id_to_visible_bill
from middleware.bill_part import ReportBill, get_report_bill, get_report_bill_part
from middleware.membership import get_membership_id_to_person
from middleware.ministry_page import (
    get_ministry_ids_with_questions,
    get_ministry_page_by_slug,
    get_ministry_page_reading,
    is_ministry_page_former,
    is_ministry_page_with_questions,
)
from middleware.repealed_act import RepealedAct, get_validated_repealed_act
from middleware.takedown import get_taken_down_report_ids, is_report_slug_taken_down
from schemas.preview import PreviewData
from utils.bill_opening_line import get_resumed_from_label
from utils.budget_head_printed import get_head_printed
from utils.budget_title import get_budget_title
from utils.legislature_key import (
    LEGISLATIVE_ASSEMBLY_KEY_PREFIX,
    PARLIAMENT_KEY_PREFIX,
    get_legislative_assembly_key,
    get_parliament_key,
    get_seated_parliament_numbers,
)
from utils.other_names import get_other_names_line
from utils.page_address import get_budget_head_path, get_ministry_feed_title
from utils.person_slug import get_person_slug
from utils.repeal_status import get_repeal_status
from utils.report_slug import get_report_id_candidates, get_report_slug
from utils.report_title import get_report_heading
from utils.site_address import (
    ACT_PATH_PREFIX,
    BUDGET_HEAD_CODE_PATTERN,
    BUDGET_PATH_PREFIX,
    MINISTRY_PATH_PREFIX,
    PERSON_PATH_PREFIX,
    REPORT_PATH_PREFIX,
    SEATS_PATH_PREFIX,
    SITTING_PATH_PREFIX,
    URL_SEPARATOR,
)
from utils.sitting_date import get_date_from_datetime, get_sitting_date_label
from utils.speaker_label import is_chair_speaker_label
from utils.speech_link import (
    get_linked_speech_ordinal,
    get_ordinal_to_anchor_after_note,
    get_speech_anchor,
    get_uncounted_heading_ordinals,
)
from utils.transcript_snippet import get_paragraph_quote, get_transcript_quote

_CACHE_TTL_SECONDS = 60 * 60
_CACHE_MAX_ENTRIES = 500
_EMPTY_ANCHOR = ""
_EMPTY_LABEL = ""
_DEFAULT_TITLE = "Open Hansard"
_DEFAULT_DESCRIPTION = (
    "A free, unofficial archive of Singapore's Hansard since 1955. "
    "Search by MP, constituency, or date."
)
_HOME_TITLE = "Open Hansard: search Singapore Parliament debates since 1955"
_PERSON_TITLE_SUFFIX = "speeches in Parliament"
_LEGISLATIVE_ASSEMBLY_PERSON_TITLE_SUFFIX = "speeches in the Legislative Assembly"
_ACT_TITLE_SUFFIX = "Bills and debates in Parliament"
_MINISTRY_TITLE_SUFFIX = "roles and holders in Parliament's record"
_LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER = 0
_LEGISLATIVE_ASSEMBLY_LABEL = "Legislative Assembly"
_LEGISLATIVE_ASSEMBLY_PHRASE = "the Legislative Assembly"
_ORAL_ANSWER_LABEL = "Oral answer"
_WRITTEN_ANSWER_LABEL = "Written answer"
_WRITTEN_ANSWER_TO_ORAL_QUESTION_LABEL = "Written answer to oral question"
_PARLIAMENT_CITATION_TITLE = "Singapore Parliamentary Debates, Official Report"
_LEGISLATIVE_ASSEMBLY_CITATION_TITLE = (
    "Singapore Legislative Assembly Debates, Official Report"
)
_SEAT_SEPARATOR = ", "
_NAME_SEPARATOR = ", "
_SENTENCE_SEPARATOR = " "
_LAST_NAME_SEPARATOR = " and "
_OXFORD_LAST_NAME_SEPARATOR = ", and "
_OXFORD_COMMA_NAME_COUNT = 3
_DEBATE_RESUMED_FROM = "Debate resumed from"
_LISTED_SPEAKER_COUNT = 3
_LISTED_REPORT_COUNT = 3
_REPORT_PATH = re.compile(r"^/reports/([^/]+)$")
_PERSON_PATH = re.compile(r"^/people/(\d+)(?:-[^/]*)?$")
_ACT_PATH = re.compile(r"^/acts/([^/]+)$")
_MINISTRY_PATH = re.compile(r"^/ministries/([^/]+)$")
_BUDGETS_PATH = "/budgets"
_BUDGET_PATH = re.compile(r"^/budgets/(\d{4})$")
_BUDGET_DESCRIPTION_TEMPLATE = "Singapore's {year} Budget, with the Budget speech, Committee of Supply debates, and Bill readings."
_BUDGET_HEAD_PATH = re.compile(
    rf"^/budgets/(\d{{4}})/head-({BUDGET_HEAD_CODE_PATTERN})$"
)
_BUDGET_HEAD_TITLE_TEMPLATE = "{body}, Head {head}, Budget {year}"
_BUDGET_HEAD_DESCRIPTION_TEMPLATE = "Committee of Supply debate on {body} (Head {head}) in Singapore's {year} Budget, linking to the debate in this archive."
_BUDGET_HEAD_WITHOUT_BODY_TEMPLATE = "Head {head}"
_SITTING_PATH = re.compile(r"^/sittings/(\d{4}-\d{2}-\d{2})$")
_PARLIAMENT_SEATS_PATH = re.compile(
    rf"^{SEATS_PATH_PREFIX}{PARLIAMENT_KEY_PREFIX}([1-9]\d*)$"
)
_LEGISLATIVE_ASSEMBLY_SEATS_PATH = re.compile(
    rf"^{SEATS_PATH_PREFIX}{LEGISLATIVE_ASSEMBLY_KEY_PREFIX}(\d{{4}})$"
)
_HOME_PATH = "/"
_UNTITLED_PAGE_PATHS = ("/design",)
_COVERAGE_PATH = "/about/coverage"
_ABOUT_PATH = "/about"
_POLICIES_PATH = "/about/policies"
_SEARCH_PATH = "/search"
_PEOPLE_PATH = "/people"
_SITTINGS_PATH = "/sittings"
_ACTS_PATH = "/acts"
_HOW_PARLIAMENT_WORKS_PATH = "/about/how-parliament-works"
_SUPPORT_PATH = "/support"
_CHANGES_PATH = "/about/changes"
_AI_ASSISTANTS_PATH = "/about/ai-assistants"
_MINISTRIES_PATH = "/ministries"
_ORGANISATIONS_PATH = "/organisations"
_DIVISIONS_PATH = "/divisions"
_SEATS_PATH = "/seats"
_COVERAGE_TITLE = "Coverage"
_ABOUT_TITLE = "About"
_POLICIES_TITLE = "Policies"
_SEARCH_TITLE = "Search"
_PEOPLE_TITLE = "People"
_SITTINGS_TITLE = "Singapore Parliament sittings"
_ACTS_TITLE = "Acts"
_HOW_PARLIAMENT_WORKS_TITLE = "How Parliament works"
_SUPPORT_TITLE = "Support the site"
_CHANGES_TITLE = "What's new"
_AI_ASSISTANTS_TITLE = "AI assistants"
_MINISTRIES_TITLE = "Ministries"
_ORGANISATIONS_TITLE = "Organisations"
_DIVISIONS_TITLE = "Recorded votes"
_SEATS_TITLE = "Seats"
# NOTE: useDocumentTitle in the app joins a Seats page's title parts with the same separator, so the two titles agree
_TITLE_PART_SEPARATOR = " · "
_MINISTRIES_DESCRIPTION = (
    "Names and titles in Parliament's attendance lists for Singapore's "
    "ministries, portfolios, and offices."
)
_ORGANISATIONS_DESCRIPTION = (
    "Organisations tied to Singapore's Government that Parliament has named, past "
    "and present, grouped by ministry."
)
_MINISTRY_DESCRIPTION_PREFIX = "Names and titles in Parliament's attendance lists for "
_COVERAGE_DESCRIPTION = (
    "What the archive covers, how it was made, and the limits of its records."
)
_ABOUT_DESCRIPTION = (
    "An unofficial, English-only archive of debates in Singapore's "
    "Legislative Assembly and Parliament since 22 April 1955."
)
_POLICIES_DESCRIPTION = "Policies on takedown requests, corrections, and privacy."
_SEARCH_DESCRIPTION = (
    "Search speeches and reports, with filters for person, "
    "constituency, ministry, Parliament, type, and date."
)
_PEOPLE_DESCRIPTION = (
    "Members of Singapore's Legislative Assembly and Parliament since 1955, "
    "with their seats and parties."
)
_SITTINGS_FALLBACK_DESCRIPTION = (
    "Sitting days across Singapore's Parliament and Legislative Assembly since 1955, "
    "with attendance, debates, and answers."
)
_SITTING_DAY_WORD = "sitting day"
_SITTING_DAYS_WORD = "sitting days"
_EN_DASH = "–"
_OPENING_QUOTE = "“"
_CLOSING_QUOTE = "”"
_QUESTION_REPORT_TYPES = (
    ReportType.ORAL_ANSWER,
    ReportType.WRITTEN_ANSWER,
    ReportType.WRITTEN_ANSWER_TO_ORAL_QUESTION,
)
_SUPPLEMENTARY_PARTICIPANT_ROLES = (
    ParticipantRole.ASKER_FOLLOW_UP,
    ParticipantRole.SUPPLEMENTARY,
)
_PROCEDURAL_REPLY_OPENING = re.compile(
    r"\b(?:take|answer)\s+(?:Questions?|Nos?\.?|these\s+questions?)\b.{0,80}\btogether\b",
    re.IGNORECASE,
)
_ACTS_DESCRIPTION = "Acts with debates on the Bills behind them."
_HOW_PARLIAMENT_WORKS_DESCRIPTION = (
    "How Parliament makes laws, votes, decides Government spending, and holds "
    "the Government to account."
)
_SUPPORT_DESCRIPTION = (
    "What the site costs, who can sponsor it, what sponsors get, and where the "
    "money goes."
)
_CHANGES_DESCRIPTION = "Changes to Open Hansard."
_AI_ASSISTANTS_DESCRIPTION = (
    "Connect Open Hansard to an AI assistant such as Claude or ChatGPT."
)
_DIVISIONS_DESCRIPTION = (
    "Every recorded vote in the archive, with its counts and report."
)
_SEATS_DESCRIPTION_PREFIX = "Opened: "
_SPEECH_ORDINAL_PARAMETER = "s"
_SPEECH_ANCHOR_PARAMETER = "q"
_REPORT_WORD = "report"
_REPORTS_WORD = "reports"
_BILL_COUNT_WORD = "Bill"
_BILLS_COUNT_WORD = "Bills"
_DEBATE_REPORT_WORD = "debate report"
_DEBATE_REPORTS_WORD = "debate reports"
_STATUTES_ONLINE_SENTENCE = "Text on Singapore Statutes Online."
_FIRST_READING_TITLE_LABEL = "First reading"
_SECOND_READING_TITLE_LABEL = "Second reading"
_THIRD_READING_TITLE_LABEL = "Third reading"
_SECOND_AND_THIRD_READING_TITLE_LABEL = "Second and third reading"
_MINISTERS_REPLY_TITLE_LABEL = "Minister's reply"
_SECOND_READING_DEBATE_RESUMED_TITLE_LABEL = "Second reading debate resumed"
_LEADING_THE = re.compile(r"^the\s+", re.IGNORECASE)
_BILL_WORD = re.compile(r"\bbill\b", re.IGNORECASE)
_ADJOURN_WORD = re.compile(r"\badjourn", re.IGNORECASE)
_MIN_DESCRIBING_PARAGRAPH_LENGTH = 40
_MAX_MOVING_WORDS_PARAGRAPH_LENGTH = 250
_MOVING_WORDS_AT_END = re.compile(
    r"(?:be now read a (?:second|third) time|be reduced by \$\s?10{1,2}|beg to move|move the motion standing in my name)"
    r"(?:\s+(?:\S+\s+){0,5}Order Paper)?\W*$",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class _CachedPreview:
    expires_at: float
    preview: PreviewData


# NOTE: replaced whole and never mutated, so a request thread never reads a half-written entry
_cache_key_to_cached_preview: dict[tuple[str, Optional[int], str], _CachedPreview] = {}


def get_default_preview() -> PreviewData:
    return PreviewData(
        title=_DEFAULT_TITLE,
        description=_DEFAULT_DESCRIPTION,
        preview_type=PreviewType.WEBSITE,
        path=_HOME_PATH,
        is_found=True,
        report_title=_EMPTY_LABEL,
        person_name=_EMPTY_LABEL,
        ministry_feed_title=_EMPTY_LABEL,
        sitting_date=None,
    )


def get_not_found_preview() -> PreviewData:
    return PreviewData(
        title=_DEFAULT_TITLE,
        description=_DEFAULT_DESCRIPTION,
        preview_type=PreviewType.WEBSITE,
        path=_HOME_PATH,
        is_found=False,
        report_title=_EMPTY_LABEL,
        person_name=_EMPTY_LABEL,
        ministry_feed_title=_EMPTY_LABEL,
        sitting_date=None,
    )


def _get_fixed_page_title(path: str) -> Optional[str]:
    if path == _HOME_PATH:
        return _HOME_TITLE
    if path == _COVERAGE_PATH:
        return _COVERAGE_TITLE
    if path == _ABOUT_PATH:
        return _ABOUT_TITLE
    if path == _POLICIES_PATH:
        return _POLICIES_TITLE
    if path == _SEARCH_PATH:
        return _SEARCH_TITLE
    if path == _PEOPLE_PATH:
        return _PEOPLE_TITLE
    if path == _ACTS_PATH:
        return _ACTS_TITLE
    if path == _HOW_PARLIAMENT_WORKS_PATH:
        return _HOW_PARLIAMENT_WORKS_TITLE
    if path == _SUPPORT_PATH:
        return _SUPPORT_TITLE
    if path == _CHANGES_PATH:
        return _CHANGES_TITLE
    if path == _AI_ASSISTANTS_PATH:
        return _AI_ASSISTANTS_TITLE
    if path == _MINISTRIES_PATH:
        return _MINISTRIES_TITLE
    if path == _ORGANISATIONS_PATH:
        return _ORGANISATIONS_TITLE
    if path == _DIVISIONS_PATH:
        return _DIVISIONS_TITLE
    return None


def _get_fixed_page_description(path: str) -> str:
    if path == _COVERAGE_PATH:
        return _COVERAGE_DESCRIPTION
    if path == _ABOUT_PATH:
        return _ABOUT_DESCRIPTION
    if path == _POLICIES_PATH:
        return _POLICIES_DESCRIPTION
    if path == _SEARCH_PATH:
        return _SEARCH_DESCRIPTION
    if path == _PEOPLE_PATH:
        return _PEOPLE_DESCRIPTION
    if path == _ACTS_PATH:
        return _ACTS_DESCRIPTION
    if path == _HOW_PARLIAMENT_WORKS_PATH:
        return _HOW_PARLIAMENT_WORKS_DESCRIPTION
    if path == _SUPPORT_PATH:
        return _SUPPORT_DESCRIPTION
    if path == _CHANGES_PATH:
        return _CHANGES_DESCRIPTION
    if path == _AI_ASSISTANTS_PATH:
        return _AI_ASSISTANTS_DESCRIPTION
    if path == _MINISTRIES_PATH:
        return _MINISTRIES_DESCRIPTION
    if path == _ORGANISATIONS_PATH:
        return _ORGANISATIONS_DESCRIPTION
    if path == _DIVISIONS_PATH:
        return _DIVISIONS_DESCRIPTION
    return _DEFAULT_DESCRIPTION


def _get_fixed_preview(path: str) -> PreviewData:
    fixed_page_title = _get_fixed_page_title(path)
    if fixed_page_title is not None:
        return PreviewData(
            title=fixed_page_title,
            description=_get_fixed_page_description(path),
            preview_type=PreviewType.WEBSITE,
            path=path,
            is_found=True,
            report_title=_EMPTY_LABEL,
            person_name=_EMPTY_LABEL,
            ministry_feed_title=_EMPTY_LABEL,
            sitting_date=None,
        )
    if path in _UNTITLED_PAGE_PATHS:
        return get_default_preview()
    return get_not_found_preview()


def _get_speech_ordinal(speech_ordinal_text: Optional[str]) -> Optional[int]:
    if speech_ordinal_text is None:
        return None
    try:
        return int(speech_ordinal_text)
    except ValueError:
        return None


def _get_report_by_slug(report_slug: str, session: Session) -> Optional[Report]:
    for report_id in get_report_id_candidates(report_slug):
        report = CRUDReport(session).get_by_report_id(report_id)
        if report is not None:
            return report
    return None


def _get_report_path(report_id: str) -> str:
    return f"{REPORT_PATH_PREFIX}{quote(get_report_slug(report_id), safe='')}"


def _get_names_label(names: list[str]) -> str:
    if len(names) == 1:
        return names[0]
    last_separator = (
        _OXFORD_LAST_NAME_SEPARATOR
        if len(names) >= _OXFORD_COMMA_NAME_COUNT
        else _LAST_NAME_SEPARATOR
    )
    return f"{_NAME_SEPARATOR.join(names[:-1])}{last_separator}{names[-1]}"


def _get_speaker_names_in_speaking_order(report_id: int, session: Session) -> list[str]:
    debate_speeches = [
        speech
        for speech in CRUDSpeech(session).get_all_by_report_id(report_id)
        if speech.speaker_id is not None
        and not is_chair_speaker_label(speech.speaker or _EMPTY_LABEL)
    ]
    membership_id_to_person = get_membership_id_to_person(
        list({speech.speaker_id for speech in debate_speeches}), session
    )
    person_id_to_name: dict[int, str] = {}
    for speech in debate_speeches:
        person = membership_id_to_person.get(speech.speaker_id)
        if person is None:
            continue
        person_id_to_name[person.id] = person.canonical_name
    return list(person_id_to_name.values())


def _get_speakers_sentence(speaker_names: list[str]) -> str:
    listed_names = _get_names_label(speaker_names[:_LISTED_SPEAKER_COUNT])
    if len(speaker_names) > _LISTED_SPEAKER_COUNT:
        return f"{len(speaker_names):,} people spoke, among them {listed_names}."
    return f"{listed_names} spoke."


def _get_question_type_label(report_type: str) -> Optional[str]:
    if report_type == ReportType.ORAL_ANSWER:
        return _ORAL_ANSWER_LABEL
    if report_type == ReportType.WRITTEN_ANSWER:
        return _WRITTEN_ANSWER_LABEL
    if report_type == ReportType.WRITTEN_ANSWER_TO_ORAL_QUESTION:
        return _WRITTEN_ANSWER_TO_ORAL_QUESTION_LABEL
    return None


def _get_citation_sentence(report: Report, sitting_date_label: str) -> str:
    citation_title = (
        _LEGISLATIVE_ASSEMBLY_CITATION_TITLE
        if report.parliament_number == _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
        else _PARLIAMENT_CITATION_TITLE
    )
    citation = f"{citation_title} ({sitting_date_label}) vol {report.volume_number}"
    if report.column_start is None or report.column_end is None:
        return f"{citation}."
    if report.column_start == report.column_end:
        return f"{citation} at col {report.column_start}."
    return f"{citation} at cols {report.column_start} to {report.column_end}."


def _get_person_names(membership_ids: list[int], session: Session) -> list[str]:
    membership_id_to_person = get_membership_id_to_person(membership_ids, session)
    return list(
        dict.fromkeys(
            membership_id_to_person[membership_id].canonical_name
            for membership_id in membership_ids
            if membership_id in membership_id_to_person
        )
    )


# NOTE: a question whose first row has no speaker label would otherwise fall back to the speakers sentence, which names the Member who read an absent filer's question as a speaker and the filer too
def _get_question_description(
    report: Report, sitting_date_label: str, session: Session
) -> Optional[str]:
    question_type_label = _get_question_type_label(report.report_type)
    if question_type_label is None:
        return None
    asker_names = _get_person_names(
        [
            asker.speaker_id
            for asker in CRUDReportAsker(session).get_all_by_report_id(report.id)
            if asker.speaker_id is not None
        ],
        session,
    )
    answerer_names = _get_person_names(
        [
            participant.speaker_id
            for participant in CRUDReportParticipant(
                session
            ).get_all_by_report_id_and_role(report.id, ParticipantRole.ANSWERER)
            if participant.speaker_id is not None
        ],
        session,
    )
    if not asker_names or not answerer_names:
        return None
    return (
        f"{question_type_label}. Question by {_get_names_label(asker_names)}, "
        f"answered by {_get_names_label(answerer_names)}. "
        f"{_get_citation_sentence(report, sitting_date_label)}"
    )


def _is_member_paragraph(speech: Speech) -> bool:
    return (
        speech.speaker is not None
        and speech.speaker != _EMPTY_LABEL
        and not is_chair_speaker_label(speech.speaker)
    )


# NOTE: a heading line, "Resolved," or "I support." names no subject, and nor do the bare words that move a Bill to its next reading, a $100 or $10 cut to a Head of the Estimates or a motion on the Order Paper; a longer paragraph that ends on them is a speech that closes on its motion, so it still says something
def _is_describing_paragraph(transcript: str) -> bool:
    text = transcript.strip()
    if len(text) < _MIN_DESCRIBING_PARAGRAPH_LENGTH:
        return False
    if len(text) > _MAX_MOVING_WORDS_PARAGRAPH_LENGTH:
        return True
    return _MOVING_WORDS_AT_END.search(text) is None


# NOTE: the chair's calls, such as "Mr Speaker: Ms Hazel Poa.", name no subject either, so a paragraph outside the chair that says something comes before one of the chair's, and the opening paragraph stays when none says something
def _get_describing_paragraph_quote(
    speeches: list[Speech], opening_speech: Speech
) -> str:
    describing_speeches = [
        speech
        for speech in speeches
        if speech.speaker is not None
        and speech.speaker != _EMPTY_LABEL
        and _is_describing_paragraph(speech.transcript)
    ]
    member_speeches = [
        speech for speech in describing_speeches if _is_member_paragraph(speech)
    ]
    described_speech = [*member_speeches, *describing_speeches, opening_speech][0]
    return get_paragraph_quote(
        described_speech.speaker or _EMPTY_LABEL, described_speech.transcript
    )


def _is_substantive_reply_paragraph(transcript: str) -> bool:
    text = transcript.strip()
    if len(text) < _MIN_DESCRIBING_PARAGRAPH_LENGTH:
        return False
    return _PROCEDURAL_REPLY_OPENING.search(text) is None


# NOTE: quoting the answering Minister's opening reply instead of the asker's question boilerplate tells searchers and chat recipients what was answered, and names supplementary questions when Parliament held them
def _get_question_reply_description(
    report: Report, speeches: list[Speech], session: Session
) -> Optional[str]:
    if report.report_type not in _QUESTION_REPORT_TYPES:
        return None
    participants = CRUDReportParticipant(session).get_all_by_report_id(report.id)
    answerer_participants = [
        participant
        for participant in participants
        if participant.role == ParticipantRole.ANSWERER
    ]
    answerer_membership_ids = {
        participant.speaker_id
        for participant in answerer_participants
        if participant.speaker_id is not None
    }
    if not answerer_membership_ids:
        return None
    answerer_names = _get_person_names(
        [
            participant.speaker_id
            for participant in answerer_participants
            if participant.speaker_id is not None
        ],
        session,
    )
    if not answerer_names:
        return None
    answerer_speeches = [
        speech
        for speech in speeches
        if speech.speaker_id in answerer_membership_ids
        and speech.transcript.strip() != _EMPTY_LABEL
    ]
    if not answerer_speeches:
        return None
    reply_speech = next(
        (
            speech
            for speech in answerer_speeches
            if _is_substantive_reply_paragraph(speech.transcript)
        ),
        answerer_speeches[0],
    )
    answerer_label = _get_names_label(answerer_names)
    reply_quote = get_transcript_quote(reply_speech.transcript)
    if report.report_type == ReportType.ORAL_ANSWER:
        is_with_supplementaries = any(
            participant.role in _SUPPLEMENTARY_PARTICIPANT_ROLES
            for participant in participants
        )
        if is_with_supplementaries:
            return (
                f"Oral answer by {answerer_label} and supplementary questions. "
                f"{_OPENING_QUOTE}{reply_quote}{_CLOSING_QUOTE}"
            )
        return (
            f"Oral answer by {answerer_label}: "
            f"{_OPENING_QUOTE}{reply_quote}{_CLOSING_QUOTE}"
        )
    return (
        f"{answerer_label} replied in writing: "
        f"{_OPENING_QUOTE}{reply_quote}{_CLOSING_QUOTE}"
    )


def _get_report_description(
    report: Report, sitting_date_label: str, session: Session
) -> str:
    speeches = CRUDSpeech(session).get_all_by_report_id(report.id)
    question_reply_description = _get_question_reply_description(
        report, speeches, session
    )
    if question_reply_description is not None:
        return question_reply_description
    first_speech = next(iter(speeches), None)
    if (
        first_speech is None
        or first_speech.speaker is None
        or first_speech.speaker == _EMPTY_LABEL
    ):
        question_description = _get_question_description(
            report, sitting_date_label, session
        )
        if question_description is not None:
            return question_description
        speaker_names = _get_speaker_names_in_speaking_order(report.id, session)
        # NOTE: "From the sitting of {date}." repeats the date the title gives, so a report where no Member speaks, such as a first reading, quotes its first paragraph that says something, such as the Bill's long title
        if not speaker_names:
            return next(
                (
                    get_transcript_quote(speech.transcript)
                    for speech in speeches
                    if _is_describing_paragraph(speech.transcript)
                ),
                f"From the sitting of {sitting_date_label}.",
            )
        return _get_speakers_sentence(speaker_names)
    return _get_describing_paragraph_quote(speeches, first_speech)


def _get_stage_title_label(stage: BillStage) -> str:
    if stage == BillStage.FIRST_READING:
        return _FIRST_READING_TITLE_LABEL
    if stage == BillStage.THIRD_READING:
        return _THIRD_READING_TITLE_LABEL
    if stage == BillStage.THIRD_READING_ORDER:
        return _THIRD_READING_TITLE_LABEL
    return _SECOND_READING_TITLE_LABEL


def _get_report_title(
    report_heading: str,
    sitting_date_label: str,
    stage_lines: list[BillStageLine],
    report_part: Optional[BillReportPart],
) -> str:
    if report_part == BillReportPart.MINISTERS_REPLY:
        return f"{_MINISTERS_REPLY_TITLE_LABEL}, {report_heading}, {sitting_date_label}"
    if report_part == BillReportPart.SECOND_READING_DEBATE_RESUMED:
        return f"{_SECOND_READING_DEBATE_RESUMED_TITLE_LABEL}, {report_heading}, {sitting_date_label}"
    if not stage_lines:
        return f"{report_heading}, {sitting_date_label}"
    bill_title = _LEADING_THE.sub(_EMPTY_LABEL, report_heading)
    if report_part == BillReportPart.SECOND_AND_THIRD_READING:
        return f"{_SECOND_AND_THIRD_READING_TITLE_LABEL} of the {bill_title}, {sitting_date_label}"
    stage_label = _get_stage_title_label(stage_lines[0].stage)
    return f"{stage_label} of the {bill_title}, {sitting_date_label}"


# NOTE: a Bill debate opens on an order line with no speaker, which the title already names, so the description quotes from the Member who moves the Bill, the first speaker outside the chair, onwards
def _get_bill_report_description(report_id: int, session: Session) -> Optional[str]:
    speeches = CRUDSpeech(session).get_all_by_report_id(report_id)
    mover_index = next(
        (
            index
            for index, speech in enumerate(speeches)
            if _is_member_paragraph(speech)
        ),
        None,
    )
    if mover_index is None:
        return None
    return _get_describing_paragraph_quote(
        speeches[mover_index:], speeches[mover_index]
    )


# NOTE: an adjournment matter opens on the motion that Parliament adjourn, so the description is the first paragraph outside the chair by anyone but its mover, the Member who raised the matter
def _get_adjournment_matter_description(
    report_id: int, session: Session
) -> Optional[str]:
    debate_speeches = [
        speech
        for speech in CRUDSpeech(session).get_all_by_report_id(report_id)
        if speech.speaker is not None
        and speech.speaker != _EMPTY_LABEL
        and not is_chair_speaker_label(speech.speaker)
    ]
    if not debate_speeches:
        return None
    mover_speech = debate_speeches[0]
    if _ADJOURN_WORD.search(mover_speech.transcript) is None:
        return None
    for speech in debate_speeches[1:]:
        if speech.speaker is not None and speech.speaker != mover_speech.speaker:
            return get_paragraph_quote(speech.speaker, speech.transcript)
    return None


def _get_report_preview_description(
    report: Report,
    sitting_date_label: str,
    stage_lines: list[BillStageLine],
    session: Session,
) -> str:
    if report.report_type == ReportType.ADJOURNMENT_MATTER:
        adjournment_matter_description = _get_adjournment_matter_description(
            report.id, session
        )
        if adjournment_matter_description is not None:
            return adjournment_matter_description
    if not stage_lines:
        return _get_report_description(report, sitting_date_label, session)
    bill_report_description = _get_bill_report_description(report.id, session)
    if bill_report_description is None:
        return _get_report_description(report, sitting_date_label, session)
    return bill_report_description


# NOTE: a part on the first reading is no debate, so a resumed line with no printed date takes the latest earlier sitting of a part with no first reading
def _get_earlier_second_reading_date(
    sitting_date: datetime, report_bill: ReportBill
) -> Optional[date]:
    return max(
        (
            reading_report.sitting_date.date()
            for reading_report in report_bill.reading_reports
            if reading_report.sitting_date.date() < sitting_date.date()
            and not any(
                stage_line.stage == BillStage.FIRST_READING
                for stage_line in report_bill.sprs_report_id_to_stage_lines.get(
                    reading_report.report_id, []
                )
            )
        ),
        default=None,
    )


def _get_report_part_description(
    report: Report,
    sitting_date_label: str,
    stage_lines: list[BillStageLine],
    report_part: Optional[BillReportPart],
    report_bill: Optional[ReportBill],
    session: Session,
) -> str:
    if report_part == BillReportPart.MINISTERS_REPLY:
        bill_report_description = _get_bill_report_description(report.id, session)
        if bill_report_description is not None:
            return bill_report_description
    report_preview_description = _get_report_preview_description(
        report, sitting_date_label, stage_lines, session
    )
    if report_part == BillReportPart.SECOND_AND_THIRD_READING:
        third_reading_line = [
            stage_line
            for stage_line in stage_lines
            if stage_line.stage == BillStage.THIRD_READING
        ][-1]
        return f"{report_preview_description}{_SENTENCE_SEPARATOR}{get_transcript_quote(third_reading_line.printed_text)}"
    if report_part != BillReportPart.SECOND_READING_DEBATE_RESUMED:
        return report_preview_description
    if report_bill is None:
        return report_preview_description
    opening_speech = CRUDSpeech(session).get_first_by_report_id(report.id)
    if opening_speech is None:
        return report_preview_description
    resumed_from = get_resumed_from_label(
        opening_speech.transcript,
        _get_earlier_second_reading_date(report.sitting_date, report_bill),
        report.sitting_date.year,
    )
    if resumed_from is None:
        return report_preview_description
    return f"{_DEBATE_RESUMED_FROM} {resumed_from}.{_SENTENCE_SEPARATOR}{report_preview_description}"


# NOTE: the record can print a Bill's stage lines in a report it titles as something else, such as the Adjournment to a Later Day Motion of 16 November 1960, so only a report whose title names a Bill takes the stage
def _get_report_stage_lines(report: Report, session: Session) -> list[BillStageLine]:
    if _BILL_WORD.search(report.title) is None:
        return []
    return CRUDBillStageLine(session).get_all_by_sprs_report_ids_excluding_report_ids(
        [report.report_id], []
    )


def _get_report_preview(report: Report, session: Session) -> PreviewData:
    sitting_date_label = get_sitting_date_label(report.sitting_date.date())
    report_stage_lines = _get_report_stage_lines(report, session)
    report_bill = get_report_bill(report, session)
    report_part = (
        None
        if report_bill is None
        else get_report_bill_part(report, report_bill, session)
    )
    report_heading = get_report_heading(report.title, report.subtitle)
    return PreviewData(
        title=_get_report_title(
            report_heading, sitting_date_label, report_stage_lines, report_part
        ),
        description=_get_report_part_description(
            report,
            sitting_date_label,
            report_stage_lines,
            report_part,
            report_bill,
            session,
        ),
        preview_type=PreviewType.ARTICLE,
        path=_get_report_path(report.report_id),
        is_found=True,
        report_title=report_heading,
        person_name=_EMPTY_LABEL,
        ministry_feed_title=_EMPTY_LABEL,
        sitting_date=report.sitting_date.date(),
    )


def _get_speech_title(speech: Speech, report: Report) -> str:
    sitting_date_label = get_sitting_date_label(report.sitting_date.date())
    report_heading = get_report_heading(report.title, report.subtitle)
    if speech.speaker is None or speech.speaker == _EMPTY_LABEL:
        return f"{report_heading}, {sitting_date_label}"
    return (
        f"{speech.speaker}, {sitting_date_label}{_TITLE_PART_SEPARATOR}{report_heading}"
    )


def _get_speech_preview(
    report: Report, speech_ordinal: int, speech_anchor: str, session: Session
) -> PreviewData:
    speeches = CRUDSpeech(session).get_all_by_report_id(report.id)
    ordinal_to_anchor = {
        speech.ordinal: get_speech_anchor(speech.transcript) for speech in speeches
    }
    linked_ordinal = get_linked_speech_ordinal(
        ordinal_to_anchor,
        get_ordinal_to_anchor_after_note(
            {speech.ordinal: speech.transcript for speech in speeches}
        ),
        get_uncounted_heading_ordinals(
            report.report_type,
            report.sitting_date,
            {speech.ordinal: speech.kind for speech in speeches},
        ),
        speech_ordinal,
        speech_anchor,
    )
    if linked_ordinal is None:
        return _get_report_preview(report, session)
    ordinal_to_speech = {speech.ordinal: speech for speech in speeches}
    linked_speech = ordinal_to_speech[linked_ordinal]
    query = urlencode(
        {
            _SPEECH_ORDINAL_PARAMETER: linked_ordinal,
            _SPEECH_ANCHOR_PARAMETER: ordinal_to_anchor[linked_ordinal],
        }
    )
    return PreviewData(
        title=_get_speech_title(linked_speech, report),
        description=get_transcript_quote(linked_speech.transcript),
        preview_type=PreviewType.ARTICLE,
        path=f"{_get_report_path(report.report_id)}?{query}",
        is_found=True,
        report_title=get_report_heading(report.title, report.subtitle),
        person_name=_EMPTY_LABEL,
        ministry_feed_title=_EMPTY_LABEL,
        sitting_date=report.sitting_date.date(),
    )


def _get_parliament_label(parliament_number: int) -> str:
    if parliament_number == _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER:
        return _LEGISLATIVE_ASSEMBLY_LABEL
    return f"Parliament {parliament_number}"


def _get_parliament_range_label(parliament_numbers: list[int]) -> str:
    first_label = _get_parliament_label(min(parliament_numbers))
    last_label = _get_parliament_label(max(parliament_numbers))
    if first_label == last_label:
        return first_label
    return f"{first_label} to {last_label}"


# NOTE: the membership rows file the 1959 to 1965 Legislative Assembly under Parliament 1, so the chamber comes from the reports the person spoke in
def _get_chamber_range_label(report_parliament_numbers: list[int]) -> str:
    parliament_numbers = [
        parliament_number
        for parliament_number in report_parliament_numbers
        if parliament_number != _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
    ]
    if not parliament_numbers:
        return _LEGISLATIVE_ASSEMBLY_PHRASE
    parliament_range_label = _get_parliament_range_label(parliament_numbers)
    if len(parliament_numbers) == len(report_parliament_numbers):
        return parliament_range_label
    return f"{_LEGISLATIVE_ASSEMBLY_PHRASE} and {parliament_range_label}"


def _get_person_reports(memberships: list[Speaker], session: Session) -> list[Report]:
    report_ids = set(
        CRUDSpeech(session).get_report_id_to_speech_count_by_membership_ids(
            [membership.id for membership in memberships]
        )
    ).difference(get_taken_down_report_ids(session))
    return CRUDReport(session).get_by_ids(sorted(report_ids))


def _get_person_title_suffix(report_parliament_numbers: list[int]) -> str:
    if report_parliament_numbers and all(
        parliament_number == _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
        for parliament_number in report_parliament_numbers
    ):
        return _LEGISLATIVE_ASSEMBLY_PERSON_TITLE_SUFFIX
    return _PERSON_TITLE_SUFFIX


def _get_seat_labels(membership: Speaker, session: Session) -> list[str]:
    membership_id_to_location_names = CRUDAttendance(
        session
    ).get_membership_id_to_location_names_by_membership_ids([membership.id])
    labels = [
        membership.party,
        *membership_id_to_location_names.get(membership.id, []),
    ]
    return [label for label in labels if label != _EMPTY_LABEL]


def _get_short_sitting_date_label(sitting_date: date) -> str:
    return f"{sitting_date.day} {sitting_date:%b} {sitting_date.year}"


def _get_compact_year_range_label(first_year: int, last_year: int) -> str:
    if first_year == last_year:
        return f"{first_year}"
    return f"{first_year}{_EN_DASH}{last_year}"


def _get_latest_report_sort_key(report: Report) -> tuple[int, bool, int, int, int]:
    return (
        -report.sitting_date.toordinal(),
        report.printed_place is None,
        report.printed_place or 0,
        report.speech_number,
        report.id,
    )


def _get_person_other_names_line(person_id: int, session: Session) -> str:
    name_spellings = CRUDPersonNameSpelling(session).get_all_by_person_ids([person_id])
    return get_other_names_line(
        [
            name_spelling.spelling
            for name_spelling in name_spellings
            if name_spelling.kind == PersonNameSpellingKind.OTHER_SPELLING
            or name_spelling.kind == PersonNameSpellingKind.TRANSLITERATION
        ],
        [
            name_spelling.spelling
            for name_spelling in name_spellings
            if name_spelling.kind == PersonNameSpellingKind.OTHER_NAME
        ],
    )


def _get_person_description(
    person_id: int,
    person_name: str,
    memberships: list[Speaker],
    reports: list[Report],
    session: Session,
) -> str:
    seat_labels = [] if not memberships else _get_seat_labels(memberships[-1], session)
    other_names_line = _get_person_other_names_line(person_id, session)
    other_names_parts = (
        [f"{other_names_line}."] if other_names_line != _EMPTY_LABEL else []
    )
    if not reports:
        return _SENTENCE_SEPARATOR.join(
            [
                f"No reports in this archive for {person_name}.",
                *([f"{_SEAT_SEPARATOR.join(seat_labels)}."] if seat_labels else []),
                *other_names_parts,
            ]
        )
    years = [report.sitting_date.year for report in reports]
    year_range_label = _get_compact_year_range_label(min(years), max(years))
    context_label = (
        _SEAT_SEPARATOR.join(seat_labels)
        if seat_labels
        else _get_chamber_range_label([report.parliament_number for report in reports])
    )
    latest_report = min(reports, key=_get_latest_report_sort_key)
    latest_heading = get_report_heading(latest_report.title, latest_report.subtitle)
    latest_date_label = _get_short_sitting_date_label(latest_report.sitting_date.date())
    return _SENTENCE_SEPARATOR.join(
        [
            f"{context_label} ({year_range_label}).",
            f"Most recent: {_OPENING_QUOTE}{latest_heading}{_CLOSING_QUOTE} ({latest_date_label}).",
            *other_names_parts,
        ]
    )


def _get_person_preview(person_id: int, session: Session) -> PreviewData:
    person = CRUDPerson(session).get(person_id)
    if person is None:
        return get_not_found_preview()
    memberships = CRUDMembership(session).get_all_by_person_id(person.id)
    reports = _get_person_reports(memberships, session)
    return PreviewData(
        title=f"{person.canonical_name}, {_get_person_title_suffix([report.parliament_number for report in reports])}",
        description=_get_person_description(
            person.id, person.canonical_name, memberships, reports, session
        ),
        preview_type=PreviewType.WEBSITE,
        path=f"{PERSON_PATH_PREFIX}{person.id}-{get_person_slug(person.canonical_name)}",
        is_found=True,
        report_title=_EMPTY_LABEL,
        person_name=person.canonical_name,
        ministry_feed_title=_EMPTY_LABEL,
        sitting_date=None,
    )


def _get_reports_sentence(reports: list[Report]) -> str:
    listed_titles = _get_names_label(
        [f'"{report.title}"' for report in reports[:_LISTED_REPORT_COUNT]]
    )
    if len(reports) > _LISTED_REPORT_COUNT:
        return f"{len(reports):,} reports, among them {listed_titles}."
    word = _REPORT_WORD if len(reports) == 1 else _REPORTS_WORD
    return f"{len(reports):,} {word}: {listed_titles}."


def _get_sitting_chamber_sentence(report: Report) -> str:
    parliament_label = _get_parliament_label(report.parliament_number)
    if report.sitting_number is None:
        return f"{parliament_label}."
    return f"{parliament_label}, sitting {report.sitting_number}."


def _get_sitting_description(reports: list[Report]) -> str:
    shown_reports = [
        report for report in reports if not is_report_slug_taken_down(report.report_id)
    ]
    if not shown_reports:
        return _DEFAULT_DESCRIPTION
    return _SENTENCE_SEPARATOR.join(
        [
            _get_sitting_chamber_sentence(shown_reports[0]),
            _get_reports_sentence(shown_reports),
        ]
    )


def _get_sittings_preview(session: Session) -> PreviewData:
    sitting_count = CRUDSitting(session).get_count()
    last_sitting_date = get_date_from_datetime(
        CRUDReport(session).get_max_sitting_date()
    )
    if last_sitting_date is not None and sitting_count > 0:
        word = _SITTING_DAY_WORD if sitting_count == 1 else _SITTING_DAYS_WORD
        description = (
            f"Latest sitting: {get_sitting_date_label(last_sitting_date)}. "
            f"{sitting_count:,} {word} across Parliament and the Legislative Assembly "
            f"since 1955, with attendance, debates, and answers."
        )
    else:
        description = _SITTINGS_FALLBACK_DESCRIPTION
    return PreviewData(
        title=_SITTINGS_TITLE,
        description=description,
        preview_type=PreviewType.WEBSITE,
        path=_SITTINGS_PATH,
        is_found=True,
        report_title=_EMPTY_LABEL,
        person_name=_EMPTY_LABEL,
        ministry_feed_title=_EMPTY_LABEL,
        sitting_date=None,
    )


def _get_sitting_preview(sitting_date: date, session: Session) -> PreviewData:
    reports = CRUDReport(session).get_all_by_sitting_date(
        datetime.combine(sitting_date, time.min)
    )
    if not reports:
        return get_not_found_preview()
    return PreviewData(
        title=f"Sitting of {get_sitting_date_label(sitting_date)}",
        description=_get_sitting_description(reports),
        preview_type=PreviewType.WEBSITE,
        path=f"{SITTING_PATH_PREFIX}{sitting_date.isoformat()}",
        is_found=True,
        report_title=_EMPTY_LABEL,
        person_name=_EMPTY_LABEL,
        ministry_feed_title=_EMPTY_LABEL,
        sitting_date=None,
    )


def _get_year_range_label(first_year: int, last_year: int) -> str:
    if first_year == last_year:
        return f"{first_year}"
    return f"{first_year} to {last_year}"


def _get_act_bill_ids(act: Act, session: Session) -> list[int]:
    entry_bill_ids = [
        entry.bill_id
        for entry in CRUDActHistoryEntry(session).get_all_by_act_id(act.id)
    ]
    return sorted(
        {bill_id for bill_id in [act.bill_id, *entry_bill_ids] if bill_id is not None}
    )


def _get_act_debate_sentence(
    act_title: str, bill_ids: list[int], session: Session
) -> str:
    visible_bills = get_bill_id_to_visible_bill(
        bill_ids, get_taken_down_report_ids(session), session
    ).values()
    report_id_to_report = {
        report.id: report
        for visible_bill in visible_bills
        for report in visible_bill.reports
    }
    if not report_id_to_report:
        return f"No debate reports in this archive for {act_title}."
    bill_word = _BILL_COUNT_WORD if len(visible_bills) == 1 else _BILLS_COUNT_WORD
    report_word = (
        _DEBATE_REPORT_WORD if len(report_id_to_report) == 1 else _DEBATE_REPORTS_WORD
    )
    years = [report.sitting_date.year for report in report_id_to_report.values()]
    return (
        f"{len(visible_bills):,} {bill_word} with debates in "
        f"{len(report_id_to_report):,} {report_word}, "
        f"{_get_year_range_label(min(years), max(years))}."
    )


def _get_act_description(act: Act, session: Session) -> str:
    debate_sentence = _get_act_debate_sentence(
        act.title, _get_act_bill_ids(act, session), session
    )
    if act.repealed_act_entry_id is None:
        return _SENTENCE_SEPARATOR.join([debate_sentence, _STATUTES_ONLINE_SENTENCE])
    repealed_act_entry = CRUDRepealedActEntry(session).get_by_ids(
        [act.repealed_act_entry_id]
    )[0]
    return _SENTENCE_SEPARATOR.join(
        [
            debate_sentence,
            f"{get_repeal_status(repealed_act_entry.printed_title)}.",
            _STATUTES_ONLINE_SENTENCE,
        ]
    )


def _get_repealed_act_description(repealed_act: RepealedAct, session: Session) -> str:
    return _SENTENCE_SEPARATOR.join(
        [
            _get_act_debate_sentence(
                repealed_act.title, repealed_act.bill_ids, session
            ),
            f"{repealed_act.repeal_status}.",
            _STATUTES_ONLINE_SENTENCE,
        ]
    )


def _get_found_act_preview(sso_code: str, title: str, description: str) -> PreviewData:
    return PreviewData(
        title=f"{title}, {_ACT_TITLE_SUFFIX}",
        description=description,
        preview_type=PreviewType.WEBSITE,
        path=f"{ACT_PATH_PREFIX}{quote(sso_code, safe='')}",
        is_found=True,
        report_title=_EMPTY_LABEL,
        person_name=_EMPTY_LABEL,
        ministry_feed_title=_EMPTY_LABEL,
        sitting_date=None,
    )


def _get_repealed_act_preview(sso_code: str, session: Session) -> PreviewData:
    try:
        repealed_act = get_validated_repealed_act(sso_code, session)
    except ActNotFoundException:
        return get_not_found_preview()
    return _get_found_act_preview(
        repealed_act.sso_code,
        repealed_act.title,
        _get_repealed_act_description(repealed_act, session),
    )


def _get_act_preview(sso_code: str, session: Session) -> PreviewData:
    act = CRUDAct(session).get_by_sso_code(sso_code)
    if act is None:
        return _get_repealed_act_preview(sso_code, session)
    return _get_found_act_preview(
        act.sso_code, act.title, _get_act_description(act, session)
    )


def _get_ministry_preview(ministry_slug: str, session: Session) -> PreviewData:
    ministry_page_reading = get_ministry_page_reading(session)
    try:
        ministry_page = get_ministry_page_by_slug(ministry_page_reading, ministry_slug)
    except OfficeMinistryNotFoundException:
        return get_not_found_preview()
    is_feed_advertised = not is_ministry_page_former(
        ministry_page, ministry_page_reading
    ) and is_ministry_page_with_questions(
        ministry_page, ministry_page_reading, get_ministry_ids_with_questions(session)
    )
    return PreviewData(
        title=f"{ministry_page.name}, {_MINISTRY_TITLE_SUFFIX}",
        description=f"{_MINISTRY_DESCRIPTION_PREFIX}{ministry_page.name}.",
        preview_type=PreviewType.WEBSITE,
        path=f"{MINISTRY_PATH_PREFIX}{quote(ministry_page.slug, safe='')}",
        is_found=True,
        report_title=_EMPTY_LABEL,
        person_name=_EMPTY_LABEL,
        ministry_feed_title=(
            get_ministry_feed_title(ministry_page.name)
            if is_feed_advertised
            else _EMPTY_LABEL
        ),
        sitting_date=None,
    )


def _get_budget_preview(financial_year: int, session: Session) -> PreviewData:
    financial_years = CRUDBudgetReport(
        session
    ).get_all_financial_years_by_financial_years_excluding_report_ids(
        [financial_year], get_taken_down_report_ids(session)
    )
    if not financial_years:
        return get_not_found_preview()
    return PreviewData(
        title=get_budget_title(financial_year),
        description=_BUDGET_DESCRIPTION_TEMPLATE.format(year=financial_year),
        preview_type=PreviewType.WEBSITE,
        path=f"{BUDGET_PATH_PREFIX}{financial_year}",
        is_found=True,
        report_title=_EMPTY_LABEL,
        person_name=_EMPTY_LABEL,
        ministry_feed_title=_EMPTY_LABEL,
        sitting_date=None,
    )


# NOTE: the head debates of a year's Budget are the ones services/budget.py lists, so a head has a preview exactly where it has a page
def _get_budget_head_preview(
    financial_year: int, head_code: str, session: Session
) -> PreviewData:
    stored_head_code = head_code.upper()
    excluded_report_ids = get_taken_down_report_ids(session)
    head_reports = [
        budget_report
        for budget_report in CRUDBudgetReport(
            session
        ).get_all_by_financial_year_excluding_report_ids(
            financial_year, excluded_report_ids
        )
        if budget_report.kind == BudgetReportKind.HEAD_DEBATE
        and not budget_report.is_on_account
        and budget_report.head_code == stored_head_code
    ]
    if not head_reports:
        return get_not_found_preview()
    heads_printed = [
        line.head_printed
        for line in CRUDBudgetLine(
            session
        ).get_all_by_sprs_report_ids_excluding_report_ids(
            [budget_report.sprs_report_id for budget_report in head_reports],
            excluded_report_ids,
        )
        if line.head_code == stored_head_code and line.head_printed is not None
    ]
    head = get_head_printed(stored_head_code, heads_printed)
    body = next(
        (
            budget_report.body_printed
            for budget_report in head_reports
            if budget_report.body_printed is not None
        ),
        _BUDGET_HEAD_WITHOUT_BODY_TEMPLATE.format(head=head),
    )
    return PreviewData(
        title=_BUDGET_HEAD_TITLE_TEMPLATE.format(
            body=body, head=head, year=financial_year
        ),
        description=_BUDGET_HEAD_DESCRIPTION_TEMPLATE.format(
            body=body, head=head, year=financial_year
        ),
        preview_type=PreviewType.WEBSITE,
        path=get_budget_head_path(financial_year, stored_head_code),
        is_found=True,
        report_title=_EMPTY_LABEL,
        person_name=_EMPTY_LABEL,
        ministry_feed_title=_EMPTY_LABEL,
        sitting_date=None,
    )


# NOTE: /budgets shows the newest Budget, so its preview and canonical link are that year's page
def _get_latest_budget_preview(session: Session) -> PreviewData:
    financial_years = CRUDBudgetReport(
        session
    ).get_all_financial_years_excluding_report_ids(get_taken_down_report_ids(session))
    if not financial_years:
        return get_not_found_preview()
    return _get_budget_preview(financial_years[-1], session)


def _get_seats_preview(
    legislature_name: str, legislature_key: str, opening_date: date
) -> PreviewData:
    return PreviewData(
        title=f"{legislature_name}{_TITLE_PART_SEPARATOR}{_SEATS_TITLE}",
        description=f"{_SEATS_DESCRIPTION_PREFIX}{get_sitting_date_label(opening_date)}",
        preview_type=PreviewType.WEBSITE,
        path=f"{SEATS_PATH_PREFIX}{legislature_key}",
        is_found=True,
        report_title=_EMPTY_LABEL,
        person_name=_EMPTY_LABEL,
        ministry_feed_title=_EMPTY_LABEL,
        sitting_date=None,
    )


def _get_seated_parliament_number_to_opening_date(session: Session) -> dict[int, date]:
    parliament_number_to_first_sitting_date = CRUDReport(
        session
    ).get_parliament_number_to_first_sitting_date()
    return {
        parliament_number: parliament_number_to_first_sitting_date[
            parliament_number
        ].date()
        for parliament_number in get_seated_parliament_numbers(
            list(parliament_number_to_first_sitting_date)
        )
    }


def _get_parliament_seats_preview(
    parliament_number: int, session: Session
) -> PreviewData:
    seated_parliament_number_to_opening_date = (
        _get_seated_parliament_number_to_opening_date(session)
    )
    if parliament_number not in seated_parliament_number_to_opening_date:
        return get_not_found_preview()
    return _get_seats_preview(
        _get_parliament_label(parliament_number),
        get_parliament_key(parliament_number),
        seated_parliament_number_to_opening_date[parliament_number],
    )


# NOTE: /seats shows the latest Parliament, so its preview and canonical link are that Parliament's page
def _get_latest_seats_preview(session: Session) -> PreviewData:
    seated_parliament_number_to_opening_date = (
        _get_seated_parliament_number_to_opening_date(session)
    )
    if not seated_parliament_number_to_opening_date:
        return get_not_found_preview()
    latest_parliament_number = max(seated_parliament_number_to_opening_date)
    return _get_seats_preview(
        _get_parliament_label(latest_parliament_number),
        get_parliament_key(latest_parliament_number),
        seated_parliament_number_to_opening_date[latest_parliament_number],
    )


def _get_legislative_assembly_seats_preview(
    election_year: int, session: Session
) -> PreviewData:
    legislative_assembly = CRUDLegislativeAssembly(session).get(election_year)
    if legislative_assembly is None:
        return get_not_found_preview()
    year_range_label = _get_year_range_label(
        legislative_assembly.first_sitting_date.year,
        legislative_assembly.last_sitting_date.year,
    )
    return _get_seats_preview(
        f"{_LEGISLATIVE_ASSEMBLY_LABEL} ({year_range_label})",
        get_legislative_assembly_key(election_year),
        legislative_assembly.first_sitting_date,
    )


def _get_uncached_preview(
    path: str, speech_ordinal: Optional[int], speech_anchor: str, session: Session
) -> PreviewData:
    report_match = _REPORT_PATH.match(path)
    if report_match is not None:
        report_by_slug = _get_report_by_slug(report_match.group(1), session)
        if report_by_slug is None:
            return get_not_found_preview()
        if speech_ordinal is None or speech_anchor == _EMPTY_ANCHOR:
            return _get_report_preview(report_by_slug, session)
        return _get_speech_preview(
            report_by_slug, speech_ordinal, speech_anchor, session
        )
    person_match = _PERSON_PATH.match(path)
    if person_match is not None:
        return _get_person_preview(int(person_match.group(1)), session)
    sitting_match = _SITTING_PATH.match(path)
    if sitting_match is not None:
        return _get_sitting_preview(date.fromisoformat(sitting_match.group(1)), session)
    if path == _SITTINGS_PATH:
        return _get_sittings_preview(session)
    act_match = _ACT_PATH.match(path)
    if act_match is not None:
        return _get_act_preview(act_match.group(1), session)
    ministry_match = _MINISTRY_PATH.match(path)
    if ministry_match is not None:
        return _get_ministry_preview(ministry_match.group(1), session)
    if path == _BUDGETS_PATH:
        return _get_latest_budget_preview(session)
    budget_match = _BUDGET_PATH.match(path)
    if budget_match is not None:
        return _get_budget_preview(int(budget_match.group(1)), session)
    budget_head_match = _BUDGET_HEAD_PATH.match(path)
    if budget_head_match is not None:
        return _get_budget_head_preview(
            int(budget_head_match.group(1)), budget_head_match.group(2), session
        )
    if path == _SEATS_PATH:
        return _get_latest_seats_preview(session)
    parliament_seats_match = _PARLIAMENT_SEATS_PATH.match(path)
    if parliament_seats_match is not None:
        return _get_parliament_seats_preview(
            int(parliament_seats_match.group(1)), session
        )
    legislative_assembly_seats_match = _LEGISLATIVE_ASSEMBLY_SEATS_PATH.match(path)
    if legislative_assembly_seats_match is not None:
        return _get_legislative_assembly_seats_preview(
            int(legislative_assembly_seats_match.group(1)), session
        )
    return get_not_found_preview()


def _is_database_path(path: str) -> bool:
    return (
        _REPORT_PATH.match(path) is not None
        or _PERSON_PATH.match(path) is not None
        or _SITTING_PATH.match(path) is not None
        or path == _SITTINGS_PATH
        or _ACT_PATH.match(path) is not None
        or _MINISTRY_PATH.match(path) is not None
        or path == _BUDGETS_PATH
        or _BUDGET_PATH.match(path) is not None
        or _BUDGET_HEAD_PATH.match(path) is not None
        or path == _SEATS_PATH
        or _PARLIAMENT_SEATS_PATH.match(path) is not None
        or _LEGISLATIVE_ASSEMBLY_SEATS_PATH.match(path) is not None
    )


def _get_cache_with_preview(
    cache_key: tuple[str, Optional[int], str], preview: PreviewData
) -> dict[tuple[str, Optional[int], str], _CachedPreview]:
    now = monotonic()
    live_entries = [
        (key, cached_preview)
        for key, cached_preview in _cache_key_to_cached_preview.items()
        if now < cached_preview.expires_at and key != cache_key
    ]
    kept_entries = live_entries[-(_CACHE_MAX_ENTRIES - 1) :]
    return {
        **dict(kept_entries),
        cache_key: _CachedPreview(now + _CACHE_TTL_SECONDS, preview),
    }


def get_preview(
    path: str,
    speech_ordinal_text: Optional[str],
    speech_anchor_text: Optional[str],
    session: Session,
) -> PreviewData:
    global _cache_key_to_cached_preview
    page_path = path.rstrip(URL_SEPARATOR) or _HOME_PATH
    if not _is_database_path(page_path):
        return _get_fixed_preview(page_path)
    speech_ordinal = _get_speech_ordinal(speech_ordinal_text)
    speech_anchor = (
        _EMPTY_ANCHOR
        if speech_anchor_text is None
        else get_speech_anchor(speech_anchor_text)
    )
    cache_key = (page_path, speech_ordinal, speech_anchor)
    cached_preview = _cache_key_to_cached_preview.get(cache_key)
    if cached_preview is not None and monotonic() < cached_preview.expires_at:
        return cached_preview.preview
    preview = _get_uncached_preview(page_path, speech_ordinal, speech_anchor, session)
    if preview.is_found:
        _cache_key_to_cached_preview = _get_cache_with_preview(cache_key, preview)
    return preview
