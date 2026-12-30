from typing import Optional, Union

from sqlmodel import Session

from crud.bill_stage_line import CRUDBillStageLine
from crud.budget_line import CRUDBudgetLine
from crud.budget_report import CRUDBudgetReport
from crud.report import CRUDReport
from crud.speech import CRUDSpeech
from database.budget_line import BudgetLine
from database.budget_report import BudgetReport
from database.person import Person
from database.report import Report
from database.speech import Speech
from enums import (
    BillStage,
    BudgetLineFlag,
    BudgetLineKind,
    BudgetReportKind,
    BudgetSide,
)
from exceptions.budget import BudgetNotFoundException
from middleware.membership import get_membership_id_to_person
from middleware.ministry_budget import get_ministry_pages_by_budget_reports
from middleware.takedown import get_taken_down_report_ids
from schemas.budget import (
    BudgetDebateData,
    BudgetHeadData,
    BudgetHeadMinistryData,
    BudgetHeadSectionData,
    BudgetHeadSpeakerData,
    BudgetOfficeHolderData,
    BudgetStatementData,
    BudgetSubjectData,
    BudgetSubjectRaiserData,
    BudgetSupplyBillData,
    BudgetTotalData,
    BudgetUnnamedHeadsData,
    BudgetVoteData,
    BudgetVoteOnAccountData,
    GetAllBudgetsResponse,
    GetBudgetHeadResponse,
    GetBudgetResponse,
)
from utils.budget_head_paragraph import BudgetHeadParagraph
from utils.budget_head_printed import get_head_printed
from utils.budget_head_split import MAX_HEAD_ROW_LENGTH, get_paragraphs_of_head
from utils.budget_office_holder import get_speaker_key_to_office_printed
from utils.budget_subject import (
    BudgetSubject,
    get_member_speaker_keys,
    get_speaker_key_to_subjects,
)
from utils.person_slug import get_person_slug
from utils.report_slug import get_report_slug
from utils.speech_link import get_speech_anchor

_STATEMENT_KINDS = (BudgetReportKind.STATEMENT, BudgetReportKind.STATEMENT_DEBATE)
_SECTION_SIDES = (BudgetSide.MAIN, BudgetSide.DEVELOPMENT)
# NOTE: the words that move a Bill's second reading, in the whitespace the stored page wraps them with
_SECOND_READING_MOTION_PATTERN = r"be\s+now\s+read\s+a\s+second\s+time"
# NOTE: a short row that may open a head, as "_Head K – Ministry of Education_" does, or that moves a cut in it, where a report runs on with no such row; the split reads the cleaned text of the reports this finds
_HEAD_ROW_PATTERN_TEMPLATE = (
    r"^[_*#>[:space:]-]*head[_*[:space:]]+{head_code}([^[:alnum:]]|$)"
    r"|allocated for head[_*[:space:]]+D?{head_code}([^[:alnum:]]|$)"
)


# NOTE: most main votes of 1965 to 1972 name no side, so only a development line says which it is
def _get_line_side(line: BudgetLine) -> BudgetSide:
    if line.side == BudgetSide.DEVELOPMENT:
        return BudgetSide.DEVELOPMENT
    return BudgetSide.MAIN


def _get_head_code_to_sides(
    head_lines: list[BudgetLine],
) -> dict[str, set[BudgetSide]]:
    head_code_to_sides: dict[str, set[BudgetSide]] = {}
    for line in head_lines:
        if line.head_code is None:
            continue
        head_code_to_sides.setdefault(line.head_code, set()).add(_get_line_side(line))
    return head_code_to_sides


# NOTE: Main and Development Estimates are listed apart only where they number their heads apart, as in 1965 to 1972
def _is_numbered_apart(head_code_to_sides: dict[str, set[BudgetSide]]) -> bool:
    if any(len(sides) > 1 for sides in head_code_to_sides.values()):
        return False
    return len(set().union(*head_code_to_sides.values())) > 1


