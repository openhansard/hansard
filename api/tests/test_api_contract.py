import json
import subprocess
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pytest

from main import app

pytestmark = pytest.mark.contract

_APP_PATH = Path(__file__).resolve().parents[2] / "app"
_INTERFACES_COMMAND = ("node", "scripts/api-interfaces.ts")
_INTERFACES_TIMEOUT_SECONDS = 120
_SUCCESS_STATUS_PREFIX = "2"
_JSON_MEDIA_TYPE = "application/json"
_SCHEMA_REFERENCE_PREFIX = "#/components/schemas/"
_NULL_TYPE = "null"
_PROPERTIES_KEY = "properties"

_REPORT_INTERFACES_FILE = "src/api/reports/getReport.ts"
_REPORT_LINKS_INTERFACES_FILE = "src/api/reports/getReportLinks.ts"
_SEARCH_SPEECHES_INTERFACES_FILE = "src/api/search/getSearchSpeeches.ts"
_SEARCH_REPORTS_INTERFACES_FILE = "src/api/search/getSearchReports.ts"
_SEARCH_DIVISIONS_INTERFACES_FILE = "src/api/search/getSearchDivisions.ts"
_SEARCH_ABSENT_WORDS_INTERFACES_FILE = "src/api/search/getSearchAbsentWords.ts"
_REPORT_ATTACHED_FILES_INTERFACES_FILE = "src/api/reports/getReportAttachedFiles.ts"
_SITTING_ATTACHED_FILES_INTERFACES_FILE = "src/api/sittings/getSittingAttachedFiles.ts"
_SITTING_INTERFACES_FILE = "src/api/sittings/getSitting.ts"
_ALL_SITTINGS_INTERFACES_FILE = "src/api/sittings/getAllSittings.ts"
_OPENING_SITTINGS_INTERFACES_FILE = "src/api/sittings/getAllOpeningSittings.ts"
_COVERAGE_INTERFACES_FILE = "src/api/coverage/getCoverage.ts"
_PARLIAMENTS_INTERFACES_FILE = "src/api/parliaments/getAllParliaments.ts"
_ALL_PERSONS_INTERFACES_FILE = "src/api/people/getAllPersons.ts"
_PERSON_INTERFACES_FILE = "src/api/people/getPerson.ts"
_PERSON_REPORTS_INTERFACES_FILE = "src/api/people/getPersonReports.ts"
_PERSON_LEAVE_PERIODS_INTERFACES_FILE = "src/api/people/getPersonLeavePeriods.ts"
_LATEST_SITTING_LEAVE_PERIODS_INTERFACES_FILE = (
    "src/api/leave/getLatestSittingLeavePeriods.ts"
)
_SEAT_HISTORY_INTERFACES_FILE = "src/api/seats/getSeatHistory.ts"
_PEOPLE_TYPES_FILE = "src/types/people/interfaces.ts"
_ACT_INTERFACES_FILE = "src/api/acts/getAct.ts"
_ALL_ACTS_INTERFACES_FILE = "src/api/acts/getAllActs.ts"
_PERSON_BILLS_INTERFACES_FILE = "src/api/people/getPersonBills.ts"
_PERSON_PUT_FORWARD_INTERFACES_FILE = "src/api/people/getPersonPutForward.ts"
_PERSON_DIVISIONS_INTERFACES_FILE = "src/api/people/getPersonDivisions.ts"
_PERSON_PRINTED_RANGES_INTERFACES_FILE = "src/api/people/getPersonPrintedRanges.ts"
_OFFICES_INTERFACES_FILE = "src/api/offices/getOffices.ts"
_ALL_MINISTRIES_INTERFACES_FILE = "src/api/offices/getAllMinistries.ts"
_MINISTRY_INTERFACES_FILE = "src/api/offices/getMinistry.ts"
_ORGANISATIONS_INTERFACES_FILE = "src/api/organisations/getAllOrganisations.ts"
_MINISTRY_REPORTS_INTERFACES_FILE = "src/api/offices/getMinistryReports.ts"
_ALL_DIVISIONS_INTERFACES_FILE = "src/api/divisions/getAllDivisions.ts"
_DIVISION_INTERFACES_FILE = "src/api/divisions/getDivision.ts"
_ALL_DISSENTS_INTERFACES_FILE = "src/api/dissents/getAllDissents.ts"
_ALL_MINUTES_INTERFACES_FILE = "src/api/minutes/getAllMinutes.ts"
_ALL_BUDGETS_INTERFACES_FILE = "src/api/budgets/getAllBudgets.ts"
_BUDGET_INTERFACES_FILE = "src/api/budgets/getBudget.ts"
_BUDGET_HEAD_INTERFACES_FILE = "src/api/budgets/getBudgetHead.ts"

