from datetime import date, datetime
from typing import Optional

import pytest
from sqlalchemy import text
from sqlmodel import Session, col, select

from database.act import Act
from database.act_history_entry import ActHistoryEntry
from database.acts_supplement_entry import ActsSupplementEntry
from database.bill import Bill
from database.engine import engine
from database.repealed_act_entry import RepealedActEntry
from database.report import Report
from enums import ActHistoryEntryKind, BillReportRole, BillStage, ReportType
from exceptions.act import ActNotFoundException
from middleware import page_text
from middleware import repealed_act as repealed_act_middleware
from middleware.bill import VisibleBill
from middleware.repealed_act import RepealedAct
from schemas.act import ActEntryBillData, ActEntryReportData, GetActResponse
from services import act as act_service
from services import search as search_service
from utils.act_url import get_repealed_act_sso_code
from utils.repeal_status import get_repeal_status, get_title_without_repeal_status

_LINKED_LINK = "/Act/CPCR1955/Repealed/20110102?DocDate=20101231"
_KEPT_LINK = "/Act/STBA1963/Repealed/20210601?DocDate=20200101"
_UNLINKED_LINK = "/Act/BA1970/Repealed/19880101?DocDate=19871231"
_SSO_URL = "https://sso.agc.gov.sg"
_LINKED_BILL_IDS = (3, 4)


@pytest.mark.parametrize(
    "printed_title, expected_title, expected_status",
    [
        ("Criminal Procedure Code (Repealed)", "Criminal Procedure Code", "Repealed"),
        ("Supply Act 1990 (Spent)", "Supply Act 1990", "Spent"),
        (
            "Tourist Promotion Board Act (Renamed) (Expired)",
            "Tourist Promotion Board Act (Renamed)",
            "Expired",
        ),
    ],
)
def test_a_printed_title_splits_into_its_title_and_its_last_brackets(
    printed_title: str, expected_title: str, expected_status: str
) -> None:
    assert get_title_without_repeal_status(printed_title) == expected_title
    assert get_repeal_status(printed_title) == expected_status


def test_the_sso_code_of_a_repealed_act_is_read_from_its_link() -> None:
    assert get_repealed_act_sso_code(_LINKED_LINK) == "CPCR1955"


class _FakeBill:
    def __init__(self, session: Session):
        pass

    def get_repealed_act_url_to_bill_ids_by_is_passed(
        self, is_passed: bool
    ) -> dict[Optional[str], list[int]]:
        assert is_passed
        return {
            f"{_SSO_URL}{_LINKED_LINK}": list(_LINKED_BILL_IDS),
            f"{_SSO_URL}{_KEPT_LINK}": [5],
        }


class _FakeAct:
    def __init__(self, session: Session):
        pass

    def get_all_sso_codes(self) -> list[str]:
        return ["STBA1963"]


class _FakeRepealedActEntry:
    def __init__(self, session: Session):
        pass

    def get_all(self) -> list[RepealedActEntry]:
        return [
            RepealedActEntry(
                id=1,
                printed_title="Criminal Procedure Code (Repealed)",
                link=_LINKED_LINK,
                commencement_date=date(1955, 7, 1),
                commencement_law_number="Ordinance 13 of 1955",
            ),
            RepealedActEntry(
                id=2,
                printed_title="Tourist Promotion Board Act (Renamed) (Expired)",
                link=_KEPT_LINK,
            ),
            RepealedActEntry(
                id=3, printed_title="Banking Act (Repealed)", link=_UNLINKED_LINK
            ),
        ]


