import re
from typing import Optional

from sqlmodel import Session

from crud.act import CRUDAct
from crud.act_history_entry import CRUDActHistoryEntry
from crud.acts_supplement_entry import CRUDActsSupplementEntry
from crud.bill import CRUDBill
from crud.bill_stage_line import CRUDBillStageLine
from crud.repealed_act_entry import CRUDRepealedActEntry
from database.act import Act
from database.act_history_entry import ActHistoryEntry
from database.acts_supplement_entry import ActsSupplementEntry
from database.bill_stage_line import BillStageLine
from database.report import Report
from enums import ActHistoryEntryKind
from middleware.bill import (
    VisibleBill,
    get_bill_id_to_visible_bill,
    get_sprs_report_id_to_bill_id,
)
from middleware.repealed_act import (
    RepealedAct,
    get_sso_code_to_repealed_act,
    get_validated_repealed_act,
)
from middleware.select_committee_report import get_bill_id_to_select_committee_reports
from middleware.takedown import get_taken_down_report_ids
from schemas.act import (
    ActEntryBillData,
    ActEntryData,
    ActEntryLinkedBillData,
    ActEntryReportData,
    ActSummaryData,
    GetActResponse,
    GetAllActsResponse,
)
from schemas.select_committee_report import SelectCommitteeReportData
from utils.act_url import (
    get_act_sso_url,
    get_repealed_act_repeal_date,
    get_repealed_act_sso_url,
)
from utils.repeal_status import get_repeal_status
from utils.report_slug import get_report_slug

_TITLE_SORT_SKIPPED_CHARACTERS = re.compile(r"[^0-9a-z]")
_AMENDMENT_TITLE_PATTERN = re.compile(r"\bamendment\b", re.IGNORECASE)
_ORDINANCE_LAW_NUMBER_START = "Ordinance"
_FOUNDING_ENTRY_ORDINAL = 1


def _get_act_summary_data(
    act: Act, repealed_act_entry_id_to_repeal_status: dict[int, str]
) -> ActSummaryData:
    if act.repealed_act_entry_id is None:
        return ActSummaryData(
            sso_code=act.sso_code, title=act.title, repeal_status=None
        )
    return ActSummaryData(
        sso_code=act.sso_code,
        title=act.title,
        repeal_status=repealed_act_entry_id_to_repeal_status[act.repealed_act_entry_id],
    )


# NOTE: the order Postgres gave act.title under en_US, by letters and digits with case and punctuation aside, then by the whole title, kept now that the list also holds Acts that are not rows of act
def _get_act_summary_sort_key(act_summary: ActSummaryData) -> tuple[str, str, str]:
    return (
        _TITLE_SORT_SKIPPED_CHARACTERS.sub("", act_summary.title.lower()),
        act_summary.title,
        act_summary.sso_code,
    )


def get_all_acts(session: Session) -> GetAllActsResponse:
    acts = CRUDAct(session).get_all()
    repealed_act_entry_id_to_repeal_status = {
        repealed_act_entry.id: get_repeal_status(repealed_act_entry.printed_title)
        for repealed_act_entry in CRUDRepealedActEntry(session).get_by_ids(
            [
                act.repealed_act_entry_id
                for act in acts
                if act.repealed_act_entry_id is not None
            ]
        )
    }
    act_summaries = [
        *[
            _get_act_summary_data(act, repealed_act_entry_id_to_repeal_status)
            for act in acts
        ],
        *[
            ActSummaryData(
                sso_code=repealed_act.sso_code,
                title=repealed_act.title,
                repeal_status=repealed_act.repeal_status,
            )
            for repealed_act in get_sso_code_to_repealed_act(session).values()
        ],
    ]
    return GetAllActsResponse(acts=sorted(act_summaries, key=_get_act_summary_sort_key))


def _get_act_entry_report_sort_key(
    act_entry_report: ActEntryReportData,
) -> tuple[str, str, str]:
    return (
        act_entry_report.sitting_date.isoformat(),
        act_entry_report.report_type,
        act_entry_report.report_slug,
    )


def _get_act_entry_report_data(
    report: Report, stage_lines: list[BillStageLine]
) -> ActEntryReportData:
    return ActEntryReportData(
        report_slug=get_report_slug(report.report_id),
        title=report.title,
        subtitle=report.subtitle or "",
        report_type=report.report_type,
        sitting_date=report.sitting_date.date(),
        stages=list(dict.fromkeys(stage_line.stage for stage_line in stage_lines)),
    )


