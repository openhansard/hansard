import pytest
from sqlalchemy.orm import undefer
from sqlmodel import Session, SQLModel, select

from database.act import Act
from database.act_history_entry import ActHistoryEntry
from database.acts_supplement_entry import ActsSupplementEntry
from database.amendment import Amendment
from database.amendment_person import AmendmentPerson
from database.attached_file import AttachedFile
from database.attached_file_address_check import AttachedFileAddressCheck
from database.attached_file_pointer import AttachedFilePointer
from database.attendance import Attendance
from database.attendance_office import AttendanceOffice
from database.bill import Bill
from database.bill_key import BillKey
from database.bill_report import BillReport
from database.bill_report_speaker import BillReportSpeaker
from database.bill_stage_line import BillStageLine
from database.budget_line import BudgetLine
from database.budget_report import BudgetReport
from database.division import Division
from database.division_party_count import DivisionPartyCount
from database.division_vote import DivisionVote
from database.engine import engine
from database.leave_period import LeavePeriod
from database.leave_period_printing import LeavePeriodPrinting
from database.legislative_assembly import LegislativeAssembly
from database.ministry import Ministry
from database.ministry_see_also import MinistrySeeAlso
from database.minutes import Minutes
from database.minutes_attendance_office import MinutesAttendanceOffice
from database.minutes_division import MinutesDivision
from database.minutes_recorded_dissent import MinutesRecordedDissent
from database.motion_result import MotionResult
from database.office_printed_range import OfficePrintedRange
from database.office_title_ministry import OfficeTitleMinistry
from database.party_affiliation import PartyAffiliation
from database.person import Person
from database.person_name_spelling import PersonNameSpelling
from database.person_redirect import PersonRedirect
from database.put_forward import PutForward
from database.recorded_dissent import RecordedDissent
from database.recorded_dissent_member import RecordedDissentMember
from database.refresh_run import RefreshRun
from database.repealed_act_entry import RepealedActEntry
from database.report import Report
from database.report_asker import ReportAsker
from database.report_asker_repeat import ReportAskerRepeat
from database.report_link import ReportLink
from database.report_participant import ReportParticipant
from database.report_picture import ReportPicture
from database.report_put_to import ReportPutTo
from database.report_recheck import ReportRecheck
from database.report_search import ReportSearch
from database.report_search_fact import ReportSearchFact
from database.report_search_wildcard_word import ReportSearchWildcardWord
from database.report_search_word import ReportSearchWord
from database.seat_holding import SeatHolding
from database.select_committee_report import SelectCommitteeReport
from database.select_committee_report_bill import SelectCommitteeReportBill
from database.sitting import Sitting
from database.speaker import Speaker
from database.speech import Speech

pytestmark = [pytest.mark.database, pytest.mark.schema_drift]


@pytest.mark.parametrize(
    "model",
    [
        Act,
        ActHistoryEntry,
        ActsSupplementEntry,
        Amendment,
        AmendmentPerson,
        AttachedFile,
        AttachedFileAddressCheck,
        AttachedFilePointer,
        Attendance,
        AttendanceOffice,
        Bill,
        BillKey,
        BillReport,
        BillReportSpeaker,
        BillStageLine,
        BudgetLine,
        BudgetReport,
        Division,
        DivisionPartyCount,
        DivisionVote,
        LeavePeriod,
        LeavePeriodPrinting,
        LegislativeAssembly,
        Ministry,
        MinistrySeeAlso,
        Minutes,
        MinutesAttendanceOffice,
        MinutesDivision,
        MinutesRecordedDissent,
        MotionResult,
        OfficePrintedRange,
        OfficeTitleMinistry,
        PartyAffiliation,
        Person,
        PersonNameSpelling,
        PersonRedirect,
        PutForward,
        RecordedDissent,
        RecordedDissentMember,
        RefreshRun,
        RepealedActEntry,
        Report,
        ReportAsker,
        ReportAskerRepeat,
        ReportLink,
        ReportParticipant,
        ReportPicture,
        ReportPutTo,
        ReportRecheck,
        ReportSearch,
        ReportSearchFact,
        ReportSearchWildcardWord,
        ReportSearchWord,
        SeatHolding,
        SelectCommitteeReport,
        SelectCommitteeReportBill,
        Sitting,
        Speaker,
        Speech,
    ],
    ids=lambda model: model.__tablename__,
)
def test_every_column_the_model_declares_exists_in_the_table(
    model: type[SQLModel],
) -> None:
    with Session(engine) as session:
        # NOTE: a plain select leaves out deferred columns, so a renamed one would pass
        rows = session.exec(select(model).options(undefer("*")).limit(0)).all()

    assert rows == []