_SCHEMA_NAME_AND_INTERFACE_KEY = (
    ("GetCoverageResponse", f"{_COVERAGE_INTERFACES_FILE}::GetCoverageResponse"),
    (
        "AttributionFiguresData",
        f"{_COVERAGE_INTERFACES_FILE}::AttributionFiguresData",
    ),
    (
        "ParliamentGroupFiguresData",
        f"{_COVERAGE_INTERFACES_FILE}::ParliamentGroupFiguresData",
    ),
    (
        "GetAllParliamentsResponse",
        f"{_PARLIAMENTS_INTERFACES_FILE}::GetAllParliamentsResponse",
    ),
    ("ParliamentData", f"{_PARLIAMENTS_INTERFACES_FILE}::ParliamentData"),
    (
        "LegislativeAssemblyData",
        f"{_PARLIAMENTS_INTERFACES_FILE}::LegislativeAssemblyData",
    ),
    (
        "GetRefreshResponse",
        "src/api/refresh/getRefresh.ts::GetRefreshResponse",
    ),
    (
        "GetAllPersonsResponse",
        f"{_ALL_PERSONS_INTERFACES_FILE}::GetAllPersonsResponse",
    ),
    ("PersonData", f"{_ALL_PERSONS_INTERFACES_FILE}::PersonData"),
    ("MembershipData", f"{_ALL_PERSONS_INTERFACES_FILE}::MembershipData"),
    ("GetPersonResponse", f"{_PERSON_INTERFACES_FILE}::GetPersonResponse"),
    ("PersonMembershipData", f"{_PERSON_INTERFACES_FILE}::PersonMembershipData"),
    ("ParliamentCountData", f"{_PERSON_INTERFACES_FILE}::ParliamentCountData"),
    (
        "GetPersonReportsResponse",
        f"{_PERSON_REPORTS_INTERFACES_FILE}::GetPersonReportsResponse",
    ),
    ("PersonReportData", f"{_PERSON_REPORTS_INTERFACES_FILE}::PersonReportData"),
    (
        "ReportTypeCountData",
        f"{_PERSON_REPORTS_INTERFACES_FILE}::ReportTypeCountData",
    ),
    (
        "GetPersonLeavePeriodsResponse",
        f"{_PERSON_LEAVE_PERIODS_INTERFACES_FILE}::GetPersonLeavePeriodsResponse",
    ),
    (
        "PersonLeavePeriodData",
        f"{_PERSON_LEAVE_PERIODS_INTERFACES_FILE}::PersonLeavePeriodData",
    ),
    (
        "LeavePrintingData",
        f"{_PERSON_LEAVE_PERIODS_INTERFACES_FILE}::LeavePrintingData",
    ),
    (
        "GetLatestSittingLeavePeriodsResponse",
        f"{_LATEST_SITTING_LEAVE_PERIODS_INTERFACES_FILE}::GetLatestSittingLeavePeriodsResponse",
    ),
    (
        "LatestSittingLeaveData",
        f"{_LATEST_SITTING_LEAVE_PERIODS_INTERFACES_FILE}::LatestSittingLeaveData",
    ),
    (
        "GetSeatHistoryResponse",
        f"{_SEAT_HISTORY_INTERFACES_FILE}::GetSeatHistoryResponse",
    ),
    ("SeatHolderData", f"{_SEAT_HISTORY_INTERFACES_FILE}::SeatHolderData"),
    ("PartyAffiliationData", f"{_PEOPLE_TYPES_FILE}::PartyAffiliationData"),
    ("PersonNameSpellingData", f"{_PEOPLE_TYPES_FILE}::PersonNameSpellingData"),
    (
        "PartyAffiliationSourceReportData",
        f"{_PEOPLE_TYPES_FILE}::PartyAffiliationSourceReportData",
    ),
    ("GetReportResponse", f"{_REPORT_INTERFACES_FILE}::GetReportResponse"),
    ("ReferencedReportData", f"{_REPORT_INTERFACES_FILE}::ReferencedReportData"),
    ("AskerData", f"{_REPORT_INTERFACES_FILE}::AskerData"),
    ("AskerRepeatData", f"{_REPORT_INTERFACES_FILE}::AskerRepeatData"),
    ("ContinuedReportData", f"{_REPORT_INTERFACES_FILE}::ContinuedReportData"),
    ("SpeechData", f"{_REPORT_INTERFACES_FILE}::SpeechData"),
    ("SpeechLinkData", f"{_REPORT_INTERFACES_FILE}::SpeechLinkData"),
    ("ReportBillData", f"{_REPORT_INTERFACES_FILE}::ReportBillData"),
    ("ReportLinkedBillData", f"{_REPORT_INTERFACES_FILE}::ReportLinkedBillData"),
    ("ReportBillReportData", f"{_REPORT_INTERFACES_FILE}::ReportBillReportData"),
    ("ReportBillActData", f"{_REPORT_INTERFACES_FILE}::ReportBillActData"),
    (
        "SelectCommitteeReportData",
        f"{_REPORT_INTERFACES_FILE}::SelectCommitteeReportData",
    ),
    ("ReportDebateReportData", f"{_REPORT_INTERFACES_FILE}::ReportDebateReportData"),
    (
        "ReportDivisionNoteData",
        f"{_REPORT_INTERFACES_FILE}::ReportDivisionNoteData",
    ),
    ("ReportDivisionData", f"{_REPORT_INTERFACES_FILE}::ReportDivisionData"),
    (
        "ReportDivisionWithoutNamesData",
        f"{_REPORT_INTERFACES_FILE}::ReportDivisionWithoutNamesData",
    ),
    (
        "ReportDivisionVoteData",
        f"{_REPORT_INTERFACES_FILE}::ReportDivisionVoteData",
    ),
    ("ReportPictureData", f"{_REPORT_INTERFACES_FILE}::ReportPictureData"),
    ("TypedCopyData", f"{_REPORT_INTERFACES_FILE}::TypedCopyData"),
    ("TypedTableData", f"{_REPORT_INTERFACES_FILE}::TypedTableData"),
    (
        "GetReportLinksResponse",
        f"{_REPORT_LINKS_INTERFACES_FILE}::GetReportLinksResponse",
    ),
    ("ReportLinkData", f"{_REPORT_LINKS_INTERFACES_FILE}::ReportLinkData"),
    ("ReportLinkLineData", f"{_REPORT_LINKS_INTERFACES_FILE}::ReportLinkLineData"),
    (
        "GetReportMatchedWordsResponse",
        "src/api/reports/getReportMatchedWords.ts::GetReportMatchedWordsResponse",
    ),
    (
        "SearchSpeechesResponse",
        f"{_SEARCH_SPEECHES_INTERFACES_FILE}::GetSearchSpeechesResponse",
    ),
    (
        "SpeechMatchData",
        f"{_SEARCH_SPEECHES_INTERFACES_FILE}::SpeechMatchData",
    ),
    ("AddedFormData", f"{_SEARCH_SPEECHES_INTERFACES_FILE}::AddedFormData"),
    (
        "SearchReportsResponse",
        f"{_SEARCH_REPORTS_INTERFACES_FILE}::GetSearchReportsResponse",
    ),
    (
        "SearchDivisionsResponse",
        f"{_SEARCH_DIVISIONS_INTERFACES_FILE}::GetSearchDivisionsResponse",
    ),
    (
        "SearchAbsentWordsResponse",
        f"{_SEARCH_ABSENT_WORDS_INTERFACES_FILE}::GetSearchAbsentWordsResponse",
    ),
    ("AbsentWordData", f"{_SEARCH_ABSENT_WORDS_INTERFACES_FILE}::AbsentWordData"),
    ("ReportMatchData", f"{_SEARCH_REPORTS_INTERFACES_FILE}::ReportMatchData"),
    (
        "GetReportAttachedFilesResponse",
        f"{_REPORT_ATTACHED_FILES_INTERFACES_FILE}::GetReportAttachedFilesResponse",
    ),
    (
        "AttachedFilePointerData",
        f"{_REPORT_ATTACHED_FILES_INTERFACES_FILE}::AttachedFilePointerData",
    ),
    (
        "AttachedFileData",
        f"{_REPORT_ATTACHED_FILES_INTERFACES_FILE}::AttachedFileData",
    ),
    (
        "GetSittingAttachedFilesResponse",
        f"{_SITTING_ATTACHED_FILES_INTERFACES_FILE}::GetSittingAttachedFilesResponse",
    ),
    (
        "SittingAttachedFileData",
        f"{_SITTING_ATTACHED_FILES_INTERFACES_FILE}::SittingAttachedFileData",
    ),
    (
        "SittingAttachedFilePointerData",
        f"{_SITTING_ATTACHED_FILES_INTERFACES_FILE}::SittingAttachedFilePointerData",
    ),
    (
        "GetAllOpeningSittingsResponse",
        f"{_OPENING_SITTINGS_INTERFACES_FILE}::GetAllOpeningSittingsResponse",
    ),
    (
        "OpeningSittingData",
        f"{_OPENING_SITTINGS_INTERFACES_FILE}::OpeningSittingData",
    ),
    (
        "OpeningSittingMemberData",
        f"{_OPENING_SITTINGS_INTERFACES_FILE}::OpeningSittingMemberData",
    ),
    (
        "OpeningSittingNominatedMemberData",
        f"{_OPENING_SITTINGS_INTERFACES_FILE}::OpeningSittingNominatedMemberData",
    ),
    ("GetSittingResponse", f"{_SITTING_INTERFACES_FILE}::GetSittingResponse"),
    ("SittingReportData", f"{_SITTING_INTERFACES_FILE}::SittingReportData"),
    ("AttendanceData", f"{_SITTING_INTERFACES_FILE}::AttendanceData"),
    (
        "AttendanceLeaveNoteData",
        f"{_SITTING_INTERFACES_FILE}::AttendanceLeaveNoteData",
    ),
    (
        "AttendanceOfficeData",
        f"{_SITTING_INTERFACES_FILE}::AttendanceOfficeData",
    ),
    (
        "GetAllSittingsResponse",
        f"{_ALL_SITTINGS_INTERFACES_FILE}::GetAllSittingsResponse",
    ),
    ("SittingData", f"{_ALL_SITTINGS_INTERFACES_FILE}::SittingData"),
    (
        "SittingChamberTitleData",
        f"{_ALL_SITTINGS_INTERFACES_FILE}::SittingChamberTitleData",
    ),
    ("GetAllActsResponse", f"{_ALL_ACTS_INTERFACES_FILE}::GetAllActsResponse"),
    ("ActSummaryData", f"{_ALL_ACTS_INTERFACES_FILE}::ActSummaryData"),
    ("GetActResponse", f"{_ACT_INTERFACES_FILE}::GetActResponse"),
    ("ActEntryData", f"{_ACT_INTERFACES_FILE}::ActEntryData"),
    ("ActEntryBillData", f"{_ACT_INTERFACES_FILE}::ActEntryBillData"),
    ("ActEntryLinkedBillData", f"{_ACT_INTERFACES_FILE}::ActEntryLinkedBillData"),
    ("ActEntryReportData", f"{_ACT_INTERFACES_FILE}::ActEntryReportData"),
    (
        "GetPersonBillsResponse",
        f"{_PERSON_BILLS_INTERFACES_FILE}::GetPersonBillsResponse",
    ),
    ("PersonBillData", f"{_PERSON_BILLS_INTERFACES_FILE}::PersonBillData"),
    (
        "PersonBillReportData",
        f"{_PERSON_BILLS_INTERFACES_FILE}::PersonBillReportData",
    ),
    (
        "GetPersonPutForwardResponse",
        f"{_PERSON_PUT_FORWARD_INTERFACES_FILE}::GetPersonPutForwardResponse",
    ),
    (
        "GetPersonDivisionsResponse",
        f"{_PERSON_DIVISIONS_INTERFACES_FILE}::GetPersonDivisionsResponse",
    ),
    (
        "PersonDivisionData",
        f"{_PERSON_DIVISIONS_INTERFACES_FILE}::PersonDivisionData",
    ),
    (
        "PersonPutForwardData",
        f"{_PERSON_PUT_FORWARD_INTERFACES_FILE}::PersonPutForwardData",
    ),
    (
        "PutForwardResultData",
        f"{_PERSON_PUT_FORWARD_INTERFACES_FILE}::PutForwardResultData",
    ),
    (
        "PutForwardPersonData",
        f"{_PERSON_PUT_FORWARD_INTERFACES_FILE}::PutForwardPersonData",
    ),
    (
        "GetAllMinistriesResponse",
        f"{_ALL_MINISTRIES_INTERFACES_FILE}::GetAllMinistriesResponse",
    ),
    (
        "MinistryIndexEntryData",
        f"{_ALL_MINISTRIES_INTERFACES_FILE}::MinistryIndexEntryData",
    ),
    (
        "MinistryIndexHolderData",
        f"{_ALL_MINISTRIES_INTERFACES_FILE}::MinistryIndexHolderData",
    ),
    (
        "MinistryIndexRenameData",
        f"{_ALL_MINISTRIES_INTERFACES_FILE}::MinistryIndexRenameData",
    ),
    (
        "GetAllOrganisationsResponse",
        f"{_ORGANISATIONS_INTERFACES_FILE}::GetAllOrganisationsResponse",
    ),
    (
        "OrganisationData",
        f"{_ORGANISATIONS_INTERFACES_FILE}::OrganisationData",
    ),
    (
        "OrganisationGroupData",
        f"{_ORGANISATIONS_INTERFACES_FILE}::OrganisationGroupData",
    ),
    (
        "GetMinistryResponse",
        f"{_MINISTRY_INTERFACES_FILE}::GetMinistryResponse",
    ),
    (
        "MinistryPrintedNameData",
        f"{_MINISTRY_INTERFACES_FILE}::MinistryPrintedNameData",
    ),
    (
        "MinistryRenameData",
        f"{_MINISTRY_INTERFACES_FILE}::MinistryRenameData",
    ),
    (
        "MinistrySeeAlsoData",
        f"{_MINISTRY_INTERFACES_FILE}::MinistrySeeAlsoData",
    ),
    (
        "MinistryPageHolderData",
        f"{_MINISTRY_INTERFACES_FILE}::MinistryPageHolderData",
    ),
    (
        "MinistryBudgetHeadData",
        f"{_MINISTRY_INTERFACES_FILE}::MinistryBudgetHeadData",
    ),
    (
        "GetMinistryReportsResponse",
        f"{_MINISTRY_REPORTS_INTERFACES_FILE}::GetMinistryReportsResponse",
    ),
    (
        "MinistryReportData",
        f"{_MINISTRY_REPORTS_INTERFACES_FILE}::MinistryReportData",
    ),
    (
        "MinistryReferenceData",
        f"{_OFFICES_INTERFACES_FILE}::MinistryReferenceData",
    ),
    (
        "OfficeLaneData",
        f"{_OFFICES_INTERFACES_FILE}::OfficeLaneData",
    ),
    (
        "OfficeMisreadData",
        f"{_OFFICES_INTERFACES_FILE}::OfficeMisreadData",
    ),
    (
        "MinutesTitleData",
        f"{_OFFICES_INTERFACES_FILE}::MinutesTitleData",
    ),
    (
        "PrintedRangeData",
        f"{_OFFICES_INTERFACES_FILE}::PrintedRangeData",
    ),
    (
        "PrintEvidenceData",
        f"{_OFFICES_INTERFACES_FILE}::PrintEvidenceData",
    ),
    (
        "GetPersonPrintedRangesResponse",
        f"{_PERSON_PRINTED_RANGES_INTERFACES_FILE}::GetPersonPrintedRangesResponse",
    ),
    (
        "PersonPrintedRangesMembershipData",
        f"{_PERSON_PRINTED_RANGES_INTERFACES_FILE}::PersonPrintedRangesMembershipData",
    ),
    (
        "GetAllDivisionsResponse",
        f"{_ALL_DIVISIONS_INTERFACES_FILE}::GetAllDivisionsResponse",
    ),
    ("DivisionData", f"{_ALL_DIVISIONS_INTERFACES_FILE}::DivisionData"),
    (
        "DivisionQuestionData",
        f"{_ALL_DIVISIONS_INTERFACES_FILE}::DivisionQuestionData",
    ),
    (
        "GetAllDissentsResponse",
        f"{_ALL_DISSENTS_INTERFACES_FILE}::GetAllDissentsResponse",
    ),
    ("DissentData", f"{_ALL_DISSENTS_INTERFACES_FILE}::DissentData"),
    ("DissentMemberData", f"{_ALL_DISSENTS_INTERFACES_FILE}::DissentMemberData"),
    ("DissentMinutesData", f"{_ALL_DISSENTS_INTERFACES_FILE}::DissentMinutesData"),
    ("GetDivisionResponse", f"{_DIVISION_INTERFACES_FILE}::GetDivisionResponse"),
    ("DivisionVoteData", f"{_DIVISION_INTERFACES_FILE}::DivisionVoteData"),
    (
        "DivisionPartyCountData",
        f"{_DIVISION_INTERFACES_FILE}::DivisionPartyCountData",
    ),
    ("DivisionMinutesData", f"{_DIVISION_INTERFACES_FILE}::DivisionMinutesData"),
    (
        "GetAllMinutesResponse",
        f"{_ALL_MINUTES_INTERFACES_FILE}::GetAllMinutesResponse",
    ),
    ("MinutesData", f"{_ALL_MINUTES_INTERFACES_FILE}::MinutesData"),
    (
        "GetAllBudgetsResponse",
        f"{_ALL_BUDGETS_INTERFACES_FILE}::GetAllBudgetsResponse",
    ),
    ("GetBudgetResponse", f"{_BUDGET_INTERFACES_FILE}::GetBudgetResponse"),
    ("BudgetStatementData", f"{_BUDGET_INTERFACES_FILE}::BudgetStatementData"),
    ("BudgetVoteOnAccountData", f"{_BUDGET_INTERFACES_FILE}::BudgetVoteOnAccountData"),
    ("BudgetDebateData", f"{_BUDGET_INTERFACES_FILE}::BudgetDebateData"),
    ("BudgetHeadData", f"{_BUDGET_INTERFACES_FILE}::BudgetHeadData"),
    ("BudgetUnnamedHeadsData", f"{_BUDGET_INTERFACES_FILE}::BudgetUnnamedHeadsData"),
    ("BudgetHeadSectionData", f"{_BUDGET_INTERFACES_FILE}::BudgetHeadSectionData"),
    ("BudgetTotalData", f"{_BUDGET_INTERFACES_FILE}::BudgetTotalData"),
    ("BudgetSupplyBillData", f"{_BUDGET_INTERFACES_FILE}::BudgetSupplyBillData"),
    (
        "GetBudgetHeadResponse",
        f"{_BUDGET_HEAD_INTERFACES_FILE}::GetBudgetHeadResponse",
    ),
    (
        "BudgetSubjectRaiserData",
        f"{_BUDGET_HEAD_INTERFACES_FILE}::BudgetSubjectRaiserData",
    ),
    (
        "BudgetHeadMinistryData",
        f"{_BUDGET_HEAD_INTERFACES_FILE}::BudgetHeadMinistryData",
    ),
    ("BudgetHeadSpeakerData", f"{_BUDGET_HEAD_INTERFACES_FILE}::BudgetHeadSpeakerData"),
    ("BudgetSubjectData", f"{_BUDGET_HEAD_INTERFACES_FILE}::BudgetSubjectData"),
    (
        "BudgetOfficeHolderData",
        f"{_BUDGET_HEAD_INTERFACES_FILE}::BudgetOfficeHolderData",
    ),
    ("BudgetVoteData", f"{_BUDGET_HEAD_INTERFACES_FILE}::BudgetVoteData"),
)