def _get_head_debate_sides(
    head_code: Optional[str],
    report_lines: list[BudgetLine],
    head_code_to_sides: dict[str, set[BudgetSide]],
) -> set[BudgetSide]:
    if head_code is None:
        return {_get_line_side(line) for line in report_lines}
    sides = head_code_to_sides.get(head_code)
    if sides is not None:
        return sides
    # NOTE: a head with no line takes the side whose numbers are as long as its own: four digits for Main, two or three for Development, in every year numbered apart
    return {
        side
        for lined_head_code, lined_sides in head_code_to_sides.items()
        if len(lined_head_code) == len(head_code)
        for side in lined_sides
    }


def _get_head_debate_side(
    head_code: Optional[str],
    report_lines: list[BudgetLine],
    head_code_to_sides: dict[str, set[BudgetSide]],
) -> BudgetSide:
    sides = _get_head_debate_sides(head_code, report_lines, head_code_to_sides)
    if sides == {BudgetSide.DEVELOPMENT}:
        return BudgetSide.DEVELOPMENT
    return BudgetSide.MAIN


def _get_debate(report: Report) -> BudgetDebateData:
    return BudgetDebateData(
        report_slug=get_report_slug(report.report_id),
        sitting_date=report.sitting_date.date(),
    )


def _get_head_data(
    budget_reports: list[BudgetReport],
    sprs_report_id_to_report: dict[str, Report],
    sprs_report_id_to_lines: dict[str, list[BudgetLine]],
) -> BudgetHeadData:
    head_code = budget_reports[0].head_code
    body_printed = next(
        (
            budget_report.body_printed
            for budget_report in budget_reports
            if budget_report.body_printed is not None
        ),
        None,
    )
    debates = [
        _get_debate(sprs_report_id_to_report[budget_report.sprs_report_id])
        for budget_report in budget_reports
    ]
    if head_code is None:
        return BudgetHeadData(
            body_printed=body_printed,
            head_code=None,
            head_printed=None,
            debates=debates,
        )
    heads_printed = [
        line.head_printed
        for budget_report in budget_reports
        for line in sprs_report_id_to_lines.get(budget_report.sprs_report_id, [])
        if line.head_code == head_code and line.head_printed is not None
    ]
    return BudgetHeadData(
        body_printed=body_printed,
        head_code=head_code,
        head_printed=get_head_printed(head_code, heads_printed),
        debates=debates,
    )


# NOTE: a range is stored as one line for each number in it, all printing the same words, so each printed form is listed once
def _get_heads_printed_without_a_debate(
    report_lines: list[BudgetLine],
    debated_head_codes: set[str],
    side: Optional[BudgetSide],
) -> list[str]:
    return list(
        dict.fromkeys(
            line.head_printed
            for line in report_lines
            if line.head_code is not None
            and line.head_printed is not None
            and line.head_code not in debated_head_codes
            and (side is None or _get_line_side(line) == side)
        )
    )


def _get_report_ids_of_head_debates_before_the_statement(
    budget_reports: list[BudgetReport],
    sprs_report_id_to_report: dict[str, Report],
) -> set[str]:
    statement_dates = [
        sprs_report_id_to_report[budget_report.sprs_report_id].sitting_date
        for budget_report in budget_reports
        if budget_report.kind == BudgetReportKind.STATEMENT
    ]
    if not statement_dates:
        return set()
    first_statement_date = min(statement_dates)
    return {
        budget_report.sprs_report_id
        for budget_report in budget_reports
        if budget_report.kind == BudgetReportKind.HEAD_DEBATE
        and sprs_report_id_to_report[budget_report.sprs_report_id].sitting_date
        < first_statement_date
    }


def _get_heads(
    head_debates: list[BudgetReport],
    sprs_report_id_to_report: dict[str, Report],
    sprs_report_id_to_lines: dict[str, list[BudgetLine]],
) -> list[BudgetHeadData]:
    head_key_to_budget_reports: dict[str, list[BudgetReport]] = {}
    for budget_report in head_debates:
        # NOTE: a debate with no head number is its own row, so it is keyed by its report
        head_key = budget_report.head_code or budget_report.sprs_report_id
        head_key_to_budget_reports.setdefault(head_key, []).append(budget_report)
    return [
        _get_head_data(
            head_budget_reports, sprs_report_id_to_report, sprs_report_id_to_lines
        )
        for head_budget_reports in head_key_to_budget_reports.values()
    ]