@pytest.fixture
def stubbed_reads(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(repealed_act_middleware, "CRUDBill", _FakeBill)
    monkeypatch.setattr(repealed_act_middleware, "CRUDAct", _FakeAct)
    monkeypatch.setattr(
        repealed_act_middleware, "CRUDRepealedActEntry", _FakeRepealedActEntry
    )


@pytest.mark.usefixtures("stubbed_reads")
def test_only_an_entry_a_passed_bill_links_and_act_lacks_is_a_repealed_act() -> None:
    sso_code_to_repealed_act = repealed_act_middleware.get_sso_code_to_repealed_act(
        Session()
    )

    assert sso_code_to_repealed_act == {
        "CPCR1955": repealed_act_middleware.RepealedAct(
            sso_code="CPCR1955",
            title="Criminal Procedure Code",
            repeal_status="Repealed",
            repeal_date=date(2011, 1, 2),
            sso_url=f"{_SSO_URL}{_LINKED_LINK}",
            commencement_date=date(1955, 7, 1),
            commencement_law_number="Ordinance 13 of 1955",
            bill_ids=list(_LINKED_BILL_IDS),
        )
    }


@pytest.mark.usefixtures("stubbed_reads")
@pytest.mark.parametrize("sso_code", ["STBA1963", "BA1970"])
def test_a_code_that_is_no_repealed_act_is_not_found(sso_code: str) -> None:
    with pytest.raises(ActNotFoundException):
        repealed_act_middleware.get_validated_repealed_act(sso_code, Session())


def _get_bill_data(bill_key: str, title: str, sitting_date: date) -> ActEntryBillData:
    return ActEntryBillData(
        bill_key=bill_key,
        title=title,
        first_sitting_date=sitting_date,
        last_sitting_date=sitting_date,
        is_passed=True,
        bill_text_url=None,
        act_count=1,
        reports=[
            ActEntryReportData(
                report_slug=bill_key,
                title=title,
                subtitle="",
                report_type=ReportType.BILL,
                sitting_date=sitting_date,
                stages=[BillStage.THIRD_READING],
            )
        ],
        select_committee_reports=[],
        lapsed_bills=[],
    )


def test_a_repealed_act_page_text_lists_each_bill_with_its_readings() -> None:
    act = GetActResponse(
        sso_code="CPCR1955",
        title="Criminal Procedure Code",
        sso_url=f"{_SSO_URL}{_LINKED_LINK}",
        repeal_status="Repealed",
        repeal_date=date(2011, 1, 2),
        entries=[],
        bill=None,
        bills=[
            _get_bill_data(
                "bill-2", "CRIMINAL PROCEDURE CODE (AMENDMENT) BILL", date(1996, 8, 27)
            ),
            _get_bill_data("bill-1", "CRIMINAL PROCEDURE CODE BILL", date(1955, 3, 1)),
        ],
    )

    act_html = page_text._get_act_html(act)

    assert "<h1>Criminal Procedure Code</h1>\n<p>Repealed</p>" in act_html
    assert page_text._NO_ACT_HISTORY_NOTE not in act_html
    assert (
        "<ol>\n<li>2 January 2011, Repealed</li>\n"
        '<li><a href="/reports/bill-2">27 August 1996</a>, Third reading: '
        "CRIMINAL PROCEDURE CODE (AMENDMENT) BILL</li>\n"
        '<li><a href="/reports/bill-1">1 March 1955</a>, Third reading: '
        "CRIMINAL PROCEDURE CODE BILL</li>\n</ol>"
    ) in act_html


_AMENDMENT_BILL_DATA = _get_bill_data(
    "bill-2", "CRIMINAL PROCEDURE CODE (AMENDMENT) BILL", date(1996, 8, 27)
)
_FOUNDING_BILL_DATA = _get_bill_data(
    "bill-1", "CRIMINAL PROCEDURE CODE BILL", date(1955, 3, 1)
)


_AMENDING_COMMENCEMENT_DATES = (date(1996, 9, 27), date(1997, 1, 1))


_BILL_ID_TO_ACT_NUMBER = {2: "31/1996"}


class _FakeActNumberBill:
    def __init__(self, session: Session):
        pass

    def get_by_ids(self, bill_ids: list[int]) -> list[Bill]:
        return [
            Bill(
                id=bill_id,
                title="CRIMINAL PROCEDURE CODE (AMENDMENT) BILL",
                first_sitting_date=datetime(1996, 7, 12),
                last_sitting_date=datetime(1996, 8, 27),
                is_passed=True,
                act_number=_BILL_ID_TO_ACT_NUMBER.get(bill_id),
            )
            for bill_id in bill_ids
        ]


class _FakeEmptyActsSupplementEntry:
    def __init__(self, session: Session):
        pass

    def get_all_dated_by_act_numbers(
        self, act_numbers: list[str]
    ) -> list[ActsSupplementEntry]:
        return []


class _FakeActsSupplementEntry(_FakeEmptyActsSupplementEntry):
    def get_all_dated_by_act_numbers(
        self, act_numbers: list[str]
    ) -> list[ActsSupplementEntry]:
        return [
            ActsSupplementEntry(
                id=1,
                printed_title="Criminal Procedure Code (Amendment) Act 1996",
                printed_number="Act 31 of 1996",
                act_number=act_number,
                commencement_date=date(1996, 10, 1),
            )
            for act_number in act_numbers
        ]


class _FakeEmptyActHistoryEntry:
    def __init__(self, session: Session):
        pass

    def get_all_dated_by_bill_ids(self, bill_ids: list[int]) -> list[ActHistoryEntry]:
        assert bill_ids == [2]
        return []


class _FakeActHistoryEntry(_FakeEmptyActHistoryEntry):
    def get_all_dated_by_bill_ids(self, bill_ids: list[int]) -> list[ActHistoryEntry]:
        assert bill_ids == [2]
        return [
            ActHistoryEntry(
                id=ordinal,
                act_id=1,
                ordinal=ordinal,
                kind=ActHistoryEntryKind.ACT,
                printed_law_number="Act 30 of 1996",
                printed_title="Criminal Procedure Code (Amendment) Act 1996",
                commencement_date=commencement_date,
                bill_id=2,
            )
            for ordinal, commencement_date in enumerate(
                _AMENDING_COMMENCEMENT_DATES, start=1
            )
        ]


def _get_stub_bill_id_to_bill_data(
    bill_ids: list[int], session: Session
) -> dict[int, ActEntryBillData]:
    return {1: _FOUNDING_BILL_DATA, 2: _AMENDMENT_BILL_DATA}


def _get_old_act(
    commencement_date: Optional[date], law_number: Optional[str]
) -> RepealedAct:
    return RepealedAct(
        sso_code="CPCR1955",
        title="Criminal Procedure Code",
        repeal_status="Repealed",
        repeal_date=date(2011, 1, 2),
        sso_url=f"{_SSO_URL}{_LINKED_LINK}",
        commencement_date=commencement_date,
        commencement_law_number=law_number,
        bill_ids=[1, 2],
    )


def test_a_dated_old_act_has_one_entry_holding_the_bill_that_made_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        act_service, "_get_bill_id_to_bill_data", _get_stub_bill_id_to_bill_data
    )
    monkeypatch.setattr(act_service, "CRUDActHistoryEntry", _FakeEmptyActHistoryEntry)
    monkeypatch.setattr(act_service, "CRUDBill", _FakeActNumberBill)
    monkeypatch.setattr(
        act_service, "CRUDActsSupplementEntry", _FakeEmptyActsSupplementEntry
    )

    act = act_service._get_repealed_act(
        _get_old_act(date(1955, 7, 1), "Ordinance 13 of 1955"), Session()
    )

    assert [
        (entry.kind, entry.commencement_date, entry.bill) for entry in act.entries
    ] == [(ActHistoryEntryKind.ORDINANCE, date(1955, 7, 1), _FOUNDING_BILL_DATA)]
    assert act.bills == [_AMENDMENT_BILL_DATA]
    act_html = page_text._get_act_html(act)
    assert (
        act_html.index("27 August 1996")
        < act_html.index("1 July 1955, In force: Criminal Procedure Code (Original)")
        < act_html.index("1 March 1955")
    )