def _get_bill_ids(
    act_bill_id: Optional[int], entries: list[ActHistoryEntry]
) -> list[int]:
    return sorted(
        {
            bill_id
            for bill_id in [act_bill_id, *[entry.bill_id for entry in entries]]
            if bill_id is not None
        }
    )


def _get_bill_data_without_lapsed_bills(
    visible_bill: VisibleBill,
    sprs_report_id_to_stage_lines: dict[str, list[BillStageLine]],
    select_committee_reports: list[SelectCommitteeReportData],
) -> ActEntryLinkedBillData:
    return ActEntryLinkedBillData(
        bill_key=visible_bill.bill_key,
        title=visible_bill.bill.title,
        first_sitting_date=visible_bill.bill.first_sitting_date.date(),
        last_sitting_date=visible_bill.bill.last_sitting_date.date(),
        is_passed=visible_bill.bill.is_passed,
        bill_text_url=visible_bill.bill.bill_text_url,
        act_count=visible_bill.act_count,
        reports=sorted(
            [
                _get_act_entry_report_data(
                    report, sprs_report_id_to_stage_lines.get(report.report_id, [])
                )
                for report in visible_bill.reports
            ],
            key=_get_act_entry_report_sort_key,
        ),
        select_committee_reports=select_committee_reports,
    )


# NOTE: a Bill that lapsed travels with the Bill that passed in its place (bill.passed_bill_id), so every page that shows the passed Bill shows it too. Both are read in the same few queries, and a lapsed Bill whose reports are all taken down is left out like any other Bill.
def _get_bill_id_to_bill_data(
    bill_ids: list[int], session: Session
) -> dict[int, ActEntryBillData]:
    taken_down_report_ids = get_taken_down_report_ids(session)
    lapsed_bills = CRUDBill(session).get_all_by_passed_bill_ids(bill_ids)
    bill_id_to_visible_bill = get_bill_id_to_visible_bill(
        sorted({*bill_ids, *[lapsed_bill.id for lapsed_bill in lapsed_bills]}),
        taken_down_report_ids,
        session,
    )
    bill_id_to_select_committee_reports = get_bill_id_to_select_committee_reports(
        sorted(bill_id_to_visible_bill), session
    )
    sprs_report_ids = sorted(get_sprs_report_id_to_bill_id(bill_id_to_visible_bill))
    sprs_report_id_to_stage_lines: dict[str, list[BillStageLine]] = {}
    for stage_line in CRUDBillStageLine(
        session
    ).get_all_by_sprs_report_ids_excluding_report_ids(
        sprs_report_ids, taken_down_report_ids
    ):
        sprs_report_id_to_stage_lines.setdefault(stage_line.sprs_report_id, []).append(
            stage_line
        )
    passed_bill_id_to_lapsed_bill_datas: dict[int, list[ActEntryLinkedBillData]] = {}
    for lapsed_bill in lapsed_bills:
        lapsed_visible_bill = bill_id_to_visible_bill.get(lapsed_bill.id)
        if lapsed_visible_bill is None or lapsed_bill.passed_bill_id is None:
            continue
        passed_bill_id_to_lapsed_bill_datas.setdefault(
            lapsed_bill.passed_bill_id, []
        ).append(
            _get_bill_data_without_lapsed_bills(
                lapsed_visible_bill,
                sprs_report_id_to_stage_lines,
                bill_id_to_select_committee_reports.get(lapsed_bill.id, []),
            )
        )
    return {
        bill_id: ActEntryBillData(
            **dict(
                _get_bill_data_without_lapsed_bills(
                    visible_bill,
                    sprs_report_id_to_stage_lines,
                    bill_id_to_select_committee_reports.get(bill_id, []),
                )
            ),
            lapsed_bills=passed_bill_id_to_lapsed_bill_datas.get(bill_id, []),
        )
        for bill_id, visible_bill in bill_id_to_visible_bill.items()
        if bill_id in bill_ids
    }


def _get_linked_bill_data(
    bill_id: Optional[int], bill_id_to_bill_data: dict[int, ActEntryBillData]
) -> Optional[ActEntryBillData]:
    if bill_id is None:
        return None
    return bill_id_to_bill_data.get(bill_id)


def _get_repealed_act_bill_sort_key(bill_data: ActEntryBillData) -> tuple[int, str]:
    return (-bill_data.last_sitting_date.toordinal(), bill_data.bill_key)


def _get_founding_bill_id(
    bill_id_to_bill_data: dict[int, ActEntryBillData],
) -> Optional[int]:
    founding_bill_ids = [
        bill_id
        for bill_id, bill_data in bill_id_to_bill_data.items()
        if _AMENDMENT_TITLE_PATTERN.search(bill_data.title) is None
    ]
    if len(founding_bill_ids) != 1:
        return None
    return founding_bill_ids[0]