def _get_unnamed_heads(
    side: Optional[BudgetSide],
    budget_reports: list[BudgetReport],
    head_debates: list[BudgetReport],
    sprs_report_id_to_report: dict[str, Report],
    sprs_report_id_to_lines: dict[str, list[BudgetLine]],
) -> list[BudgetUnnamedHeadsData]:
    # NOTE: only a debate in the same list names a head, so Head 13 of the June 1963 estimates is voted without debate although the Development Estimates debated their own Head 13
    debated_head_codes = {
        budget_report.head_code
        for budget_report in head_debates
        if budget_report.head_code is not None
    }
    unnamed_heads = []
    for budget_report in budget_reports:
        heads_printed = _get_heads_printed_without_a_debate(
            sprs_report_id_to_lines.get(budget_report.sprs_report_id, []),
            debated_head_codes,
            side,
        )
        if not heads_printed:
            continue
        unnamed_heads.append(
            BudgetUnnamedHeadsData(
                report_slug=get_report_slug(budget_report.sprs_report_id),
                heads_printed=heads_printed,
                sitting_date=sprs_report_id_to_report[
                    budget_report.sprs_report_id
                ].sitting_date.date(),
            )
        )
    return unnamed_heads


def _get_head_debate_report_id_to_side(
    budget_reports: list[BudgetReport],
    sprs_report_id_to_lines: dict[str, list[BudgetLine]],
    head_code_to_sides: dict[str, set[BudgetSide]],
    is_split_by_date: bool,
) -> dict[str, BudgetSide]:
    # NOTE: a year split by date repeats head numbers across its two lists, so there a debate's own lines decide its side, not its number
    return {
        budget_report.sprs_report_id: _get_head_debate_side(
            None if is_split_by_date else budget_report.head_code,
            sprs_report_id_to_lines.get(budget_report.sprs_report_id, []),
            head_code_to_sides,
        )
        for budget_report in budget_reports
        if budget_report.kind == BudgetReportKind.HEAD_DEBATE
    }


def _get_head_section(
    side: Optional[BudgetSide],
    budget_reports: list[BudgetReport],
    sprs_report_id_to_report: dict[str, Report],
    sprs_report_id_to_lines: dict[str, list[BudgetLine]],
    sprs_report_id_to_side: dict[str, BudgetSide],
) -> BudgetHeadSectionData:
    head_debates = [
        budget_report
        for budget_report in budget_reports
        if budget_report.kind == BudgetReportKind.HEAD_DEBATE
        and (
            side is None or side == sprs_report_id_to_side[budget_report.sprs_report_id]
        )
    ]
    return BudgetHeadSectionData(
        side=side,
        heads=_get_heads(
            head_debates, sprs_report_id_to_report, sprs_report_id_to_lines
        ),
        unnamed=_get_unnamed_heads(
            side,
            budget_reports,
            head_debates,
            sprs_report_id_to_report,
            sprs_report_id_to_lines,
        ),
    )