# NOTE: the frontend never calls /search-counts, so these have no interface.
# TODO: map ReportWordsMatchData and SearchReportMatchesResponse once the app's report search interface lands
_SCHEMAS_WITHOUT_FRONTEND_INTERFACE = (
    "GetSearchCountsResponse",
    "HealthResponse",
    "ReportWordsMatchData",
    "SearchCountData",
    "SearchReportMatchesResponse",
)


@dataclass(frozen=True)
class ContractDifference:
    field: str
    schema: str
    interface: str
    kind: str


def _get_referenced_schema_names(node: object) -> set[str]:
    if isinstance(node, dict):
        reference = node.get("$ref")
        names = (
            {reference.removeprefix(_SCHEMA_REFERENCE_PREFIX)}
            if isinstance(reference, str)
            else set()
        )
        for value in node.values():
            names |= _get_referenced_schema_names(value)
        return names
    if isinstance(node, list):
        return set().union(*(_get_referenced_schema_names(item) for item in node))
    return set()


def _get_response_schemas() -> dict[str, dict[str, Any]]:
    openapi_schema = app.openapi()
    name_to_schema = openapi_schema["components"]["schemas"]
    names_to_visit = set()
    for operations in openapi_schema["paths"].values():
        for operation in operations.values():
            for status_code, response in operation["responses"].items():
                if status_code.startswith(_SUCCESS_STATUS_PREFIX):
                    body = response.get("content", {}).get(_JSON_MEDIA_TYPE, {})
                    names_to_visit |= _get_referenced_schema_names(body)
    response_names: set[str] = set()
    while names_to_visit:
        name = names_to_visit.pop()
        response_names.add(name)
        names_to_visit |= _get_referenced_schema_names(name_to_schema[name]) - (
            response_names
        )
    return {
        name: name_to_schema[name]
        for name in sorted(response_names)
        if _PROPERTIES_KEY in name_to_schema[name]
    }