def _get_act_entry_data(
    entry: ActHistoryEntry, ordinal: int, bill_data: Optional[ActEntryBillData]
) -> ActEntryData:
    return ActEntryData(
        ordinal=ordinal,
        kind=entry.kind,
        printed_title=entry.printed_title,
        printed_law_number=entry.printed_law_number,
        printed_bill_number=entry.printed_bill_number,
        first_reading_date=entry.first_reading_date,
        second_reading_date=entry.second_reading_date,
        third_reading_date=entry.third_reading_date,
        commencement_date=entry.commencement_date,
        bill_link_source=entry.bill_link_source if bill_data is not None else None,
        bill=bill_data,
    )


def _get_bill_id_to_acts_supplement_entry(
    bill_ids: list[int], session: Session
) -> dict[int, ActsSupplementEntry]:
    bill_id_to_act_number = {
        bill.id: bill.act_number
        for bill in CRUDBill(session).get_by_ids(bill_ids)
        if bill.act_number is not None
    }
    act_number_to_entry = {
        entry.act_number: entry
        for entry in CRUDActsSupplementEntry(session).get_all_dated_by_act_numbers(
            sorted(set(bill_id_to_act_number.values()))
        )
    }
    return {
        bill_id: act_number_to_entry[act_number]
        for bill_id, act_number in bill_id_to_act_number.items()
        if act_number in act_number_to_entry
    }


def _get_acts_supplement_entry_data(
    entry: ActsSupplementEntry, ordinal: int, bill_data: ActEntryBillData
) -> ActEntryData:
    return ActEntryData(
        ordinal=ordinal,
        kind=ActHistoryEntryKind.ACT,
        printed_title=entry.printed_title,
        printed_law_number=entry.printed_number,
        printed_bill_number=None,
        first_reading_date=None,
        second_reading_date=None,
        third_reading_date=None,
        commencement_date=entry.commencement_date,
        bill_link_source=None,
        bill=bill_data,
    )


# NOTE: the entry of an Act off the statute book for the Act itself has the start date the scraper stores for the Act and the Bill that made it, the only linked Bill whose title does not say Amendment. An Act with no such date takes the one its Bill's Acts Supplement page prints.
def _get_founding_entries(
    repealed_act: RepealedAct,
    bill_id_to_bill_data: dict[int, ActEntryBillData],
    bill_id_to_acts_supplement_entry: dict[int, ActsSupplementEntry],
) -> list[ActEntryData]:
    founding_bill_id = _get_founding_bill_id(bill_id_to_bill_data)
    if (
        repealed_act.commencement_date is None
        or repealed_act.commencement_law_number is None
    ):
        if (
            founding_bill_id is None
            or founding_bill_id not in bill_id_to_acts_supplement_entry
        ):
            return []
        return [
            _get_acts_supplement_entry_data(
                bill_id_to_acts_supplement_entry[founding_bill_id],
                _FOUNDING_ENTRY_ORDINAL,
                bill_id_to_bill_data[founding_bill_id],
            )
        ]
    is_ordinance = repealed_act.commencement_law_number.startswith(
        _ORDINANCE_LAW_NUMBER_START
    )
    return [
        ActEntryData(
            ordinal=_FOUNDING_ENTRY_ORDINAL,
            kind=(
                ActHistoryEntryKind.ORDINANCE
                if is_ordinance
                else ActHistoryEntryKind.ACT
            ),
            printed_title=repealed_act.title,
            printed_law_number=repealed_act.commencement_law_number,
            printed_bill_number=None,
            first_reading_date=None,
            second_reading_date=None,
            third_reading_date=None,
            commencement_date=repealed_act.commencement_date,
            bill_link_source=None,
            bill=_get_linked_bill_data(founding_bill_id, bill_id_to_bill_data),
        )
    ]


def _get_bill_id_to_first_history_entry(
    bill_ids: list[int], session: Session
) -> dict[int, ActHistoryEntry]:
    bill_id_to_entry: dict[int, ActHistoryEntry] = {}
    for entry in CRUDActHistoryEntry(session).get_all_dated_by_bill_ids(bill_ids):
        if entry.bill_id is not None:
            bill_id_to_entry.setdefault(entry.bill_id, entry)
    return bill_id_to_entry