def _get_head_sections(
    budget_reports: list[BudgetReport],
    sprs_report_id_to_report: dict[str, Report],
    sprs_report_id_to_lines: dict[str, list[BudgetLine]],
) -> list[BudgetHeadSectionData]:
    head_code_to_sides = _get_head_code_to_sides(
        [
            line
            for budget_report in budget_reports
            for line in sprs_report_id_to_lines.get(budget_report.sprs_report_id, [])
            if line.kind != BudgetLineKind.TOTAL
        ]
    )
    early_report_ids = _get_report_ids_of_head_debates_before_the_statement(
        budget_reports, sprs_report_id_to_report
    )
    # NOTE: Development Estimates voted before the year's Budget speech are a list of their own, as in 1963, where they were voted in December 1961 and January 1962 and repeat head numbers of the June estimates
    is_split_by_date = any(
        _get_head_debate_side(
            None, sprs_report_id_to_lines.get(sprs_report_id, []), head_code_to_sides
        )
        == BudgetSide.DEVELOPMENT
        for sprs_report_id in early_report_ids
    )
    sprs_report_id_to_side = _get_head_debate_report_id_to_side(
        budget_reports, sprs_report_id_to_lines, head_code_to_sides, is_split_by_date
    )
    if is_split_by_date:
        # NOTE: an early debate with no line is a Development debate by its date, as that on Civil Aviation on 19 December 1961, when the estimates were withdrawn before its head was voted
        sprs_report_id_to_side.update(
            dict.fromkeys(
                early_report_ids - sprs_report_id_to_lines.keys(),
                BudgetSide.DEVELOPMENT,
            )
        )
    is_listed_apart = is_split_by_date or _is_numbered_apart(head_code_to_sides)
    sides = _SECTION_SIDES if is_listed_apart else (None,)
    head_sections = [
        _get_head_section(
            side,
            budget_reports,
            sprs_report_id_to_report,
            sprs_report_id_to_lines,
            sprs_report_id_to_side,
        )
        for side in sides
    ]
    return [
        head_section
        for head_section in head_sections
        if head_section.heads or head_section.unnamed
    ]


def _get_statements(
    budget_reports: list[BudgetReport],
    sprs_report_id_to_report: dict[str, Report],
) -> list[BudgetStatementData]:
    statements = []
    for kind in _STATEMENT_KINDS:
        title_to_debates: dict[str, list[BudgetDebateData]] = {}
        for budget_report in budget_reports:
            if budget_report.kind != kind:
                continue
            report = sprs_report_id_to_report[budget_report.sprs_report_id]
            title_to_debates.setdefault(report.title, []).append(_get_debate(report))
        statements.extend(
            BudgetStatementData(title=title, reports=debates)
            for title, debates in title_to_debates.items()
        )
    return statements


def _get_vote_on_account(
    budget_reports: list[BudgetReport],
    sprs_report_id_to_report: dict[str, Report],
) -> Optional[BudgetVoteOnAccountData]:
    if not budget_reports:
        return None
    return BudgetVoteOnAccountData(
        reports=[
            _get_debate(sprs_report_id_to_report[budget_report.sprs_report_id])
            for budget_report in budget_reports
        ]
    )


def _is_preferred_total_print(line: BudgetLine, kept_line: BudgetLine) -> bool:
    if (line.flag is None) != (kept_line.flag is None):
        return line.flag is None
    return line.paper_printed is not None and kept_line.paper_printed is None


# NOTE: the record prints a total when the question is put and again as the resolution, so one is kept for each side and wording: an unflagged print first, then one with a paper number, then the first in the record's order
def _get_totals(
    budget_reports: list[BudgetReport],
    sprs_report_id_to_lines: dict[str, list[BudgetLine]],
) -> list[BudgetTotalData]:
    side_and_wording_to_line: dict[tuple[BudgetSide, Optional[str]], BudgetLine] = {}
    for budget_report in budget_reports:
        for line in sprs_report_id_to_lines.get(budget_report.sprs_report_id, []):
            if line.kind != BudgetLineKind.TOTAL:
                continue
            side_and_wording = (_get_line_side(line), line.wording_printed)
            kept_line = side_and_wording_to_line.get(side_and_wording)
            if kept_line is None or _is_preferred_total_print(line, kept_line):
                side_and_wording_to_line[side_and_wording] = line
    return [
        BudgetTotalData(
            side=line.side,
            amount_printed=line.amount_printed,
            paper_printed=line.paper_printed,
            report_slug=get_report_slug(line.sprs_report_id),
            wording_printed=line.wording_printed,
        )
        for line in side_and_wording_to_line.values()
        if line.amount_printed is not None
    ]