def test_an_amending_law_another_history_dates_is_an_entry_at_its_first_date(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        act_service, "_get_bill_id_to_bill_data", _get_stub_bill_id_to_bill_data
    )
    monkeypatch.setattr(act_service, "CRUDActHistoryEntry", _FakeActHistoryEntry)
    monkeypatch.setattr(act_service, "CRUDBill", _FakeActNumberBill)
    monkeypatch.setattr(
        act_service, "CRUDActsSupplementEntry", _FakeActsSupplementEntry
    )

    act = act_service._get_repealed_act(
        _get_old_act(date(1955, 7, 1), "Ordinance 13 of 1955"), Session()
    )

    assert [
        (entry.ordinal, entry.printed_title, entry.commencement_date, entry.bill)
        for entry in act.entries
    ] == [
        (1, "Criminal Procedure Code", date(1955, 7, 1), _FOUNDING_BILL_DATA),
        (
            2,
            "Criminal Procedure Code (Amendment) Act 1996",
            date(1996, 9, 27),
            _AMENDMENT_BILL_DATA,
        ),
    ]
    assert act.bills == []


def test_an_amending_law_no_history_dates_takes_its_acts_supplement_date(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        act_service, "_get_bill_id_to_bill_data", _get_stub_bill_id_to_bill_data
    )
    monkeypatch.setattr(act_service, "CRUDActHistoryEntry", _FakeEmptyActHistoryEntry)
    monkeypatch.setattr(act_service, "CRUDBill", _FakeActNumberBill)
    monkeypatch.setattr(
        act_service, "CRUDActsSupplementEntry", _FakeActsSupplementEntry
    )

    act = act_service._get_repealed_act(_get_old_act(None, None), Session())

    assert [
        (entry.ordinal, entry.printed_law_number, entry.commencement_date, entry.bill)
        for entry in act.entries
    ] == [(2, "Act 31 of 1996", date(1996, 10, 1), _AMENDMENT_BILL_DATA)]
    assert act.bills == [_FOUNDING_BILL_DATA]