# NOTE: SSO keeps no Legislative History for an Act off the statute book, but the history of a current Act, often the one that replaced it, can list the laws that amended it, with their start dates. A law two histories list, or that has two dates, takes its first date. A law no history dates takes the date the scraper stores from the law's own Acts Supplement page.
def _get_amending_entries(
    bill_id_to_bill_data: dict[int, ActEntryBillData],
    bill_id_to_acts_supplement_entry: dict[int, ActsSupplementEntry],
    session: Session,
) -> list[ActEntryData]:
    amending_bill_ids = sorted(
        bill_id
        for bill_id, bill_data in bill_id_to_bill_data.items()
        if _AMENDMENT_TITLE_PATTERN.search(bill_data.title) is not None
    )
    bill_id_to_history_entry = _get_bill_id_to_first_history_entry(
        amending_bill_ids, session
    )
    acts_supplement_bill_ids = [
        bill_id
        for bill_id in amending_bill_ids
        if bill_id not in bill_id_to_history_entry
        and bill_id in bill_id_to_acts_supplement_entry
    ]
    first_ordinal = _FOUNDING_ENTRY_ORDINAL + 1
    return [
        *[
            _get_act_entry_data(entry, ordinal, bill_id_to_bill_data[bill_id])
            for ordinal, (bill_id, entry) in enumerate(
                bill_id_to_history_entry.items(), start=first_ordinal
            )
        ],
        *[
            _get_acts_supplement_entry_data(
                bill_id_to_acts_supplement_entry[bill_id],
                ordinal,
                bill_id_to_bill_data[bill_id],
            )
            for ordinal, bill_id in enumerate(
                acts_supplement_bill_ids,
                start=first_ordinal + len(bill_id_to_history_entry),
            )
        ],
    ]


def _get_repealed_act(repealed_act: RepealedAct, session: Session) -> GetActResponse:
    bill_id_to_bill_data = _get_bill_id_to_bill_data(repealed_act.bill_ids, session)
    bill_datas = sorted(
        bill_id_to_bill_data.values(), key=_get_repealed_act_bill_sort_key
    )
    bill_id_to_acts_supplement_entry = _get_bill_id_to_acts_supplement_entry(
        sorted(bill_id_to_bill_data), session
    )
    entries = [
        *_get_founding_entries(
            repealed_act, bill_id_to_bill_data, bill_id_to_acts_supplement_entry
        ),
        *_get_amending_entries(
            bill_id_to_bill_data, bill_id_to_acts_supplement_entry, session
        ),
    ]
    entry_bills = [entry.bill for entry in entries]
    return GetActResponse(
        sso_code=repealed_act.sso_code,
        title=repealed_act.title,
        sso_url=repealed_act.sso_url,
        repeal_status=repealed_act.repeal_status,
        repeal_date=repealed_act.repeal_date,
        entries=entries,
        bill=None,
        bills=[bill_data for bill_data in bill_datas if bill_data not in entry_bills],
    )


def get_act(sso_code: str, session: Session) -> GetActResponse:
    act = CRUDAct(session).get_by_sso_code(sso_code)
    if act is None:
        return _get_repealed_act(get_validated_repealed_act(sso_code, session), session)
    entries = CRUDActHistoryEntry(session).get_all_by_act_id(act.id)
    bill_id_to_bill_data = _get_bill_id_to_bill_data(
        _get_bill_ids(act.bill_id, entries), session
    )
    entry_datas = [
        _get_act_entry_data(
            entry,
            entry.ordinal,
            _get_linked_bill_data(entry.bill_id, bill_id_to_bill_data),
        )
        for entry in entries
    ]
    act_bill_data = _get_linked_bill_data(act.bill_id, bill_id_to_bill_data)
    if act.repealed_act_entry_id is None:
        return GetActResponse(
            sso_code=act.sso_code,
            title=act.title,
            sso_url=get_act_sso_url(act.sso_code),
            repeal_status=None,
            repeal_date=None,
            entries=entry_datas,
            bill=act_bill_data,
            bills=[],
        )
    repealed_act_entry_id_to_repealed_act_entry = {
        repealed_act_entry.id: repealed_act_entry
        for repealed_act_entry in CRUDRepealedActEntry(session).get_by_ids(
            [act.repealed_act_entry_id]
        )
    }
    repealed_act_entry = repealed_act_entry_id_to_repealed_act_entry[
        act.repealed_act_entry_id
    ]
    return GetActResponse(
        sso_code=act.sso_code,
        title=act.title,
        sso_url=get_repealed_act_sso_url(repealed_act_entry.link),
        repeal_status=get_repeal_status(repealed_act_entry.printed_title),
        repeal_date=get_repealed_act_repeal_date(repealed_act_entry.link),
        entries=entry_datas,
        bill=act_bill_data,
        bills=[],
    )