# NOTE: a line's period comes first. A report's is read where no line prints one, as in 2006, whose totals are missing
def _get_period_printed(
    budget_reports: list[BudgetReport],
    sprs_report_id_to_lines: dict[str, list[BudgetLine]],
) -> Optional[str]:
    periods_printed_by_lines = [
        line.period_printed
        for budget_report in budget_reports
        for line in sprs_report_id_to_lines.get(budget_report.sprs_report_id, [])
        if line.period_printed is not None
    ]
    periods_printed_by_reports = [
        budget_report.period_printed
        for budget_report in budget_reports
        if budget_report.period_printed is not None
    ]
    return next(iter(periods_printed_by_lines + periods_printed_by_reports), None)


def _get_supply_bill_report_ids(budget_reports: list[BudgetReport]) -> list[str]:
    return [
        budget_report.sprs_report_id
        for budget_report in budget_reports
        if budget_report.kind == BudgetReportKind.SUPPLY_BILL
    ]


def _get_supply_bill(
    budget_reports: list[BudgetReport],
    sprs_report_id_to_report: dict[str, Report],
    excluded_report_ids: list[int],
    session: Session,
) -> list[BudgetSupplyBillData]:
    sprs_report_ids = _get_supply_bill_report_ids(budget_reports)
    stage_lines = CRUDBillStageLine(
        session
    ).get_all_by_sprs_report_ids_excluding_report_ids(
        sprs_report_ids, excluded_report_ids
    )
    return [
        BudgetSupplyBillData(
            report_slug=get_report_slug(sprs_report_id),
            title=sprs_report_id_to_report[sprs_report_id].title,
            stages=list(
                dict.fromkeys(
                    stage_line.stage
                    for stage_line in stage_lines
                    if stage_line.sprs_report_id == sprs_report_id
                )
            ),
            sitting_date=sprs_report_id_to_report[sprs_report_id].sitting_date.date(),
        )
        for sprs_report_id in sprs_report_ids
    ]


# NOTE: the Budgets of 1956 to 1959 have no statement report, because the speech moved the Supply Bill's second reading, which was agreed to at a later sitting
def _get_statement_in_bill_reading(
    statements: list[BudgetStatementData],
    supply_bill: list[BudgetSupplyBillData],
    budget_reports: list[BudgetReport],
    session: Session,
) -> Optional[BudgetDebateData]:
    if statements:
        return None
    moving_report_ids = CRUDReport(
        session
    ).get_all_report_ids_by_report_ids_with_content_matching(
        _get_supply_bill_report_ids(budget_reports), _SECOND_READING_MOTION_PATTERN
    )
    moving_report_slugs = {
        get_report_slug(sprs_report_id) for sprs_report_id in moving_report_ids
    }
    return next(
        (
            BudgetDebateData(
                report_slug=reading.report_slug, sitting_date=reading.sitting_date
            )
            for reading in supply_bill
            if reading.report_slug in moving_report_slugs
            and reading.stages
            and BillStage.SECOND_READING_AGREED not in reading.stages
        ),
        None,
    )


def _get_sprs_report_id_to_report(
    budget_reports: list[BudgetReport], session: Session
) -> dict[str, Report]:
    return {
        report.report_id: report
        for report in CRUDReport(session).get_all_by_report_ids(
            [budget_report.sprs_report_id for budget_report in budget_reports]
        )
    }


def _get_sprs_report_id_to_lines(
    budget_reports: list[BudgetReport],
    excluded_report_ids: list[int],
    session: Session,
) -> dict[str, list[BudgetLine]]:
    sprs_report_id_to_lines: dict[str, list[BudgetLine]] = {}
    for line in CRUDBudgetLine(session).get_all_by_sprs_report_ids_excluding_report_ids(
        [budget_report.sprs_report_id for budget_report in budget_reports],
        excluded_report_ids,
    ):
        sprs_report_id_to_lines.setdefault(line.sprs_report_id, []).append(line)
    return sprs_report_id_to_lines


def _get_speaker_key(
    speaker_id: Optional[int],
    speaker_label: str,
    membership_id_to_person: dict[int, Person],
) -> Union[int, str]:
    person = membership_id_to_person.get(speaker_id) if speaker_id is not None else None
    if person is None:
        return speaker_label
    return person.id