def test_an_old_act_with_no_stored_date_takes_its_bills_acts_supplement_date(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        act_service, "_get_bill_id_to_bill_data", _get_stub_bill_id_to_bill_data
    )
    monkeypatch.setitem(_BILL_ID_TO_ACT_NUMBER, 1, "13/1955")
    monkeypatch.setattr(act_service, "CRUDActHistoryEntry", _FakeEmptyActHistoryEntry)
    monkeypatch.setattr(act_service, "CRUDBill", _FakeActNumberBill)
    monkeypatch.setattr(
        act_service, "CRUDActsSupplementEntry", _FakeActsSupplementEntry
    )

    act = act_service._get_repealed_act(_get_old_act(None, None), Session())

    assert [(entry.ordinal, entry.bill) for entry in act.entries] == [
        (1, _FOUNDING_BILL_DATA),
        (2, _AMENDMENT_BILL_DATA),
    ]
    assert act.bills == []


def test_an_old_act_with_no_date_keeps_every_bill_and_has_no_entry(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(
        act_service, "_get_bill_id_to_bill_data", _get_stub_bill_id_to_bill_data
    )
    monkeypatch.setattr(act_service, "CRUDActHistoryEntry", _FakeEmptyActHistoryEntry)
    monkeypatch.setattr(act_service, "CRUDBill", _FakeActNumberBill)
    monkeypatch.setattr(
        act_service, "CRUDActsSupplementEntry", _FakeEmptyActsSupplementEntry
    )

    act = act_service._get_repealed_act(_get_old_act(None, None), Session())

    assert act.entries == []
    assert act.bills == [_AMENDMENT_BILL_DATA, _FOUNDING_BILL_DATA]


def test_a_repealed_act_page_text_links_the_search_of_its_bill_debates() -> None:
    act = GetActResponse(
        sso_code="CPCR1955",
        title="Criminal Procedure Code",
        sso_url=f"{_SSO_URL}{_LINKED_LINK}",
        repeal_status="Repealed",
        repeal_date=date(2011, 1, 2),
        entries=[],
        bill=None,
        bills=[
            _get_bill_data("bill-1", "CRIMINAL PROCEDURE CODE BILL", date(1955, 3, 1))
        ],
    )

    assert '<a href="/search?act=CPCR1955">' in page_text._get_act_html(act)


class _FakeActWithoutCode:
    def __init__(self, session: Session):
        pass

    def get_by_sso_code(self, sso_code: str) -> Optional[Act]:
        return None


def _get_stub_bill_id_to_visible_bill(
    bill_ids: list[int], excluded_report_ids: list[int], session: Session
) -> dict[int, VisibleBill]:
    assert bill_ids == list(_LINKED_BILL_IDS)
    return {
        bill_id: VisibleBill(
            bill=Bill(
                id=bill_id,
                title="Criminal Procedure Code (Amendment) Bill",
                first_sitting_date=datetime(1996, 8, 27),
                last_sitting_date=datetime(1996, 8, 27),
                is_passed=True,
            ),
            bill_key=f"bill-{bill_id}",
            act_count=1,
            reports=[Report(id=report_id)],  # type: ignore[call-arg]
            sprs_report_id_to_role={f"report-{report_id}": BillReportRole.READING},
        )
        for bill_id, report_id in zip(_LINKED_BILL_IDS, (12, 11))
    }


@pytest.mark.usefixtures("stubbed_reads")
def test_the_act_search_filter_keeps_the_debates_on_an_old_acts_bills(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(search_service, "CRUDAct", _FakeActWithoutCode)
    monkeypatch.setattr(
        search_service, "get_bill_id_to_visible_bill", _get_stub_bill_id_to_visible_bill
    )

    assert search_service._get_act_report_ids("CPCR1955", [], Session()) == [11, 12]


class _FakeActWithRows:
    def __init__(self, session: Session):
        pass

    def get_all(self) -> list[Act]:
        return [
            Act(id=1, sso_code="AA2004", title="Accountants Act 2004"),
            Act(
                id=2,
                sso_code="STBA1963",
                title="Tourist Promotion Board Act",
                repealed_act_entry_id=2,
            ),
        ]


class _FakeRepealedActEntryById:
    def __init__(self, session: Session):
        pass

    def get_by_ids(self, repealed_act_entry_ids: list[int]) -> list[RepealedActEntry]:
        assert repealed_act_entry_ids == [2]
        return [
            RepealedActEntry(
                id=2,
                printed_title="Tourist Promotion Board Act (Renamed) (Expired)",
                link=_KEPT_LINK,
            )
        ]


def _get_stub_sso_code_to_repealed_act(session: Session) -> dict[str, RepealedAct]:
    return {
        sso_code: RepealedAct(
            sso_code=sso_code,
            title="Accountants Act",
            repeal_status="Repealed",
            repeal_date=date(2005, 1, 1),
            sso_url=f"{_SSO_URL}/Act/{sso_code}/Repealed/20050101",
            commencement_date=None,
            commencement_law_number=None,
            bill_ids=[bill_id],
        )
        for sso_code, bill_id in (("AA1987", 1), ("AA1963", 2))
    }


def test_the_act_list_holds_the_old_acts_in_title_order_with_their_status(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(act_service, "CRUDAct", _FakeActWithRows)
    monkeypatch.setattr(act_service, "CRUDRepealedActEntry", _FakeRepealedActEntryById)
    monkeypatch.setattr(
        act_service, "get_sso_code_to_repealed_act", _get_stub_sso_code_to_repealed_act
    )

    acts = act_service.get_all_acts(Session()).acts

    assert [(act.sso_code, act.title, act.repeal_status) for act in acts] == [
        ("AA1963", "Accountants Act", "Repealed"),
        ("AA1987", "Accountants Act", "Repealed"),
        ("AA2004", "Accountants Act 2004", None),
        ("STBA1963", "Tourist Promotion Board Act", "Expired"),
    ]


@pytest.mark.database
def test_the_act_list_keeps_the_database_title_order_and_adds_each_linked_old_act() -> (
    None
):
    with Session(engine) as session:
        act_sso_codes_in_title_order = list(
            session.exec(select(Act.sso_code).order_by(col(Act.title), col(Act.id)))
        )
        linked_old_act_sso_codes = set(
            session.execute(
                text(
                    "SELECT substring(link FROM '^/Act/([^/?]+)/Repealed/') "
                    "FROM repealedactentry WHERE EXISTS (SELECT 1 FROM bill "
                    "WHERE bill.is_passed AND bill.repealed_act_url = "
                    "'https://sso.agc.gov.sg' || repealedactentry.link)"
                )
            ).scalars()
        ) - set(act_sso_codes_in_title_order)
        acts = act_service.get_all_acts(session).acts

    assert [
        act.sso_code for act in acts if act.repeal_status is None
    ] == act_sso_codes_in_title_order
    assert {
        act.sso_code for act in acts if act.repeal_status is not None
    } == linked_old_act_sso_codes