def _is_nullable(property_schema: dict[str, Any]) -> bool:
    return property_schema.get("type") == _NULL_TYPE or any(
        _is_nullable(member) for member in property_schema.get("anyOf", ())
    )


@pytest.fixture(scope="module")
def interface_key_to_interface() -> dict[str, dict[str, Any]]:
    completed = subprocess.run(
        _INTERFACES_COMMAND,
        cwd=_APP_PATH,
        capture_output=True,
        text=True,
        timeout=_INTERFACES_TIMEOUT_SECONDS,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    return json.loads(completed.stdout)


def test_every_response_schema_has_a_mapping() -> None:
    mapped_names = {name for name, _ in _SCHEMA_NAME_AND_INTERFACE_KEY}
    unmapped_names = (
        set(_get_response_schemas())
        - mapped_names
        - set(_SCHEMAS_WITHOUT_FRONTEND_INTERFACE)
    )

    assert not unmapped_names, f"response schemas with no mapping: {unmapped_names}"


def test_every_mapping_points_at_a_schema_and_an_interface(
    interface_key_to_interface: dict[str, dict[str, Any]],
) -> None:
    response_names = set(_get_response_schemas())
    stale_entries = [
        (name, interface_key)
        for name, interface_key in _SCHEMA_NAME_AND_INTERFACE_KEY
        if name not in response_names or interface_key not in interface_key_to_interface
    ]
    stale_names = [
        name
        for name in _SCHEMAS_WITHOUT_FRONTEND_INTERFACE
        if name not in response_names
    ]

    assert not stale_entries, f"mappings with no schema or interface: {stale_entries}"
    assert not stale_names, f"unmapped names with no schema: {stale_names}"


def test_response_schemas_match_frontend_interfaces(
    interface_key_to_interface: dict[str, dict[str, Any]],
) -> None:
    schema_name_to_schema = _get_response_schemas()
    differences = []
    for schema_name, interface_key in _SCHEMA_NAME_AND_INTERFACE_KEY:
        property_name_to_schema = schema_name_to_schema[schema_name][_PROPERTIES_KEY]
        field_name_to_field = interface_key_to_interface[interface_key]["fields"]
        interface_name = interface_key.split("::")[-1]
        for field in sorted(
            property_name_to_schema.keys() - field_name_to_field.keys()
        ):
            differences.append(
                ContractDifference(
                    field, schema_name, interface_name, "missing_in_interface"
                )
            )
        for field in sorted(
            field_name_to_field.keys() - property_name_to_schema.keys()
        ):
            differences.append(
                ContractDifference(
                    field, schema_name, interface_name, "missing_in_schema"
                )
            )
        for field in sorted(
            property_name_to_schema.keys() & field_name_to_field.keys()
        ):
            if (
                _is_nullable(property_name_to_schema[field])
                != field_name_to_field[field]["nullable"]
            ):
                differences.append(
                    ContractDifference(
                        field, schema_name, interface_name, "nullable_differs"
                    )
                )

    report = "\n".join(
        f"{difference.field}\t{difference.schema}\t{difference.interface}\t{difference.kind}"
        for difference in differences
    )
    assert not differences, f"field\tschema\tinterface\tkind\n{report}"