# NOTE: the speeches come ordered by their place in the report
def _get_report_paragraphs(
    report_id: int,
    speeches: list[Speech],
    membership_id_to_person: dict[int, Person],
) -> list[BudgetHeadParagraph]:
    return [
        BudgetHeadParagraph(
            report_id=report_id,
            ordinal=speech.ordinal,
            kind=speech.kind,
            speaker_label=speech.speaker or "",
            speaker_key=_get_speaker_key(
                speech.speaker_id, speech.speaker or "", membership_id_to_person
            ),
            transcript=speech.transcript,
        )
        for speech in speeches
        if speech.report_id == report_id
    ]


# NOTE: the head's own reports first, then those of other heads that may run on into it, so a subject held twice links to the head's own report
def _get_head_source_reports(
    head_code: str,
    head_debates: list[BudgetReport],
    sprs_report_id_to_report: dict[str, Report],
    session: Session,
) -> list[BudgetReport]:
    other_head_debates = [
        budget_report
        for budget_report in head_debates
        if budget_report.head_code != head_code
    ]
    report_ids = CRUDSpeech(
        session
    ).get_all_report_ids_by_report_ids_with_short_transcript_matching(
        [
            sprs_report_id_to_report[budget_report.sprs_report_id].id
            for budget_report in other_head_debates
        ],
        MAX_HEAD_ROW_LENGTH,
        _HEAD_ROW_PATTERN_TEMPLATE.format(head_code=head_code),
    )
    return [
        budget_report
        for budget_report in head_debates
        if budget_report.head_code == head_code
    ] + [
        budget_report
        for budget_report in other_head_debates
        if sprs_report_id_to_report[budget_report.sprs_report_id].id in report_ids
    ]


# NOTE: a speaker the archive links to no person is keyed by the printed label, which is shown with no link
def _get_head_speaker(
    speaker_key: Union[int, str], person_id_to_person: dict[int, Person]
) -> BudgetHeadSpeakerData:
    if isinstance(speaker_key, str):
        return BudgetHeadSpeakerData(person_id=None, person_slug="", name=speaker_key)
    person = person_id_to_person[speaker_key]
    return BudgetHeadSpeakerData(
        person_id=person.id,
        person_slug=get_person_slug(person.canonical_name),
        name=person.canonical_name,
    )


def _get_subject_data(
    subject: BudgetSubject, report_id_to_report_slug: dict[int, str]
) -> BudgetSubjectData:
    return BudgetSubjectData(
        title=subject.title,
        report_slug=report_id_to_report_slug[subject.heading.report_id],
        speech_ordinal=subject.heading.ordinal,
        anchor=get_speech_anchor(subject.heading.transcript),
    )


# NOTE: the record prints a side's figure more than once, so each printed amount is listed once for a side. Lines of a list that does not hold the head are left out, so in 1963 a figure cannot cross from one list's Head 13 to the other's
def _get_votes(
    head_code: str,
    list_sides: set[BudgetSide],
    budget_reports: list[BudgetReport],
    sprs_report_id_to_lines: dict[str, list[BudgetLine]],
) -> list[BudgetVoteData]:
    side_and_amount_to_line: dict[tuple[Optional[BudgetSide], str], BudgetLine] = {}
    for budget_report in budget_reports:
        for line in sprs_report_id_to_lines.get(budget_report.sprs_report_id, []):
            if (
                line.head_code != head_code
                or line.amount_printed is None
                or _get_line_side(line) not in list_sides
            ):
                continue
            side_and_amount_to_line.setdefault((line.side, line.amount_printed), line)
    return [
        BudgetVoteData(
            side=line.side,
            amount_printed=amount_printed,
            head_printed=line.head_printed
            if line.flag == BudgetLineFlag.WRONG_HEAD
            or line.flag == BudgetLineFlag.HEAD_NUMBER_MISPRINTED
            else None,
            is_figure_misprinted=line.flag == BudgetLineFlag.FIGURE_MISPRINTED,
        )
        for (_, amount_printed), line in side_and_amount_to_line.items()
    ]


def get_all_budgets(session: Session) -> GetAllBudgetsResponse:
    financial_years = CRUDBudgetReport(
        session
    ).get_all_financial_years_excluding_report_ids(get_taken_down_report_ids(session))
    return GetAllBudgetsResponse(financial_years=financial_years[::-1])


def get_budget(financial_year: int, session: Session) -> GetBudgetResponse:
    excluded_report_ids = get_taken_down_report_ids(session)
    budget_reports = CRUDBudgetReport(
        session
    ).get_all_by_financial_year_excluding_report_ids(
        financial_year, excluded_report_ids
    )
    if not budget_reports:
        raise BudgetNotFoundException

    sprs_report_id_to_report = _get_sprs_report_id_to_report(budget_reports, session)
    sprs_report_id_to_lines = _get_sprs_report_id_to_lines(
        budget_reports, excluded_report_ids, session
    )
    neighbouring_financial_years = CRUDBudgetReport(
        session
    ).get_all_financial_years_by_financial_years_excluding_report_ids(
        [financial_year - 1, financial_year + 1], excluded_report_ids
    )

    on_account_budget_reports = [
        budget_report for budget_report in budget_reports if budget_report.is_on_account
    ]
    # NOTE: head numbers changed between a vote on account and its year, so its reports are one row
    off_account_budget_reports = [
        budget_report
        for budget_report in budget_reports
        if not budget_report.is_on_account
    ]

    statements = _get_statements(off_account_budget_reports, sprs_report_id_to_report)
    supply_bill = _get_supply_bill(
        budget_reports, sprs_report_id_to_report, excluded_report_ids, session
    )

    return GetBudgetResponse(
        financial_year=financial_year,
        period_printed=_get_period_printed(budget_reports, sprs_report_id_to_lines),
        first_sitting_date=sprs_report_id_to_report[
            budget_reports[0].sprs_report_id
        ].sitting_date.date(),
        previous_financial_year=financial_year - 1
        if financial_year - 1 in neighbouring_financial_years
        else None,
        next_financial_year=financial_year + 1
        if financial_year + 1 in neighbouring_financial_years
        else None,
        statements=statements,
        vote_on_account=_get_vote_on_account(
            on_account_budget_reports, sprs_report_id_to_report
        ),
        head_sections=_get_head_sections(
            off_account_budget_reports,
            sprs_report_id_to_report,
            sprs_report_id_to_lines,
        ),
        totals=_get_totals(budget_reports, sprs_report_id_to_lines),
        supply_bill=supply_bill,
        statement_in_bill_reading=_get_statement_in_bill_reading(
            statements, supply_bill, budget_reports, session
        ),
    )


def get_budget_head(
    financial_year: int, head_code: str, session: Session
) -> GetBudgetHeadResponse:
    excluded_report_ids = get_taken_down_report_ids(session)
    # NOTE: head numbers changed between a vote on account and its year, so a head's page leaves its reports and figures out
    budget_reports = [
        budget_report
        for budget_report in CRUDBudgetReport(
            session
        ).get_all_by_financial_year_excluding_report_ids(
            financial_year, excluded_report_ids
        )
        if not budget_report.is_on_account
    ]
    sprs_report_id_to_report = _get_sprs_report_id_to_report(budget_reports, session)
    sprs_report_id_to_lines = _get_sprs_report_id_to_lines(
        budget_reports, excluded_report_ids, session
    )
    stored_head_code = head_code.upper()
    # NOTE: the page is the year page's rows for this number, so the two cannot disagree. A year in two lists can hold a row in each
    list_sides: set[BudgetSide] = set()
    heads: list[BudgetHeadData] = []
    for head_section in _get_head_sections(
        budget_reports, sprs_report_id_to_report, sprs_report_id_to_lines
    ):
        for head in head_section.heads:
            if head.head_code != stored_head_code:
                continue
            heads.append(head)
            list_sides.update(
                _SECTION_SIDES if head_section.side is None else (head_section.side,)
            )
    if not heads:
        raise BudgetNotFoundException

    head_debates = [
        budget_report
        for budget_report in budget_reports
        if budget_report.kind == BudgetReportKind.HEAD_DEBATE
    ]
    source_reports = _get_head_source_reports(
        stored_head_code, head_debates, sprs_report_id_to_report, session
    )
    report_id_to_head_code = {
        sprs_report_id_to_report[
            budget_report.sprs_report_id
        ].id: budget_report.head_code
        for budget_report in source_reports
    }
    speeches = CRUDSpeech(session).get_all_by_report_ids(list(report_id_to_head_code))
    membership_id_to_person = get_membership_id_to_person(
        list(
            {speech.speaker_id for speech in speeches if speech.speaker_id is not None}
        ),
        session,
    )
    person_id_to_person = {
        person.id: person for person in membership_id_to_person.values()
    }
    # NOTE: a head whose reports are all taken down still counts here, so another report's rows about it are left out, not read as that report's own head
    head_codes = {
        budget_report.head_code
        for budget_report in CRUDBudgetReport(
            session
        ).get_all_by_financial_year_excluding_report_ids(financial_year, [])
        if budget_report.kind == BudgetReportKind.HEAD_DEBATE
        and not budget_report.is_on_account
        and budget_report.head_code is not None
    }
    # NOTE: the reports come in the record's order, the head's own first
    paragraphs = [
        paragraph
        for report_id, report_head_code in report_id_to_head_code.items()
        for paragraph in get_paragraphs_of_head(
            stored_head_code,
            report_head_code,
            head_codes,
            _get_report_paragraphs(report_id, speeches, membership_id_to_person),
        )
    ]
    speaker_key_to_office_printed = get_speaker_key_to_office_printed(paragraphs)
    speaker_key_to_subjects = get_speaker_key_to_subjects(
        financial_year, paragraphs, set(speaker_key_to_office_printed)
    )
    report_id_to_report_slug = {
        sprs_report_id_to_report[budget_report.sprs_report_id].id: get_report_slug(
            budget_report.sprs_report_id
        )
        for budget_report in source_reports
    }
    report_id_to_place = {
        sprs_report_id_to_report[budget_report.sprs_report_id].id: place
        for place, budget_report in enumerate(budget_reports)
    }
    # NOTE: a page with no subjects lists who spoke instead, in the record's order, where another head's report can come before this head's own
    member_speaker_keys = (
        []
        if speaker_key_to_subjects
        else get_member_speaker_keys(
            sorted(
                paragraphs,
                key=lambda paragraph: report_id_to_place[paragraph.report_id],
            ),
            set(speaker_key_to_office_printed),
        )
    )

    return GetBudgetHeadResponse(
        financial_year=financial_year,
        head_code=stored_head_code,
        head_printed=next(
            (head.head_printed for head in heads if head.head_printed is not None),
            stored_head_code,
        ),
        body_printed=next(
            (head.body_printed for head in heads if head.body_printed is not None),
            None,
        ),
        ministries=[
            BudgetHeadMinistryData(slug=ministry_page.slug, name=ministry_page.name)
            for ministry_page in get_ministry_pages_by_budget_reports(
                [
                    budget_report
                    for budget_report in head_debates
                    if budget_report.head_code == stored_head_code
                ],
                sprs_report_id_to_report,
                session,
            )
        ],
        debates=[
            _get_debate(sprs_report_id_to_report[budget_report.sprs_report_id])
            for budget_report in source_reports
            if budget_report.head_code == stored_head_code
        ],
        subject_raisers=[
            BudgetSubjectRaiserData(
                **_get_head_speaker(speaker_key, person_id_to_person).model_dump(),
                subjects=[
                    _get_subject_data(subject, report_id_to_report_slug)
                    for subject in subjects
                ],
            )
            for speaker_key, subjects in speaker_key_to_subjects.items()
        ],
        office_holders=[
            BudgetOfficeHolderData(
                **_get_head_speaker(speaker_key, person_id_to_person).model_dump(),
                office_printed=office_printed,
            )
            for speaker_key, office_printed in speaker_key_to_office_printed.items()
        ],
        members=[
            _get_head_speaker(speaker_key, person_id_to_person)
            for speaker_key in member_speaker_keys
        ],
        votes=_get_votes(
            stored_head_code, list_sides, budget_reports, sprs_report_id_to_lines
        ),
    )
