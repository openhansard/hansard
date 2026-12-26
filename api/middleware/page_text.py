import json
import re
from collections import Counter
from dataclasses import dataclass, replace
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum
from html import escape
from itertools import groupby
from operator import attrgetter
from typing import Mapping, Optional, Union
from urllib.parse import quote, urlencode, urlsplit

from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy.exc import DataError
from sqlmodel import Session

from database.engine import engine, search_engine
from enums import (
    ActHistoryEntryKind,
    BillStage,
    BudgetSide,
    ColumnNote,
    MinistrySeeAlsoDirection,
    OfficeMisreadNeighbourSide,
    PersonNameSpellingKind,
    PictureKind,
    ReportLinkRelation,
    ReportType,
    ReportTypeGroup,
    SearchReportType,
    SearchSort,
)
from exceptions.act import ActNotFoundException
from exceptions.budget import BudgetNotFoundException
from exceptions.legislative_assembly import LegislativeAssemblyNotFoundException
from exceptions.office import OfficeMinistryNotFoundException
from exceptions.person import PersonNotFoundException
from exceptions.report import ReportNotFoundException, ReportTakenDownException
from exceptions.search import (
    SearchBusyException,
    SearchConnectorWithoutOperandException,
    SearchConstituencyNotFoundException,
    SearchExcludedWordsOnlyException,
    SearchFilterRequiredException,
    SearchMinistryNotFoundException,
    SearchRateLimitedException,
    SearchTimedOutException,
    SearchTooManyAlternativesException,
    SearchTooManyDistanceChecksException,
    SearchWildcardInNegatedProximityException,
    SearchWildcardRootTooShortException,
)
from exceptions.sitting import SittingNotFoundException
from schemas.act import (
    ActEntryBillData,
    ActEntryData,
    ActEntryLinkedBillData,
    ActEntryReportData,
    ActSummaryData,
    GetActResponse,
)
from schemas.budget import (
    BudgetDebateData,
    BudgetHeadData,
    BudgetHeadSectionData,
    BudgetHeadSpeakerData,
    BudgetSubjectData,
    BudgetTotalData,
    BudgetVoteData,
    GetBudgetHeadResponse,
    GetBudgetResponse,
)
from schemas.coverage import GetCoverageResponse
from schemas.office import (
    GetAllMinistriesResponse,
    GetMinistryResponse,
    MinistryBudgetHeadData,
    MinistryIndexEntryData,
    MinistryIndexHolderData,
    MinistryIndexRenameData,
    MinistryPageHolderData,
    MinistryPrintedNameData,
    MinistryRenameData,
    MinistryReportData,
    MinistrySeeAlsoData,
    MinutesTitleData,
    OfficeMisreadData,
    PrintedRangeData,
)
from schemas.organisation import (
    GetAllOrganisationsResponse,
    OrganisationData,
    OrganisationGroupData,
)
from schemas.parliament import LegislativeAssemblyData, ParliamentData
from schemas.person import (
    GetPersonReportsResponse,
    GetPersonResponse,
    MembershipData,
    PersonData,
    PersonMembershipData,
    PersonReportData,
)
from schemas.preview import PreviewData
from schemas.report import (
    GetReportResponse,
    ReportPictureData,
    SpeechData,
    TypedTableData,
)
from schemas.report_link import ReportLinkData, ReportLinkLineData
from schemas.search import (
    ReportMatchData,
    ReportWordsMatchData,
    SearchReportMatchesResponse,
    SearchReportsResponse,
    SearchSpeechesResponse,
    SpeechMatchData,
)
from schemas.select_committee_report import SelectCommitteeReportData
from schemas.sitting import (
    GetSittingResponse,
    SittingData,
    SittingPersonData,
    SittingReportData,
    SittingReportPeopleData,
)
from services import act as act_service
from services import budget as budget_service
from services import coverage as coverage_service
from services import ministry_report as ministry_report_service
from services import minutes as minutes_service
from services import office as office_service
from services import organisation as organisation_service
from services import parliament as parliament_service
from services import person as person_service
from services import report as report_service
from services import search as search_service
from services import sitting as sitting_service
from settings import settings
from utils.bill_reading_label import get_bill_reading_label
from utils.budget_title import get_budget_title
from utils.column_citation import get_column_citation
from utils.effective_date import get_effective_date
from utils.law_name import get_law_name
from utils.other_names import get_other_names_line
from utils.page_address import (
    get_budget_head_path,
    get_person_path,
    get_report_path,
    get_speech_path,
)
from utils.report_link import is_parliamentary_question
from utils.report_title import get_report_heading
from utils.report_type_group import get_report_types_in_group
from utils.report_type_label import get_report_type_label
from utils.search_query import (
    MIN_WILDCARD_ROOT_LETTER_COUNT,
    is_operator_word_in_query,
    is_query_only_excluded_words,
)
from utils.site_address import (
    ACT_PATH_PREFIX,
    BUDGET_HEAD_CODE_PATTERN,
    BUDGET_PATH_PREFIX,
    MINISTRY_PATH_PREFIX,
    NO_SAFE_CHARACTERS,
    REPORT_PATH_PREFIX,
    SITTING_PATH_PREFIX,
    URL_SEPARATOR,
)
from utils.sitting_date import get_sitting_date_label
from validators.request_limits import (
    EARLIEST_SEARCH_DATE,
    LATEST_SEARCH_DATE,
    MAX_ACT_SSO_CODE_LENGTH,
    MAX_CONSTITUENCY_LENGTH,
    MAX_INTEGER_COLUMN_VALUE,
    MAX_MINISTRY_SLUG_LENGTH,
    MAX_SEARCH_QUERY_LENGTH,
    NO_NUL_BYTE_PATTERN,
)
from validators.search import (
    validate_can_search_report_matches,
    validate_can_search_reports,
    validate_can_search_speeches,
)

_NO_PAGE_TEXT = ""
_NO_ROOT_ELEMENT = ""
_NO_SPEAKER_LABEL = ""
_NO_READING_LABEL = ""
_NO_SUBTITLE = ""
_NO_CAPTION = ""
_NO_OTHER_NAMES = ""
_NO_HEADING = ""
_NO_QUERY = ""
_ROOT_ELEMENT = '<div id="root"></div>'
# NOTE: nothing here reads the attribute. app/src/index.css hides the element once the inline script in app/index.html marks the page as running JavaScript, so a browser shows only React's page while a reader without JavaScript still gets this text
_PAGE_TEXT_START = "<main data-page-text>"
_LINE_SEPARATOR = "\n"
_HOME_PATH = "/"
# NOTE: the same words as the line under the title in app/src/routes/index.tsx
_HOME_DESCRIPTION = (
    "An unofficial archive of debates, questions, votes, and attendance in Parliament."
)
_REPORT_PATH = re.compile(r"^/reports/([^/]+)$")
_SITTINGS_PATH = "/sittings"
_SITTING_PATH = re.compile(r"^/sittings/(\d{4}-\d{2}-\d{2})$")
_SITTING_TITLE_PREFIX = "Sitting of"
_MINUTES_LINK_TEXT = "Minutes (Votes and Proceedings)"
_SITTING_MINUTES_PAGE_SIZE = 1
_PEOPLE_PATH = "/people"
_BEFORE_FIRST_PARAGRAPH_ORDINAL = 0
_MIN_ACT_COUNT_WITH_OTHERS = 2
_PICTURE_ALT_TEXT = "Picture printed in the record"
# NOTE: the characters encodeURIComponent leaves alone, so the address matches the one the app builds
_PICTURE_SLUG_SAFE_CHARACTERS = "-_.!~*'()"
_ABOUT_PATH = "/about"
_ABOUT_TITLE = "About Open Hansard"
_ABOUT_INTRODUCTION = (
    "Open Hansard is an unofficial, English-only archive of debates in Singapore's "
    "Legislative Assembly and Parliament since 22 April 1955. It copies Parliament's "
    "Official Report and links speeches to people where it can tell who spoke. "
    "Speeches given in Malay, Mandarin, or Tamil appear here in the English "
    "translation from the record, marked with the language used."
)
_SOURCE_CODE_URL = "https://github.com/openhansard/hansard"
_ORIENTATION_CHINESE = "Open Hansard 是一个非官方的档案库，收录了新加坡立法议会和国会自1955年4月22日以来的辩论记录，网站只提供英文版。本站的内容抄录自国会的《正式议事记录》；只要能够辨认出是谁发言，就会把这段发言链接到这名发言者，无法辨认的则不链接到任何人。如果发言原本是以马来语、华语或淡米尔语发表的，这里呈现的是《正式议事记录》中的英文译文，并注明发言时所使用的语言。"
_ORIENTATION_MALAY = "Open Hansard ialah arkib tidak rasmi dalam bahasa Inggeris sahaja bagi perbahasan Dewan Perundangan dan Parlimen Singapura sejak 22 April 1955. Ia menyalin Laporan Rasmi Parlimen dan memautkan ucapan kepada orang yang berucap jika dikenal pasti. Ucapan bahasa Melayu, Mandarin atau Tamil dipaparkan dalam terjemahan Inggeris daripada laporan itu, dan bahasa asalnya dicatat."
_ORIENTATION_TAMIL = "Open Hansard என்பது 1955 ஏப்ரல் 22 முதல் நடந்த சிங்கப்பூர் சட்டசபை, நாடாளுமன்ற விவாதங்களை ஆங்கிலத்தில் மட்டுமே தரும் அதிகாரபூர்வமற்ற காப்பகம். இது நாடாளுமன்ற அதிகாரத்துவ அறிக்கையை நகலெடுத்து, பேசியவர் தெரிந்தால் உரையை அவருடன் இணைக்கிறது. மலாய், மாண்டரின், தமிழ் உரைகள் அறிக்கையின் ஆங்கில மொழிபெயர்ப்பில் பேசிய மொழிக் குறிப்புடன் உள்ளன."
_OFFICIAL_RECORD_SEARCH_URL = "https://sprs.parl.gov.sg/search/"
_OWNER_SITE_URL = "https://fancybinary.sg/"
_ABOUT_CLOSING_GREETING = "I'm "
_ABOUT_CLOSING_OWNER_NAME = "Royce"
_ABOUT_CLOSING_STATEMENT = ", and I run the site on my own."
_ABOUT_CLOSING_EMAIL_PREFIX = " You can email me at "
_COVERAGE_PATH = "/about/coverage"
_COVERAGE_LABEL = "Coverage"
_HOW_PARLIAMENT_WORKS_PATH = "/about/how-parliament-works"
_HOW_PARLIAMENT_WORKS_LABEL = "How Parliament works"
_OFFICIAL_REPORT_LABEL = "Official Report"
_POLICIES_PATH = "/about/policies"
_POLICIES_LABEL = "Policies"
_CHANGES_PATH = "/about/changes"
_CHANGES_LABEL = "What's new"
_AI_ASSISTANTS_PATH = "/about/ai-assistants"
_AI_ASSISTANTS_LABEL = "AI assistants"
_AI_ASSISTANTS_LAST_REVISED_DATE = date(2026, 12, 25)
_AI_ASSISTANTS_MCP_PATH = "/api/mcp"
_AI_ASSISTANTS_POLICIES_PRIVACY_PATH = f"{_POLICIES_PATH}#privacy"
_AI_ASSISTANTS_INTRODUCTION = (
    "You can connect Open Hansard to an AI assistant such as Claude or ChatGPT. "
    "The assistant can then search debates in Singapore's Legislative Assembly and "
    "Parliament since 22 April 1955 and read the full text for you. Every result "
    "Open Hansard returns includes a link back to openhansard.sg."
)
_AI_ASSISTANTS_ADDRESS_NOTE = (
    "This connection is free and only reads public records. You do not need an "
    "account or password."
)
_AI_ASSISTANTS_CLAUDE_DIRECTORY_URL = (
    "https://claude.ai/directory/31109ae0-034b-432e-bf8e-cebd4c8d9439"
)
_AI_ASSISTANTS_CLAUDE_DIRECTORY_PREFIX = "Open "
_AI_ASSISTANTS_CLAUDE_DIRECTORY_LABEL = "Open Hansard in Claude's connector directory"
_AI_ASSISTANTS_CLAUDE_STEPS_AFTER_DIRECTORY = (
    "Choose Connect to Claude or Add, whichever appears.",
    "In a chat, open + and turn on Open Hansard under Connectors or Plugins.",
)
_AI_ASSISTANTS_CLAUDE_NOTE = (
    "On a Team or Enterprise plan, choose Request if shown to ask an organization "
    "Owner to add Open Hansard. If Claude instead tells you to contact an Owner, "
    "do that first."
)
_AI_ASSISTANTS_CHATGPT_STEPS = (
    "Open ChatGPT in a web browser. In the sidebar, choose Plugins, then +, then Add custom MCP server.",
    "Enter Open Hansard as the name. Under Connection, paste the address into Server URL. Under Authentication, choose No authentication.",
    "Read the warning, tick I understand and want to continue, and choose Create as a plugin.",
    "Open Open Hansard in your plugin directory and install it.",
    "Start a new Work chat, type @, and choose Open Hansard before asking your question.",
)
_AI_ASSISTANTS_CHATGPT_NOTE = (
    "OpenAI confirms this setup for ChatGPT Business, Enterprise, and Edu. If you "
    "use ChatGPT through work or a university, ask a workspace admin or owner to "
    "add Open Hansard. If an admin has already added it, start at step 4."
)
_AI_ASSISTANTS_HARVEY_INTRODUCTION = (
    "Harvey, a legal AI platform, lets firms connect outside sources through its "
    "Bring-Your-Own-MCP setting."
)
_AI_ASSISTANTS_HARVEY_STEPS = (
    "Ask your workspace admin to add the address and turn Open Hansard on for the workspace.",
    "Turn Open Hansard on in your own Harvey account.",
)
_AI_ASSISTANTS_HARVEY_NOTE = (
    "Harvey advises firms to run a security review before turning on an outside "
    "connection."
)
_AI_ASSISTANTS_PRIVACY_PREFIX = (
    "Open Hansard sees only what your assistant asks it and does not log those "
    "requests. The rest of your conversation stays between you and your assistant. "
    "See "
)
_AI_ASSISTANTS_PRIVACY_SUFFIX = " for privacy details."
_AI_ASSISTANTS_DEVELOPER_PREFIX = (
    "Coding tools such as Claude Code and Cursor can connect to the same address "
    "using the Model Context Protocol (MCP). For direct programmatic access, see "
    "the "
)
_AI_ASSISTANTS_DEVELOPER_SUFFIX = "."
_AI_ASSISTANTS_LOOK_UP_INTRODUCTION = "Once connected, the assistant can:"
_AI_ASSISTANTS_LOOK_UP_ITEMS = (
    "Search debates: find matching paragraphs, full reports, or report titles by topic, exact wording, date, or speaker.",
    "Read reports: open the printed text of a debate, question and answer, ministerial statement, or Bill reading, with who spoke and a link to Parliament's Official Report.",
    "Trace an Act: follow the Bills that created or amended a Singapore Act through their debates in Parliament, with links to any Select Committee reports.",
    "Check a member's record: find a member's terms in the Legislative Assembly and Parliament, the reports they spoke in, and the parliamentary questions they asked.",
)
_AI_ASSISTANTS_LIMIT_PARAGRAPHS = (
    "Open Hansard is not an official Parliament site. Before you cite a debate, check Parliament's Official Report.",
    "Open Hansard does not compare political parties, rank members, or judge how a member's views changed.",
)
_AI_ASSISTANTS_PROMPTS_INTRODUCTION = "Try one of these."
_AI_ASSISTANTS_EXAMPLE_PROMPTS = (
    "Using Open Hansard, trace the Personal Data Protection Act 2012. Summarise the Second Reading debate on the Bill that introduced it, with links to the relevant paragraphs and Parliament's Official Report.",
    "Using Open Hansard, search for debates mentioning hawker rent. List the five newest paragraphs with their speakers, dates, and links.",
    "Using Open Hansard, list the parliamentary questions Gan Kim Yong asked, newest first, with a link to each.",
)
_GITHUB_LABEL = "GitHub"
_API_DOCS_PATH = "/api/docs"
_API_DOCS_LABEL = "API"
_POLICIES_TITLE = "Policies"
_POLICIES_LAST_REVISED_DATE = date(2026, 12, 25)
_LAST_REVISED_PREFIX = "Last revised "
# NOTE: the same as CORRECTIONS_LOG_URL in app/src/constants/coverage/constants.ts
_CORRECTIONS_LOG_URL = f"{_SOURCE_CODE_URL}/blob/master/docs/corrections.md"
_POLICIES_REPORT_ERROR_FORM_URL = (
    f"{_SOURCE_CODE_URL}/issues/new?template=report-an-error.yml"
)
_POLICIES_COVERAGE_ATTRIBUTION_PATH = f"{_COVERAGE_PATH}#attribution"
_POLICIES_GOATCOUNTER_URL = "https://www.goatcounter.com/"
_POLICIES_WHY_PARAGRAPHS = (
    "I built the site to read what Members of Parliament (MPs) have said over the years. I wanted to know for myself whether they still stood by words from ten or twenty years ago, whether their views had changed, and which issues they cared about most.",
    "Their speeches are public on Parliament's website, but aren't linked to the people who gave them. That makes following an MP across decades difficult. I built this to make Singapore's parliamentary record easier for anyone to look through.",
)
_POLICIES_CONCLUSIONS_PARAGRAPH = "I have political views of my own, and they would inevitably influence any analysis I published. For that reason, the site does not rank MPs, compare political parties, or offer interpretations of the parliamentary record."
_POLICIES_WHOSE_PARAGRAPHS = (
    "The words belong to the Parliament of Singapore, which publishes them as the Official Report on its website. The archive copies that text. The site's code is open source under the MIT licence, which doesn't cover Parliament's text.",
    "The archive keeps speech text, report titles, and office titles as Parliament's website prints them, mistakes included. Where I think a column number or an office title is wrong, I leave it as printed and add a note beside it on report, Member, and ministry pages.",
)
_POLICIES_NAMES_PARAGRAPHS = (
    "The site uses the Elections Department's spellings for elected Members and its names for constituencies. Member pages list other spellings found in the record.",
    "A Member's party is the one they stood for at the election. If I know a Member changed party during the term, I note it with a link. Footnotes on Member pages explain when someone left or won a seat partway through a Parliament and link to the source.",
)
# NOTE: the same as ERROR_SHARE_TO_PARLIAMENT_ELEVEN, ERROR_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN, SPLIT_SHARE_TO_PARLIAMENT_ELEVEN and SPLIT_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN in app/src/constants/coverage/constants.ts
_ERROR_SHARE_TO_PARLIAMENT_ELEVEN = "0.07%"
_ERROR_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN = "0.02%"
_SPLIT_SHARE_TO_PARLIAMENT_ELEVEN = "0.96%"
_SPLIT_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN = "0.03%"
_POLICIES_REMOVAL_TAKEDOWN_DEADLINE_WORKING_DAYS = 2
_POLICIES_ERRORS_PARAGRAPH = f"I fix errors anywhere on the site. Within {_POLICIES_REMOVAL_TAKEDOWN_DEADLINE_WORKING_DAYS} working days of you reporting an error, I'll fix it or hide the affected content until it's fixed. I leave errors in Parliament's own text unchanged."
_POLICIES_ERRORS_LOG_PREFIX = "The "
_POLICIES_ERRORS_LOG_LABEL = "corrections log"
_POLICIES_ERRORS_LOG_SUFFIX = " lists every fix to the archive. "
_POLICIES_ERRORS_COVERAGE_LABEL = "Coverage"
_POLICIES_ERRORS_COVERAGE_SUFFIX = (
    " shows how often random checks found mistakes and what is known to be missing."
)
_POLICIES_ERRORS_REPORT_PREFIX = "To report an error, "
_POLICIES_ERRORS_REPORT_BUTTON = 'use "Report an error" on the relevant page, '
_POLICIES_ERRORS_FORM_LABEL = "open a public issue on GitHub"
_POLICIES_ERRORS_EMAIL_PREFIX = ", or email "
_POLICIES_CITING_PARAGRAPH = 'Use "Copy citation" on a paragraph or report to copy its citation and links to the record.'
_POLICIES_CITING_COLUMN_PREFIX = (
    "For court documents, include the column number as printed in the "
)
_POLICIES_CITING_COLUMN_SUFFIX = ", where one exists. Reports after 10 March 2011 have no column numbers. From October 2011 to November 2016, the record prints page numbers instead, which this site doesn't show."
_POLICIES_LINKING_PARAGRAPHS = (
    "Links to reports and sittings never change.",
    "Paragraph links continue to work if a paragraph moves within a report. If the paragraph can no longer be found, the link opens the report instead.",
    "Older links ending in #s12 can open a different paragraph after an archive update.",
)
_POLICIES_REMOVAL_INTRODUCTION = "Anyone can ask me to remove a report."
_POLICIES_REMOVAL_EMAIL_PREFIX = "Email "
_POLICIES_REMOVAL_EMAIL_SUFFIX = " with the report's address and tell me who you are."
_POLICIES_REMOVAL_TAKEDOWN_PARAGRAPHS = (
    f"If Parliament asks, I'll remove it within {_POLICIES_REMOVAL_TAKEDOWN_DEADLINE_WORKING_DAYS} working days without asking for a reason. I never remove a report because a Member of Parliament, a political party, an election candidate, or someone acting for them asks. For other requests, I'll weigh the harm the report causes someone named in it against its value as part of the public record. I'll decide each case.",
    "Removing a report here doesn't remove Parliament's copy. Its page will say \"Report removed\". The report will disappear from search and from the pages of the people who spoke in it.",
)
_POLICIES_ACCESS_RATE_PREFIX = "Scripts and crawlers may read the site and "
_POLICIES_ACCESS_RATE_API_LABEL = "its API"
_POLICIES_ACCESS_RATE_SUFFIX = " at one request per second or slower. This limit applies to each person or organisation across all their scripts together. Send a User-Agent header identifying who runs the script or crawler and how to contact them, such as "
_POLICIES_ACCESS_RATE_EXAMPLE = "research-bot (+name@example.org)"
_POLICIES_WHO_RUNS_PARAGRAPHS = (
    "I maintain Open Hansard independently.",
    "The source code is public under the MIT licence.",
)
_POLICIES_ACCESSIBILITY_PARAGRAPH = "I aim to meet WCAG 2.2 Level AA, a web accessibility standard. Automated accessibility checks run with every update, and the site has been tested with a keyboard alone and with VoiceOver, the Mac screen reader."
_POLICIES_ACCESSIBILITY_EMAIL_PREFIX = "To report an accessibility issue, email "
_POLICIES_PRIVACY_COOKIES_PARAGRAPH = "Open Hansard sets no cookies of its own. Cloudflare sets a 30-minute cookie to distinguish bots from people. Cloudflare and DigitalOcean receive visitors' IP addresses. To limit search traffic, the site's server keeps your IP address only in memory, never on disk or in a log. After you stop searching for a minute, the server forgets your IP address the next time anyone searches. Restarting the server also clears it."
_POLICIES_PRIVACY_COUNTING_PREFIX = "The site uses "
_POLICIES_PRIVACY_COUNTING_LABEL = "GoatCounter"
_POLICIES_PRIVACY_COUNTING_SUFFIX = " to collect anonymous statistics about visits and site usage. Search terms, copied text, and IP addresses are not stored by GoatCounter."
_POLICIES_PRIVACY_LAST_VISIT_PARAGRAPH = "Your browser stores the date of your last visit. If you return on a later day, GoatCounter counts a returning visit, but isn't told when you last visited."
_COVERAGE_TITLE = "What the archive covers"
# NOTE: the same words as the summary in app/src/routes/about.coverage.index.tsx
_COVERAGE_EXCLUDED_COUNCIL_PARAGRAPH = (
    "The archive does not include debates of the Legislative Council (1948 to 1955)."
)
_COVERAGE_EXCLUDED_HOUSE_PARAGRAPH = "It also leaves out debates of Malaysia's House of Representatives (1963 to 1965), where fifteen Legislative Assembly members sat during those years. Those debates are in Malaysia's Official Report."
_COVERAGE_SUMMARY_TEMPLATE = "The archive covers debates of the Legislative Assembly and Parliament from {first} to {last}. It copies text from Parliament's Official Report, the written record Parliament publishes on its website."
_COVERAGE_REPORT_AN_ERROR_PREFIX = "To report an error, email "
# NOTE: the same as METHODS_LAST_REVISED in app/src/constants/coverage/constants.ts
_COVERAGE_LAST_REVISED_DATE = date(2026, 12, 25)
# NOTE: the same as METHODS_ATTRIBUTION_HEADING_ID and METHODS_TERMS_SECTION_ID in app/src/constants/coverage/constants.ts
_COVERAGE_ATTRIBUTION_SECTION_ID = "attribution"
_COVERAGE_TERMS_SECTION_ID = "terms"
_COVERAGE_COUNTS_SECTION_ID = "counts"
_COVERAGE_COUNTS_HEADING = "What the archive holds"
_COVERAGE_HOLDINGS_COUNTS_TEMPLATE = "The archive includes {reports} reports from {sittings} sittings, {paragraphs} paragraphs, and {people} people."
_COVERAGE_HOLDINGS_SHARE_PREFIX = " It credits about "
_COVERAGE_HOLDINGS_SHARE_SUFFIX = " of these paragraphs to a named person."
_PERCENT_FACTOR = Decimal(100)
_WHOLE_NUMBER = Decimal(1)
_SHARE_PERCENT_STEP = Decimal(5)
_COVERAGE_TEXT_GATHERED_SECTION_ID = "text-gathered"
_COVERAGE_TEXT_GATHERED_HEADING = "How the archive was made"
_COVERAGE_TEXT_GATHERED_SOURCE_PREFIX = "The archive copies its text from the "
_COVERAGE_TEXT_GATHERED_SOURCE_SUFFIX = ". The archive splits the text at each speaker heading so you can search individual speeches."
_COVERAGE_TEXT_GATHERED_SPEAKERS_PARAGRAPH = 'Where the record names the speaker, the archive links the speech to that person. Where it prints only a role such as "Mr Speaker" or "The Chairman", the archive links it to whoever held that role at the time, though the name shown can be wrong if someone else took over the role and the record doesn\'t say so. Where it prints neither a name nor a role, the archive sometimes works out who spoke from the rest of the report.'
_COVERAGE_HOW_THIS_WAS_BUILT_LABEL = "How this was built"
_COVERAGE_HOW_THIS_WAS_BUILT_SUFFIX = " explains the tools I used and how the work ran."
# NOTE: the same as HOW_THIS_WAS_BUILT_URL in app/src/constants/coverage/constants.ts
_COVERAGE_HOW_THIS_WAS_BUILT_URL = (
    f"{_SOURCE_CODE_URL}/blob/master/docs/how-this-was-built.md"
)
_COVERAGE_ATTRIBUTION_HEADING = "How accurate it is"
_COVERAGE_ATTRIBUTION_PARAGRAPH = f"AI models compared random paragraphs with Parliament's text. In reports from 1955 to 2011, {_ERROR_SHARE_TO_PARLIAMENT_ELEVEN} of paragraphs had words under the wrong name, lost or repeated text, or events in the chamber shown as speech. Another {_SPLIT_SHARE_TO_PARLIAMENT_ELEVEN} were cut in two or had words split or joined. For 2011 to 2025, the figures were {_ERROR_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN} and {_SPLIT_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN}. The checks found none of these in the current Parliament."
_COVERAGE_GAPS_SECTION_ID = "gaps"
_COVERAGE_GAPS_HEADING = "What's missing or could be wrong"
_COVERAGE_GAPS_PARAGRAPH_PREFIX = "Most gaps and errors are in reports from before 10 September 2012. Some have missing text, or words joined with no space so a search can miss them. See the "
_COVERAGE_GAPS_LINK_LABEL = "full list of checks and known gaps"
# NOTE: the same as CHECKS_AND_GAPS_URL in app/src/constants/coverage/constants.ts
_COVERAGE_CHECKS_AND_GAPS_URL = (
    f"{_SOURCE_CODE_URL}/blob/master/docs/checks-and-gaps.md"
)
_COVERAGE_TERMS_HEADING = "Terms"
_COVERAGE_TERMS_PREFIX = "These are the archive's words for its records and its "
_COVERAGE_TERMS_SUFFIX = " types of report."
# NOTE: the same as TEXT_NOT_IN_ARCHIVE_LABEL, ABSENCE_DEFINITION, DIVISION_DEFINITION, QUESTION_PUT_AGREED_LINE, QUESTION_PUT_AGREED_DEFINITION, QUESTION_DEFINITION, OFFICE_DATES_DEFINITION, REVISED_EDITION_DEFINITION, BACKDATED_DEFINITION and SITTING_MP_DEFINITION in app/src/constants/constants.ts and app/src/constants/coverage/constants.ts; {oral_answer}, {written_answer} and {written_answer_na} are filled in with links to their report type rows when it prints
_COVERAGE_RECORD_TERM_GROUPS = (
    (
        "record",
        "The record",
        (
            ("sitting", "Sitting", "A day Parliament met."),
            (
                "report",
                "Report",
                "One piece of business in a sitting, such as a question and its answer, or one stage of a Bill.",
            ),
            (
                "paragraph",
                "Paragraph",
                "One paragraph as Parliament's record prints it.",
            ),
            ("speech", "Speech", "One or more paragraphs by one person."),
            (
                "parliamentary-question",
                "Parliamentary question (PQ)",
                "A question a member asks a minister. Members ask aloud at Question Time or in writing. Question Time is the part of a sitting set aside for questions. Three report types hold a question and its answer: {oral_answer}, {written_answer}, and {written_answer_na}.",
            ),
            (
                "division",
                "Recorded vote",
                "A vote where each MP's choice is noted by name. If an MP disagrees with the announced result, they can call for a counted vote with the support of at least four other MPs. A counted vote is required for changes to the Constitution.",
            ),
            (
                "question-put-and-agreed-to",
                "Question put, and agreed to.",
                "The person running the sitting asked MPs to decide, and they agreed by voice. There was no count, so there is no list of how each MP voted. Some MPs may have disagreed. Today, an MP who disagrees can have that noted by name.",
            ),
            (
                "text-not-in-this-archive",
                "Text not in this archive",
                "Parliament's website lists the report, but the archive couldn't get its text. Only the title and details are here.",
            ),
        ),
    ),
    (
        "people",
        "People",
        (
            (
                "person",
                "Person",
                "One person in the archive, counted once however long they served.",
            ),
            (
                "membership",
                "Membership",
                "One member's place in one Legislative Assembly or Parliament (the term between general elections). Governors, the Yang di-Pertuan Negara (Singapore's head of state from 1959 to 1965), and Presidents have an entry with no seat for speeches they gave in that role, even if they were members earlier.",
            ),
            (
                "sitting-mp",
                "Sitting MP",
                "A Member of Parliament who currently holds a seat in Singapore's 15th Parliament. This Parliament first met on 5 September 2025.",
            ),
            (
                "ex-officio-members",
                "Ex officio Members",
                "Three officials of the colonial government (the Chief Secretary, the Attorney-General, and the Financial Secretary) who sat and could vote in the Legislative Assembly because of the office they held, from 22 April 1955 to 19 March 1959.",
            ),
            (
                "speaker-label",
                "Speaker label",
                "The name or role Parliament's record prints before a speech to say who spoke.",
            ),
            (
                "presiding-officer",
                "Presiding officer",
                "The person running the sitting.",
            ),
            (
                "office-dates",
                "Office dates",
                "Office dates are not appointment or leaving dates. They run from the first to the last sitting where the attendance list shows the office beside the person's name.",
            ),
            (
                "absent",
                "Absent",
                "The attendance list marks the member as absent for a sitting. Leave and official duties are two of many reasons for absence.",
            ),
            (
                "paired",
                "Paired",
                "Two members agreed that neither would vote, so one could be away without changing the result. They were counted apart from Ayes, Noes, Abstentions, and Absent, and the number counts members, not pairs.",
            ),
            (
                "questions-asked",
                "Questions asked",
                "Reports in each Parliament that list this person as asking a question. One report can hold several questions answered together, and it counts once for each member listed. A question printed in more than one report counts only once. If another member reads out an absent member's question, it still counts for the absent member, and the question's page says who read it out. Ministers answer questions, and the Speaker and Deputy Speakers run sittings, so members in those roles ask few or none.",
            ),
        ),
    ),
    (
        "acts",
        "Acts",
        (
            (
                "revised-edition",
                "Revised Edition",
                "A new copy of an Act with every change made to it up to then written into the text.",
            ),
            (
                "backdated",
                "Backdated",
                "The law takes effect from a date earlier than the day its Bill, the proposed law, was first read in Parliament.",
            ),
        ),
    ),
)
# NOTE: the ids and headings of REPORT_TYPE_GROUPS in app/src/constants/reports/constants.ts; the Bills and Budget id stays bills-and-money, so older links to it still work
_COVERAGE_REPORT_TYPE_GROUPS = (
    ("questions", "Questions", ReportTypeGroup.QUESTION),
    ("bills-and-money", "Bills and Budget", ReportTypeGroup.BILLS_AND_BUDGET),
    ("statements", "Statements", ReportTypeGroup.STATEMENT),
    ("proceedings", "Proceedings and occasions", ReportTypeGroup.PROCEEDING),
)
_SUPPORT_PATH = "/support"
_SUPPORT_LINK_TEXT = "Support the site"
_PEOPLE_TITLE = "People"
_LATEST_MEMBERSHIP_PARLIAMENT_NUMBER = 15
_SITTING_MEMBER_MARK = " (Sitting MP)"
_PEOPLE_LINK_TEXT = "Members of Parliament"
_PERSON_PATH = re.compile(r"^/people/(\d+)(?:-[^/]*)?$")
_ACTS_PATH = "/acts"
_ACTS_TITLE = "Acts"
_CURRENT_ACTS_HEADING = "Current"
_REPEALED_ACTS_HEADING = "No longer in force"
_REPEALED_ACTS_NOTE = "Some older laws are missing here, mostly because the archive has no Bill for them. Laws that stopped being in force after 23 December 2026 aren't listed."
_ACT_CODE_PREFIX = "Code "
_ACT_PATH = re.compile(r"^/acts/([^/]+)$")
_ACT_SOURCE_NAME = "Singapore Statutes Online"
_ACT_SEARCH_LINK_TEXT = "Search the reports on this Act"
_NO_ACT_HISTORY_NOTE = "No history is listed for this Act."
_SELECT_COMMITTEE_REPORT_LABEL = "Select Committee report"
_BILL_TEXT_LABEL = "Bill text as introduced"
_IN_FORCE_LABEL = "In force"
_BACKDATED_LABEL = "backdated"
_LAPSED_LABEL = "Lapsed"
_ORIGINAL_LABEL = "Original"
_NO_ACT_EVENT_DATE = ""
_MEMBERSHIPS_HEADING = "Memberships"
_MEMBERSHIPS_HEADER_ROW_HTML = (
    "<tr><th>Parliament</th><th>Party</th><th>Constituencies</th></tr>"
)
_NOT_A_MEMBER_SUFFIX = " (not a member)"
_CONSTITUENCY_SEPARATOR = ", "
_PERSON_REPORTS_HEADING = "Reports"
_PERSON_SPEECHES_LINK_TEXT = "Search this person's speeches"
_NO_PERSON_REPORTS_NOTE = "The archive has no paragraphs credited to {person_name}."
_FIRST_PAGE = 1
_NO_ANCHOR = ""
_ALL_PERSON_REPORTS_PAGE_SIZE = 1_000_000
_PERSON_PARAMETER = "person"
_PARLIAMENTS_HEADING = "Parliaments"
_RECENT_SITTINGS_HEADING = "Recent sittings"
_RECENT_SITTING_COUNT = 5
_LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER = 0
_LEGISLATIVE_ASSEMBLY_LABEL = "Legislative Assembly"
_SOURCE_NAME = "Parliament of Singapore, Official Report"
_NOT_OFFICIAL_NOTE = "Not an official Parliament site."
_PARLIAMENT_CITATION_TITLE = "Singapore Parliamentary Debates, Official Report"
_LEGISLATIVE_ASSEMBLY_CITATION_TITLE = (
    "Singapore Legislative Assembly Debates, Official Report"
)
_NO_COLUMN_CITATION = ""
_NO_COLUMNS_NOTE = "The record gives no column numbers for this report."
# NOTE: the same as HEADER_LINK_RELATION_GROUPS and QUESTION_HEADER_LINK_RELATION_GROUPS in app/src/lib/reportLinks.ts, in the same order; a group keeps the links endpoint's order, which puts each correction of a cited report right after that report
_HEADER_LINK_RELATION_GROUPS = ((ReportLinkRelation.CORRECTED_BY,),)
_QUESTION_HEADER_LINK_RELATION_GROUPS = (
    (ReportLinkRelation.REFERS_TO, ReportLinkRelation.REFERS_TO_CORRECTED_BY),
    (ReportLinkRelation.CORRECTED_BY,),
)
_LIKELY_MISPRINT_NOTE = (
    "Likely misprint: Parliament's website gives this column as {column_start}. "
    "It breaks the sequence of the surrounding column numbers."
)
_LIKELY_MISPRINT_SUGGESTED_NOTE = (
    "Likely misprint: Parliament's website gives this column as {column_start}. "
    "The surrounding column numbers suggest {column_suggested}."
)
_SPEAKER_NAMED_IN_COLUMN_BEFORE_NOTE = (
    "Speech starts in next column: This number is one column before the speech text. "
    "Parliament's website prints the speaker's name at the end of column {column_start}. "
    "Look in the next column for the speech."
)
_PRINTED_WITH_L_FOR_1_NOTE = "Likely misprint: Parliament's website uses a lower-case L in place of the digit 1 in this column number."
_NAME_LIST_SEPARATOR = ", "
_NAME_LIST_LAST_SEPARATOR = " and "
_NAME_LIST_OXFORD_LAST_SEPARATOR = ", and "
_OXFORD_COMMA_NAME_COUNT = 3
_PARLIAMENT_PARAMETER = "parliament"
_ASSEMBLY_PARAMETER = "assembly"
_SEARCH_PATH = "/search"
_SEARCH_EXAMPLE_PATH = "/search?q=your+words"
_SEARCH_FORM_HTML = (
    '<form method="get" action="/search"><label>Search words '
    '<input type="search" name="q"></label> <button type="submit">Search</button>'
    "</form>"
)
_SEARCH_PAGE_SIZE = 20
_PAGE_PARAMETER = "page"
_TAB_PARAMETER = "tab"
_ACT_PARAMETER = "act"
_HIGHLIGHT_PARAMETER = "hl"
_SNIPPET_MARK_START = "<mark>"
_SNIPPET_MARK_END = "</mark>"
# NOTE: parseSearchParams in app/src/lib/searchParams.ts reads a quoted JSON string back as the text inside it when that text is itself JSON, so wrapping any value JSON can parse keeps it as typed; the app's own links wrap fewer values, and both forms open the same highlight
_APP_JSON_VALUE_START = re.compile(r"^(?:\s|[\"\[{\d-]|fa|nu|tr)")
# NOTE: the same as HOW_PARLIAMENT_WORKS_LAST_REVISED, OFFICIAL_REPORTS_URL, ORDER_PAPER_URL, BILLS_INTRODUCED_URL and LEARNING_RESOURCES_URL in app/src/constants/howParliamentWorks/constants.ts
_HOW_PARLIAMENT_WORKS_LAST_REVISED_DATE = date(2026, 12, 25)
_OFFICIAL_REPORTS_URL = (
    "https://www.parliament.gov.sg/parliamentary-business/official-reports"
)
_ORDER_PAPER_URL = "https://www.parliament.gov.sg/parliamentary-business/order-paper"
_BILLS_INTRODUCED_URL = (
    "https://www.parliament.gov.sg/parliamentary-business/bills-introduced"
)
_LEARNING_RESOURCES_URL = (
    "https://www.parliament.gov.sg/visit-learn/educational-resources"
)
_SPEECH_ORDINAL_PARAMETER = "s"
_SPEECH_ANCHOR_PARAMETER = "q"
_HOW_PARLIAMENT_WORKS_LINK_SLOT = "{link}"
_HOW_PARLIAMENT_WORKS_NOTE_SLOT = "{note}"
_HOW_PARLIAMENT_WORKS_NOTE_ID_PREFIX = "footnote-"
_HOW_PARLIAMENT_WORKS_NOTE_MARKER_NAME_SUFFIX = ", footnote"
_ACTIVE_MOBILITY_QUESTION_PATH = f"{REPORT_PATH_PREFIX}oral-answer-2079"
_ACTIVE_MOBILITY_STATEMENT_PATH = f"{REPORT_PATH_PREFIX}ministerial-statement-1196"
_DIVISIONS_PATH = "/divisions"
_BUDGETS_PATH = "/budgets"
# NOTE: the copy of app/src/routes/about.how-parliament-works.tsx, word for word; each paragraph and reading is its text with {link} where each of its links goes and {note} where each footnote marker goes, then its links as (address, words) and the number of its first footnote, each further {note} taking the next number
_HOW_PARLIAMENT_WORKS_PARLIAMENT_PARAGRAPHS = (
    (
        "Parliament makes laws, decides what the Government may spend, and holds the Government to account. Members of Parliament (MPs) debate these matters.",
        (),
        None,
    ),
)
_HOW_PARLIAMENT_WORKS_HANSARD_PARAGRAPHS = (
    (
        "The Hansard is the official written record of Parliament's debates. In Singapore, it is called the {link}. Its records go back to 1955, when Parliament was known as the Legislative Assembly. There were three elected Assemblies, chosen in 1955, 1959, and 1963. The Assembly elected in 1963 became the First Parliament in December 1965.",
        ((_OFFICIAL_REPORTS_URL, _OFFICIAL_REPORT_LABEL),),
        None,
    ),
    (
        "Parliament publishes a report for each sitting (a day Parliament meets) within seven working days. Before the sitting, it publishes the {link}, the day's agenda.",
        ((_ORDER_PAPER_URL, "Order Paper"),),
        None,
    ),
)
_HOW_PARLIAMENT_WORKS_MPS_INTRODUCTION = "There are three types of MP:"
_HOW_PARLIAMENT_WORKS_MP_TYPES = (
    "Elected MPs win seats at a general election or a by-election. Each represents a Single Member Constituency (SMC) or, as part of a team, a Group Representation Constituency (GRC). A GRC team includes at least one member of a minority community.",
    "Non-Constituency MPs (NCMPs) are opposition candidates who lost at the election. Seats go to the losing opposition candidates with the highest share of votes.",
    "Nominated MPs (NMPs) are appointed by the President to bring independent, non-partisan views to Parliament. A committee of Parliament selects the nominees.",
)
_HOW_PARLIAMENT_WORKS_MPS_PARAGRAPHS = (
    (
        "Elected MPs, including {link}, bring their constituents' concerns to Parliament.",
        (
            (
                f"{_PEOPLE_PATH}?{urlencode(((_PARLIAMENT_PARAMETER, _LATEST_MEMBERSHIP_PARLIAMENT_NUMBER),))}",
                "your MP",
            ),
        ),
        None,
    ),
    (
        "Under the Constitution, Ministers are appointed from among MPs. It does not rule out NCMPs or NMPs.{note}",
        (),
        1,
    ),
)
_HOW_PARLIAMENT_WORKS_LAWS_INTRODUCTION = (
    "A Bill is a proposed law. It goes through three readings in Parliament:"
)
_HOW_PARLIAMENT_WORKS_READINGS = (
    (
        "At the first reading, the Bill's title is read out without debate. Parliament publishes the text of Bills as first introduced on its {link} page.",
        ((_BILLS_INTRODUCED_URL, "Bills Introduced"),),
        None,
    ),
    (
        "At the second reading, MPs debate the Bill's main ideas. Parliament usually then forms a committee of all MPs to go through the Bill. Any MP can propose a change to the Bill's wording, called an amendment. The committee votes on each amendment.{note}",
        (),
        2,
    ),
    (
        "At the third reading, only minor corrections can be made to the Bill. Parliament then votes on whether to pass it.",
        (),
        None,
    ),
)
_HOW_PARLIAMENT_WORKS_LAWS_PARAGRAPHS = (
    (
        "{link} and {link} are examples of these stages.",
        (
            (
                f"{REPORT_PATH_PREFIX}bill-intro-205",
                "The Active Mobility Bill's first reading",
            ),
            (f"{REPORT_PATH_PREFIX}bill-281", "its later readings"),
        ),
        None,
    ),
    (
        "Most Bills are then referred to the Presidential Council for Minority Rights.{note} Once the President approves a Bill, it becomes an Act, as the Active Mobility Bill became {link}. An Act is published in the Government Gazette, the Government's official public register, and takes effect on publication or on the date stated there.",
        ((f"{ACT_PATH_PREFIX}AMA2017", "the Active Mobility Act 2017"),),
        3,
    ),
    (
        "An Act often sets out the main law and leaves some details to be filled in later, without passing a new Act. These details are called subsidiary legislation. The Active Mobility Bill, for example, left the speed limit on footpaths to subsidiary legislation. Ministers and government agencies make subsidiary legislation using powers given to them by an Act.",
        (),
        None,
    ),
    (
        "Subsidiary legislation doesn't go through the three readings, but some Acts require it to be presented to Parliament. It generally takes effect on publication in the Government Gazette, unless another date is provided. MPs can ask Ministers oral or written questions about it in Parliament. The Minister or agency that made it can also change or cancel it.",
        (),
        None,
    ),
)
_HOW_PARLIAMENT_WORKS_VOTING_PARAGRAPHS = (
    (
        'Parliament decides most matters by voice vote: MPs call out "Aye" (yes) or "No". The record does not name who voted which way.',
        (),
        None,
    ),
    (
        "If an MP disagrees with the announced result, they can call for a counted vote (Parliament calls this a division) with the support of at least four other MPs. A counted vote shows how each MP voted: Aye, No, or abstained (did not vote either way). An MP can also have their disagreement noted by name without calling for a count.",
        (),
        None,
    ),
    (
        "Constitutional amendments require a two-thirds majority at both the second and third readings. The presiding officer (usually the Speaker) therefore calls a counted vote even if no MP objects.",
        (),
        None,
    ),
    (
        "You can browse {link} on Open Hansard.",
        ((_DIVISIONS_PATH, "past recorded votes"),),
        None,
    ),
)
_HOW_PARLIAMENT_WORKS_SPENDING_PARAGRAPHS = (
    (
        "The Minister for Finance usually presents the annual Budget in February, before the financial year begins on 1 April. Parliament debates and votes on the Government's financial policy.",
        (),
        None,
    ),
    (
        "Parliament then sits as the Committee of Supply to consider and vote on each ministry's request for funds. An MP may, for example, {link} as a way to debate its work.",
        (
            (
                f"{REPORT_PATH_PREFIX}budget-1155",
                "propose a $100 cut to a ministry's budget",
            ),
        ),
        None,
    ),
    (
        "At the end, Parliament passes the Supply Bill, which sets how much each ministry may spend in the coming financial year.",
        (),
        None,
    ),
    (
        "After the Supply Bill passes, two select committees (the Estimates Committee{note} and the Public Accounts Committee{note}) review the Government's budget and spending.",
        (),
        4,
    ),
    (
        "You can browse {link} on Open Hansard.",
        ((_BUDGETS_PATH, "past Budgets"),),
        None,
    ),
)
_HOW_PARLIAMENT_WORKS_ACCOUNT_PARAGRAPHS = (
    (
        "MPs can hold the Government to account through questions and motions.",
        (),
        None,
    ),
    (
        "First, MPs ask Ministers questions about the Government's work. Question Time is the period at the start of most sittings when Ministers answer questions aloud and MPs can ask follow-up questions. MPs can also request written answers, which are published in the Official Report.",
        (),
        None,
    ),
    (
        "In November 2019, for example, one MP asked {link}. In reply, the Government {link}.",
        (
            (
                f"{_ACTIVE_MOBILITY_QUESTION_PATH}?{urlencode(((_SPEECH_ORDINAL_PARAMETER, 1), (_SPEECH_ANCHOR_PARAMETER, 'asked the minister for transport a what are')))}",
                "what the Ministry of Transport would do to make footpaths as safe as they were before personal mobility devices were allowed on them",
            ),
            (
                f"{_ACTIVE_MOBILITY_QUESTION_PATH}?{urlencode(((_SPEECH_ORDINAL_PARAMETER, 15), (_SPEECH_ANCHOR_PARAMETER, 'like france japan and many other countries we')))}",
                "announced that e-scooters would be banned from footpaths from the next day",
            ),
        ),
        None,
    ),
    (
        "MPs can also question a Minister after a ministerial statement. A Minister chooses when to make one, on a matter of public importance such as a Government policy or decision. MPs can ask for clarification, but cannot debate it.",
        (),
        None,
    ),
    (
        "In August 2019, for example, a ministerial statement announced {link}. MPs then asked {link}, and {link}.",
        (
            (
                f"{_ACTIVE_MOBILITY_STATEMENT_PATH}?{urlencode(((_SPEECH_ORDINAL_PARAMETER, 16), (_SPEECH_ANCHOR_PARAMETER, 'we will bring forward by six months the')))}",
                "an earlier deadline for personal mobility devices to meet a fire and electrical safety standard",
            ),
            (
                f"{_ACTIVE_MOBILITY_STATEMENT_PATH}?{urlencode(((_SPEECH_ORDINAL_PARAMETER, 52), (_SPEECH_ANCHOR_PARAMETER, 'mr speaker sir i thank the senior minister')))}",
                "whether more could be done about fires involving the devices",
            ),
            (
                f"{_ACTIVE_MOBILITY_STATEMENT_PATH}?{urlencode(((_SPEECH_ORDINAL_PARAMETER, 61), (_SPEECH_ANCHOR_PARAMETER, 'the other question i have for the senior')))}",
                "whether shops selling devices that failed the safety standard could be punished more heavily",
            ),
        ),
        None,
    ),
    (
        "Second, MPs can propose motions for Parliament to decide on. A motion is a proposal for Parliament to act or express an opinion. Through motions, Parliament can endorse or criticise Government policies, or express an opinion on other matters. During the debate, any MP can propose an amendment to the motion. Parliament votes on each amendment first, then on the motion.",
        (),
        None,
    ),
    (
        "In February 2013, for example, the Deputy Prime Minister proposed {link}. After five days of debate, Parliament {link}.",
        (
            (
                f"{REPORT_PATH_PREFIX}motion-86?{urlencode(((_SPEECH_ORDINAL_PARAMETER, 2), (_SPEECH_ANCHOR_PARAMETER, 'that this house endorses paper cmd 1 of')))}",
                "a motion to endorse a Government plan for Singapore's population",
            ),
            (
                f"{REPORT_PATH_PREFIX}motion-106?{urlencode(((_SPEECH_ORDINAL_PARAMETER, 174), (_SPEECH_ANCHOR_PARAMETER, 'there are 77 ayes 13 noes and one')))}",
                "amended the motion and agreed to it by 77 votes to 13",
            ),
        ),
        None,
    ),
)
_HOW_PARLIAMENT_WORKS_YOU_PARAGRAPHS = (
    (
        "Parliament's decisions shape the rules you live under and how public money is spent. If you walk or ride on footpaths, {link} concerns rules that affect you.",
        (
            (
                f"{REPORT_PATH_PREFIX}bill-428",
                "the debate on extending the ban to all motorised personal mobility devices",
            ),
        ),
        None,
    ),
    (
        "Parliament's {link} explain more about MPs and how laws are made.",
        ((_LEARNING_RESOURCES_URL, "learning resources"),),
        None,
    ),
    (
        "In all, the Hansard records what MPs asked, what Ministers said, and what Parliament decided.",
        (),
        None,
    ),
)
_HOW_PARLIAMENT_WORKS_NOTES = (
    (
        "By convention, Ministers are elected MPs from the party that forms the Government. NCMPs come from outside the Government, while NMPs cannot vote on Government spending Bills or a vote of no confidence, making either appointment highly unusual.",
        (),
    ),
    (
        "After the second reading, Parliament may send a Bill to a smaller group of MPs called a select committee instead of the committee of all MPs. It examines complex details or hears views from experts and others, can call witnesses and request documents, and reports back to Parliament.",
        (),
    ),
    (
        "Money Bills (covering only financial matters such as taxation, public spending, or Government loans) are exempt, as are Bills the Prime Minister certifies as urgent or concerning defence, security, public safety, peace, or good order. An urgent Bill must still go to the Presidential Council for Minority Rights after it becomes an Act.",
        (),
    ),
    (
        "The Estimates Committee examines the Government's budget. It looks for ways to reduce costs and improve how the Government works without changing its existing policies. It usually reports to Parliament later in the year. For example, in 2026, the committee {link}.",
        (
            (
                f"{REPORT_PATH_PREFIX}written-answer-na-24646",
                "called for clearer information on whether the Pioneer, Merdeka Generation, and Majulah Package Funds would have enough money",
            ),
        ),
    ),
    (
        "The Public Accounts Committee examines how the Government has spent public money. It reviews the findings of the Auditor-General's Office, which audits the Government's accounts. The committee can ask government agencies to explain problems and take steps to fix them. It usually reports to Parliament in January, before the next Budget. For example, Parliament heard in February 2020 that the committee had {link}.",
        (
            (
                f"{REPORT_PATH_PREFIX}budget-1298",
                "asked senior officials from four ministries to explain spending problems and how they would fix them",
            ),
        ),
    ),
)
_COVERAGE_NOTE = (
    "This is an unofficial, English-only archive of Singapore's "
    "parliamentary debates since 1955."
)
_SPEECH_MATCH_NOUN = "paragraph match"
_SPEECH_MATCHES_NOUN = "paragraph matches"
_SPEECH_NOUN = "paragraph"
_SPEECHES_NOUN = "paragraphs"
_REPORT_MATCH_NOUN = "report match"
_REPORT_MATCHES_NOUN = "report matches"
_REPORT_NOUN = "report"
_REPORTS_NOUN = "reports"
_PERSON_NOUN = "person"
_PEOPLE_NOUN = "people"
_ACT_NOUN = "Act"
_ACTS_NOUN = "Acts"
_MORE_THAN_PREFIX = "more than"
_NO_SPEECH_MATCHES_NOTE = (
    "No paragraph matches. Every word must appear in the same paragraph. "
    'Try using fewer words. Common words like "the" are ignored.'
)
_NO_SPEECH_MATCHES_OPERATOR_WORDS_NOTE = (
    'No paragraph matches. Try using fewer words. Common words like "the" are ignored.'
)
_NO_SPEECHES_NOTE = "No paragraphs. Try a wider date range or another Parliament."
_NO_REPORT_MATCHES_NOTE = (
    'No report matches. Try using fewer words. Common words like "the" are ignored.'
)
_NO_REPORTS_NOTE = "No reports. Try a wider date range or another Parliament."
_REPORT_MATCHES_LINK_TEXT = "Report matches"
_REPORTS_LINK_TEXT = "Reports"
_SPEECH_MATCHES_LINK_TEXT = "Paragraph matches"
_SPEECHES_LINK_TEXT = "Paragraphs"
_NEXT_PAGE_LINK_TEXT = "Next page"
_SEARCH_BUSY_NOTE = (
    "Search is busy. Too many searches are running. Try again in a moment."
)
_SEARCH_RATE_LIMITED_NOTE = (
    "Search limit reached. Devices on the same home or office network share "
    "this limit. Try again in a minute."
)
_SEARCH_TIMED_OUT_NOTE = (
    "The search took too long. Choose a Type, or set From and To dates to "
    "search a shorter period."
)
_SEARCH_TOO_MANY_ALTERNATIVES_NOTE = (
    "Use fewer words with OR. Remove some of the words or phrases joined by OR "
    "and search again."
)
_SEARCH_CONNECTOR_WITHOUT_OPERAND_NOTE = (
    "Add a word on each side. Put a word or phrase on each side of /3 or /p. "
    "To leave out a pair, put NOT, %, or - before the first word only, as in "
    "NOT income /3 tax."
)
_SEARCH_WILDCARD_ROOT_TOO_SHORT_NOTE = (
    "Type more letters before the wildcard. "
    f"Type at least {MIN_WILDCARD_ROOT_LETTER_COUNT} letters before the wildcard mark."
)
_SEARCH_TOO_MANY_DISTANCE_CHECKS_NOTE = (
    "Make this search simpler. Use smaller numbers in shortcuts such as /3, or "
    "fewer words joined by OR. You can also use /p to find words in the same "
    "paragraph."
)
_SEARCH_WILDCARD_IN_NEGATED_PROXIMITY_NOTE = (
    "Type the words in full. When you leave out words joined by a shortcut such "
    "as /3 (using NOT, %, or -), type each word in full without *, !, or ?."
)
_SEARCH_EXCLUDED_WORDS_ONLY_NOTE = (
    "Add a word to search for. A minus sign, NOT, or % leaves out a word. "
    "On Paragraph matches, you can choose a person or constituency filter "
    "instead of adding a word."
)
_SEARCH_CONSTITUENCY_NOT_FOUND_NOTE_PREFIX = "No constituency called"
_SEARCH_CONSTITUENCY_NOT_FOUND_NOTE = (
    "Check the spelling. A constituency can be listed under another name "
    "after its boundaries change."
)
_SEARCH_ACT_NOT_FOUND_NOTE_PREFIX = "No Act has the code"
_SEARCH_ACT_NOT_FOUND_NOTE = "Check the address, or find the Act in the list of Acts."
_SEARCH_MINISTRY_NOT_FOUND_NOTE_PREFIX = "No ministry matches"
_SEARCH_MINISTRY_NOT_FOUND_NOTE = (
    "Check the address, or find the ministry in the list of ministries."
)
_SEARCH_PERSON_NOT_FOUND_NOTE = (
    "No person matches this address. "
    "Check the address, or find the person in the list of people."
)
_SEARCH_FAILED_NOTE = "Couldn't run the search."


class _SearchTab(StrEnum):
    TITLES = "titles"
    REPORTS = "reports"


class _SearchPageParameters(BaseModel):
    # NOTE: the app trims the words and the seat before it asks the API, which does not
    model_config = ConfigDict(str_strip_whitespace=True)

    query: str = Field(
        default="",
        alias="q",
        max_length=MAX_SEARCH_QUERY_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
    )
    parliament_number: Optional[int] = Field(
        default=None, alias="parliament", ge=0, le=MAX_INTEGER_COLUMN_VALUE
    )
    date_from: Optional[date] = Field(
        default=None, alias="from", ge=EARLIEST_SEARCH_DATE, le=LATEST_SEARCH_DATE
    )
    date_to: Optional[date] = Field(
        default=None, alias="to", ge=EARLIEST_SEARCH_DATE, le=LATEST_SEARCH_DATE
    )
    report_type: Optional[SearchReportType] = Field(default=None, alias="type")
    person_id: Optional[int] = Field(
        default=None, alias="person", ge=1, le=MAX_INTEGER_COLUMN_VALUE
    )
    is_asked: bool = Field(default=False, alias="asked")
    constituency: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=MAX_CONSTITUENCY_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
    )
    act_sso_code: Optional[str] = Field(
        default=None,
        alias="act",
        max_length=MAX_ACT_SSO_CODE_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
    )
    ministry_slug: Optional[str] = Field(
        default=None,
        alias="ministry",
        max_length=MAX_MINISTRY_SLUG_LENGTH,
        pattern=NO_NUL_BYTE_PATTERN,
    )
    sort: Optional[SearchSort] = None
    page: int = Field(default=1, ge=1, le=search_service.MAX_SEARCH_PAGE)


def _get_column_note_text(
    column_start: int, column_note: ColumnNote, column_suggested: Optional[int]
) -> str:
    if column_note == ColumnNote.LIKELY_MISPRINT:
        if column_suggested is None:
            return _LIKELY_MISPRINT_NOTE.format(column_start=column_start)
        return _LIKELY_MISPRINT_SUGGESTED_NOTE.format(
            column_start=column_start, column_suggested=column_suggested
        )
    if column_note == ColumnNote.SPEAKER_NAMED_IN_COLUMN_BEFORE:
        return _SPEAKER_NAMED_IN_COLUMN_BEFORE_NOTE.format(column_start=column_start)
    return _PRINTED_WITH_L_FOR_1_NOTE


def _is_column_marker_repeated(
    speech: SpeechData, previous_column_speech: Optional[SpeechData]
) -> bool:
    return (
        previous_column_speech is not None
        and previous_column_speech.column_start == speech.column_start
        and previous_column_speech.column_note == speech.column_note
    )


def _get_column_marker_html(
    speech: SpeechData, previous_column_speech: Optional[SpeechData]
) -> str:
    if speech.column_start is None:
        return ""
    if _is_column_marker_repeated(speech, previous_column_speech):
        return ""
    if speech.column_note is None:
        return f"<p>col. {speech.column_start}</p>{_LINE_SEPARATOR}"
    note_text = _get_column_note_text(
        speech.column_start, speech.column_note, speech.column_suggested
    )
    return f"<p>col. {speech.column_start}<br>{escape(note_text)}</p>{_LINE_SEPARATOR}"


def _get_speaker_label_html(speech: SpeechData) -> str:
    if speech.person_id is None:
        return escape(speech.speaker_label)
    return (
        f'<a href="{_PEOPLE_PATH}/{speech.person_id}-{escape(speech.person_slug)}">'
        f"{escape(speech.speaker_label)}</a>"
    )


def _get_language_note_html(speech: SpeechData) -> str:
    if speech.language_note is None:
        return ""
    return f"(<em>{escape(speech.language_note)}</em>)"


def _get_paragraph_html(
    speech: SpeechData,
    previous_speaker_label: str,
    previous_column_speech: Optional[SpeechData],
) -> str:
    column_marker = _get_column_marker_html(speech, previous_column_speech)
    paragraph_start = f'{column_marker}<p id="s{speech.ordinal}">'
    language_note = _get_language_note_html(speech)
    if (
        speech.speaker_label == _NO_SPEAKER_LABEL
        or speech.speaker_label == previous_speaker_label
    ):
        if speech.language_note is None:
            return f"{paragraph_start}{escape(speech.transcript)}</p>"
        return f"{paragraph_start}{language_note}: {escape(speech.transcript)}</p>"
    spaced_language_note = f" {language_note}" if language_note else ""
    return (
        f"{paragraph_start}<strong>{_get_speaker_label_html(speech)}</strong>"
        f"{spaced_language_note}: {escape(speech.transcript)}</p>"
    )


def _get_report_citation_html(report: GetReportResponse) -> str:
    citation_title = (
        _LEGISLATIVE_ASSEMBLY_CITATION_TITLE
        if report.parliament_number == _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
        else _PARLIAMENT_CITATION_TITLE
    )
    citation = (
        f"{citation_title} ({get_sitting_date_label(report.sitting_date)}) "
        f"vol {report.volume_number}"
    )
    column_citation = get_column_citation(report.column_start, report.column_end)
    if column_citation == _NO_COLUMN_CITATION:
        return f"<p>{escape(citation)}. {_NO_COLUMNS_NOTE}</p>"
    return f"<p>{escape(citation)}{column_citation}</p>"


def _get_previous_column_speeches(
    speeches: list[SpeechData],
) -> list[Optional[SpeechData]]:
    previous_column_speeches: list[Optional[SpeechData]] = []
    previous_column_speech: Optional[SpeechData] = None
    for speech in speeches:
        previous_column_speeches.append(previous_column_speech)
        if speech.column_start is not None:
            previous_column_speech = speech
    return previous_column_speeches


def _get_table_row_html(row: list[str], cell_tag: str) -> str:
    cells = "".join(f"<{cell_tag}>{escape(cell)}</{cell_tag}>" for cell in row)
    return f"<tr>{cells}</tr>"


def _get_table_html(table: TypedTableData) -> str:
    header_rows = "".join(_get_table_row_html(row, "th") for row in table.header_rows)
    body_rows = "".join(_get_table_row_html(row, "td") for row in table.body_rows)
    head = f"<thead>{header_rows}</thead>" if table.header_rows else ""
    return f"<table>{head}<tbody>{body_rows}</tbody></table>"


def _get_typed_table_html(table: TypedTableData, kind: PictureKind) -> list[str]:
    caption = (
        [f"<p>{escape(table.caption)}</p>"] if table.caption != _NO_CAPTION else []
    )
    if kind == PictureKind.DIVISION_LIST:
        names = "".join(f"<li>{escape(row[0])}</li>" for row in table.body_rows)
        return [*caption, f"<ul>{names}</ul>"]
    if kind == PictureKind.TEXT:
        return [f"<p>{escape(row[0])}</p>" for row in table.body_rows]
    notes = [f"<p>{escape(note)}</p>" for note in table.notes]
    return [*caption, _get_table_html(table), *notes]


def _get_picture_html(report_slug: str, picture: ReportPictureData) -> list[str]:
    address = escape(
        f"/api/reports/{quote(report_slug, safe=_PICTURE_SLUG_SAFE_CHARACTERS)}"
        f"/pictures/{picture.sha256}"
    )
    if picture.typed_copy is None:
        return [f'<img src="{address}" alt="{_PICTURE_ALT_TEXT}">']
    heading = (
        [f"<p>{escape(picture.typed_copy.heading)}</p>"]
        if (picture.typed_copy.heading != _NO_HEADING)
        else []
    )
    return [
        *heading,
        *[
            block
            for table in picture.typed_copy.tables
            for block in _get_typed_table_html(table, picture.kind)
        ],
        f'<p><a href="{address}">source</a></p>',
    ]


def _get_paragraphs_with_pictures_html(
    report: GetReportResponse, paragraphs: list[str]
) -> list[str]:
    placed_ordinals = {_BEFORE_FIRST_PARAGRAPH_ORDINAL} | {
        speech.ordinal for speech in report.speeches
    }
    ordinal_to_pictures: dict[Optional[int], list[str]] = {}
    for picture in report.pictures:
        follows_ordinal = (
            picture.follows_ordinal
            if picture.follows_ordinal in placed_ordinals
            else None
        )
        ordinal_to_pictures.setdefault(follows_ordinal, []).extend(
            _get_picture_html(report.report_slug, picture)
        )
    blocks = list(ordinal_to_pictures.get(_BEFORE_FIRST_PARAGRAPH_ORDINAL, []))
    for speech, paragraph in zip(report.speeches, paragraphs):
        blocks.append(paragraph)
        blocks.extend(ordinal_to_pictures.get(speech.ordinal, []))
    return [*blocks, *ordinal_to_pictures.get(None, [])]


# NOTE: the same words as REPORT_LINK_RELATION_LABELS in app/src/constants/reports/constants.ts; a continuation prints no line, so it has no label here
def _get_report_link_label(relation: ReportLinkRelation) -> str:
    if relation == ReportLinkRelation.REFERS_TO:
        return "Answered in"
    if relation == ReportLinkRelation.REFERS_TO_CORRECTED_BY:
        return "That report corrected by"
    if relation == ReportLinkRelation.CORRECTED_BY:
        return "Corrected by"
    return "Corrects"


def _get_report_title_link_html(report_slug: str, title: str) -> str:
    return f'<a href="{escape(get_report_path(report_slug))}">{escape(title)}</a>'


def _get_report_header_link_lines(
    links: list[ReportLinkData], report_type: str
) -> list[str]:
    header_relation_groups = (
        _QUESTION_HEADER_LINK_RELATION_GROUPS
        if is_parliamentary_question(report_type)
        else _HEADER_LINK_RELATION_GROUPS
    )
    return [
        f"<p>{_get_report_link_label(link.relation)} "
        f"{_get_report_title_link_html(link.report_slug, link.title)}</p>"
        for relation_group in header_relation_groups
        for link in links
        if link.relation in relation_group
    ]


def _get_search_result_link_lines_html(report_links: list[ReportLinkLineData]) -> str:
    return "".join(
        f"<br>{_get_report_link_label(report_link.relation)}: "
        f"{_get_report_title_link_html(report_link.report_slug, report_link.title)}"
        for report_link in report_links
    )


def _get_report_budget_head_lines(report: GetReportResponse) -> list[str]:
    if report.budget_financial_year is None or report.budget_head_code is None:
        return []
    budget_head_path = get_budget_head_path(
        report.budget_financial_year, report.budget_head_code
    )
    return [f"<p>{_get_link_html(budget_head_path, _BUDGET_HEAD_ONE_SUM_HEADING)}</p>"]


def _get_report_html(
    report: GetReportResponse,
    links: list[ReportLinkData],
) -> str:
    previous_speaker_labels = [
        _NO_SPEAKER_LABEL,
        *[speech.speaker_label for speech in report.speeches],
    ]
    previous_column_speeches = _get_previous_column_speeches(report.speeches)
    paragraphs = [
        _get_paragraph_html(speech, previous_speaker_label, previous_column_speech)
        for speech, previous_speaker_label, previous_column_speech in zip(
            report.speeches, previous_speaker_labels, previous_column_speeches
        )
    ]
    subtitle_paragraphs = (
        [] if report.subtitle == _NO_SUBTITLE else [f"<p>{escape(report.subtitle)}</p>"]
    )
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(report.title)}</h1>",
            *subtitle_paragraphs,
            f'<p><time datetime="{escape(report.sitting_date.isoformat())}">'
            f"{escape(get_sitting_date_label(report.sitting_date))}</time></p>",
            _get_report_citation_html(report),
            *_get_report_header_link_lines(links, report.report_type),
            *_get_report_budget_head_lines(report),
            f'<p>Source: <a href="{escape(report.official_record_url)}">'
            f"{_SOURCE_NAME}, {escape(get_sitting_date_label(report.sitting_date))}"
            f"</a>. {_NOT_OFFICIAL_NOTE}</p>",
            *_get_paragraphs_with_pictures_html(report, paragraphs),
            "</main>",
        ]
    )


def _get_parliament_label(parliament_number: int) -> str:
    if parliament_number == _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER:
        return _LEGISLATIVE_ASSEMBLY_LABEL
    return f"Parliament {parliament_number}"


def _get_legislative_assembly_label(
    first_sitting_date: date, last_sitting_date: date
) -> str:
    return (
        f"{_LEGISLATIVE_ASSEMBLY_LABEL} "
        f"({first_sitting_date.year}{_DATE_RANGE_SEPARATOR}{last_sitting_date.year})"
    )


def _get_election_year_to_legislative_assembly_label(
    legislative_assemblies: list[LegislativeAssemblyData],
) -> dict[int, str]:
    return {
        legislative_assembly.election_year: _get_legislative_assembly_label(
            legislative_assembly.first_sitting_date,
            legislative_assembly.last_sitting_date,
        )
        for legislative_assembly in legislative_assemblies
    }


def _get_membership_label(
    parliament_number: int,
    legislative_assembly_election_year: Optional[int],
    election_year_to_legislative_assembly_label: dict[int, str],
) -> str:
    if legislative_assembly_election_year is None:
        return _get_parliament_label(parliament_number)
    return election_year_to_legislative_assembly_label[
        legislative_assembly_election_year
    ]


def _get_sitting_item_html(sitting: SittingData) -> str:
    return (
        f'<li><a href="{SITTING_PATH_PREFIX}{escape(sitting.sitting_date.isoformat())}">'
        f"{escape(get_sitting_date_label(sitting.sitting_date))}</a></li>"
    )


def _get_search_example_url(site_url: Optional[str]) -> str:
    if site_url is None:
        return _SEARCH_EXAMPLE_PATH
    return f"{site_url.rstrip(URL_SEPARATOR)}{_SEARCH_EXAMPLE_PATH}"


def _get_parliament_item_htmls(
    parliament: ParliamentData, legislative_assemblies: list[LegislativeAssemblyData]
) -> list[str]:
    if parliament.parliament_number == _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER:
        return [
            f'<li><a href="/sittings?{_ASSEMBLY_PARAMETER}={escape(str(legislative_assembly.election_year))}">'
            f"{escape(_get_legislative_assembly_label(legislative_assembly.first_sitting_date, legislative_assembly.last_sitting_date))}</a></li>"
            for legislative_assembly in legislative_assemblies
        ]
    return [
        f'<li><a href="/sittings?parliament={escape(str(parliament.parliament_number))}">'
        f"{escape(_get_parliament_label(parliament.parliament_number))}</a></li>"
    ]


def _get_home_html(
    title: str,
    search_example_url: str,
    parliaments: list[ParliamentData],
    legislative_assemblies: list[LegislativeAssemblyData],
    recent_sittings: list[SittingData],
) -> str:
    parliament_items = [
        parliament_item
        for parliament in parliaments
        for parliament_item in _get_parliament_item_htmls(
            parliament, legislative_assemblies
        )
    ]
    sitting_items = [_get_sitting_item_html(sitting) for sitting in recent_sittings]
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(title)}</h1>",
            f"<p>{escape(_HOME_DESCRIPTION)}</p>",
            f"<p>Search: {escape(search_example_url)}</p>",
            _SEARCH_FORM_HTML,
            f'<p><a href="{_PEOPLE_PATH}">{_PEOPLE_LINK_TEXT}</a></p>',
            f'<p><a href="{_ACTS_PATH}">{_ACTS_TITLE}</a></p>',
            f'<p><a href="{_MINISTRIES_PATH}">{_MINISTRIES_TITLE}</a></p>',
            f'<p><a href="{_ORGANISATIONS_PATH}">{_ORGANISATIONS_TITLE}</a></p>',
            f'<p><a href="{_AI_ASSISTANTS_PATH}">{_AI_ASSISTANTS_LABEL}</a></p>',
            f'<p><a href="{_API_DOCS_PATH}">{_API_DOCS_LABEL}</a></p>',
            f"<h2>{_PARLIAMENTS_HEADING}</h2>",
            "<ul>",
            *parliament_items,
            "</ul>",
            f"<h2>{_RECENT_SITTINGS_HEADING}</h2>",
            "<ul>",
            *sitting_items,
            "</ul>",
            "</main>",
        ]
    )


def _get_parliament_sittings_html(
    title: str, heading: str, sittings: list[SittingData]
) -> str:
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(title)}</h1>",
            f"<h2>{escape(heading)}</h2>",
            "<ul>",
            *[_get_sitting_item_html(sitting) for sitting in sittings],
            "</ul>",
            "</main>",
        ]
    )


def _get_person_link_html(person: SittingPersonData) -> str:
    return (
        f'<a href="{_PEOPLE_PATH}/{person.person_id}-{escape(person.person_slug)}">'
        f"{escape(person.person_name)}</a>"
    )


def _get_name_list_separator(index: int, count: int) -> str:
    if index == 0:
        return ""
    if index == count - 1:
        return (
            _NAME_LIST_OXFORD_LAST_SEPARATOR
            if count >= _OXFORD_COMMA_NAME_COUNT
            else _NAME_LIST_LAST_SEPARATOR
        )
    return _NAME_LIST_SEPARATOR


def _get_asker_names_html(askers: list[SittingPersonData]) -> str:
    return "".join(
        f"{_get_name_list_separator(index, len(askers))}{_get_person_link_html(asker)}"
        for index, asker in enumerate(askers)
    )


def _get_sitting_report_type_line_html(
    report: SittingReportData, people: SittingReportPeopleData
) -> str:
    type_label = escape(get_report_type_label(report.report_type))
    if people.askers != []:
        return f"{type_label}. Asked by {_get_asker_names_html(people.askers)}."
    if people.first_speaker is not None:
        return (
            f"{type_label}. {_get_person_link_html(people.first_speaker)} spoke first."
        )
    return f"{type_label}."


def _get_sitting_report_item_html(
    report: SittingReportData,
    report_slug_to_people: dict[str, SittingReportPeopleData],
) -> str:
    report_link = (
        f'<a href="{REPORT_PATH_PREFIX}{escape(quote(report.report_slug, safe=NO_SAFE_CHARACTERS))}">'
        f"{escape(report.title)}</a>"
    )
    subtitle_lines = (
        [] if report.subtitle == _NO_SUBTITLE else [escape(report.subtitle)]
    )
    type_line = _get_sitting_report_type_line_html(
        report,
        report_slug_to_people.get(
            report.report_slug, SittingReportPeopleData(askers=[], first_speaker=None)
        ),
    )
    return f"<li>{'<br>'.join([report_link, *subtitle_lines, type_line])}</li>"


def _get_sitting_html(
    sitting: GetSittingResponse,
    report_slug_to_people: dict[str, SittingReportPeopleData],
    minutes_file_url: Optional[str],
) -> str:
    minutes_lines = (
        []
        if minutes_file_url is None
        else [f"<p>{_get_link_html(minutes_file_url, _MINUTES_LINK_TEXT)}</p>"]
    )
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{_SITTING_TITLE_PREFIX} "
            f'<time datetime="{escape(sitting.sitting_date.isoformat())}">'
            f"{escape(get_sitting_date_label(sitting.sitting_date))}</time></h1>",
            *minutes_lines,
            "<ul>",
            *[
                _get_sitting_report_item_html(report, report_slug_to_people)
                for report in sitting.reports
            ],
            "</ul>",
            "</main>",
        ]
    )


def _get_link_html(href: str, text: str) -> str:
    return f'<a href="{escape(href)}">{escape(text)}</a>'


def _get_link_item_html(href: str, text: str) -> str:
    return f"<li>{_get_link_html(href, text)}</li>"


# NOTE: Cloudflare rewrites a bare address into "[email protected]" and a script unless email_off markers wrap it, and a crawler reads the rewrite as the address
def _get_email_link_html(contact_email: str) -> str:
    link_html = _get_link_html(f"mailto:{contact_email}", contact_email)
    return f"<!--email_off-->{link_html}<!--/email_off-->"


def _get_orientation_lines() -> list[str]:
    return [
        f'<p lang="ms">{escape(_ORIENTATION_MALAY)}</p>',
        f'<p lang="zh">{escape(_ORIENTATION_CHINESE)}</p>',
        f'<p lang="ta">{escape(_ORIENTATION_TAMIL)}</p>',
    ]


def _get_about_closing_html(contact_email: Optional[str]) -> str:
    owner_sentence_html = (
        f"{escape(_ABOUT_CLOSING_GREETING)}"
        f"{_get_link_html(_OWNER_SITE_URL, _ABOUT_CLOSING_OWNER_NAME)}"
        f"{escape(_ABOUT_CLOSING_STATEMENT)}"
    )
    if contact_email is None:
        return f"<p>{owner_sentence_html}</p>"
    return (
        f"<p>{owner_sentence_html}{escape(_ABOUT_CLOSING_EMAIL_PREFIX)}"
        f"{_get_email_link_html(contact_email)}.</p>"
    )


def _get_about_html(contact_email: Optional[str]) -> str:
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(_ABOUT_TITLE)}</h1>",
            f"<p>{escape(_ABOUT_INTRODUCTION)}</p>",
            *_get_orientation_lines(),
            "<h2>Parliament</h2>",
            "<ul>",
            _get_link_item_html(
                _HOW_PARLIAMENT_WORKS_PATH, _HOW_PARLIAMENT_WORKS_LABEL
            ),
            _get_link_item_html(_OFFICIAL_RECORD_SEARCH_URL, _OFFICIAL_REPORT_LABEL),
            "</ul>",
            "<h2>The site</h2>",
            "<ul>",
            _get_link_item_html(_COVERAGE_PATH, _COVERAGE_LABEL),
            _get_link_item_html(_POLICIES_PATH, _POLICIES_LABEL),
            _get_link_item_html(_CHANGES_PATH, _CHANGES_LABEL),
            _get_link_item_html(_AI_ASSISTANTS_PATH, _AI_ASSISTANTS_LABEL),
            _get_link_item_html(_SUPPORT_PATH, _SUPPORT_LINK_TEXT),
            _get_link_item_html(_SOURCE_CODE_URL, _GITHUB_LABEL),
            _get_link_item_html(_API_DOCS_PATH, _API_DOCS_LABEL),
            "</ul>",
            _get_about_closing_html(contact_email),
            "</main>",
        ]
    )


def _get_paragraph_lines(paragraphs: tuple[str, ...]) -> list[str]:
    return [f"<p>{escape(paragraph)}</p>" for paragraph in paragraphs]


def _get_list_lines(items: tuple[str, ...]) -> list[str]:
    return ["<ul>", *[f"<li>{escape(item)}</li>" for item in items], "</ul>"]


def _get_ordered_list_lines(items: tuple[str, ...]) -> list[str]:
    return ["<ol>", *[f"<li>{escape(item)}</li>" for item in items], "</ol>"]


def _get_mcp_address(site_url: Optional[str]) -> str:
    if site_url is None:
        return _AI_ASSISTANTS_MCP_PATH
    return f"{site_url.rstrip(URL_SEPARATOR)}{_AI_ASSISTANTS_MCP_PATH}"


def _get_ai_assistants_claude_step_lines() -> list[str]:
    directory_link_html = _get_link_html(
        _AI_ASSISTANTS_CLAUDE_DIRECTORY_URL, _AI_ASSISTANTS_CLAUDE_DIRECTORY_LABEL
    )
    return [
        "<ol>",
        f"<li>{escape(_AI_ASSISTANTS_CLAUDE_DIRECTORY_PREFIX)}{directory_link_html}.</li>",
        *[
            f"<li>{escape(step)}</li>"
            for step in _AI_ASSISTANTS_CLAUDE_STEPS_AFTER_DIRECTORY
        ],
        "</ol>",
    ]


def _get_ai_assistants_html(site_url: Optional[str]) -> str:
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(_AI_ASSISTANTS_LABEL)}</h1>",
            f"<p>{escape(_AI_ASSISTANTS_INTRODUCTION)}</p>",
            "<h2>Connection address</h2>",
            f"<p><code>{escape(_get_mcp_address(site_url))}</code></p>",
            f"<p>{escape(_AI_ASSISTANTS_ADDRESS_NOTE)}</p>",
            "<h2>Connect an assistant</h2>",
            "<h3>Claude</h3>",
            *_get_ai_assistants_claude_step_lines(),
            f"<p>{escape(_AI_ASSISTANTS_CLAUDE_NOTE)}</p>",
            "<h3>ChatGPT</h3>",
            *_get_ordered_list_lines(_AI_ASSISTANTS_CHATGPT_STEPS),
            f"<p>{escape(_AI_ASSISTANTS_CHATGPT_NOTE)}</p>",
            "<h3>Harvey</h3>",
            f"<p>{escape(_AI_ASSISTANTS_HARVEY_INTRODUCTION)}</p>",
            *_get_ordered_list_lines(_AI_ASSISTANTS_HARVEY_STEPS),
            f"<p>{escape(_AI_ASSISTANTS_HARVEY_NOTE)}</p>",
            _get_policies_link_paragraph_html(
                _AI_ASSISTANTS_PRIVACY_PREFIX,
                _get_link_html(_AI_ASSISTANTS_POLICIES_PRIVACY_PATH, _POLICIES_LABEL),
                _AI_ASSISTANTS_PRIVACY_SUFFIX,
            ),
            _get_policies_link_paragraph_html(
                _AI_ASSISTANTS_DEVELOPER_PREFIX,
                _get_link_html(_API_DOCS_PATH, _API_DOCS_LABEL),
                _AI_ASSISTANTS_DEVELOPER_SUFFIX,
            ),
            "<h2>What the assistant can look up</h2>",
            f"<p>{escape(_AI_ASSISTANTS_LOOK_UP_INTRODUCTION)}</p>",
            *_get_list_lines(_AI_ASSISTANTS_LOOK_UP_ITEMS),
            *_get_paragraph_lines(_AI_ASSISTANTS_LIMIT_PARAGRAPHS),
            "<h2>Example prompts</h2>",
            f"<p>{escape(_AI_ASSISTANTS_PROMPTS_INTRODUCTION)}</p>",
            *_get_list_lines(_AI_ASSISTANTS_EXAMPLE_PROMPTS),
            f"<p>{escape(_LAST_REVISED_PREFIX)}"
            f"{escape(get_sitting_date_label(_AI_ASSISTANTS_LAST_REVISED_DATE))}.</p>",
            "</main>",
        ]
    )


def _get_policies_link_paragraph_html(prefix: str, link_html: str, suffix: str) -> str:
    return f"<p>{escape(prefix)}{link_html}{escape(suffix)}</p>"


def _get_policies_report_an_error_html(contact_email: Optional[str]) -> str:
    form_link_html = _get_link_html(
        _POLICIES_REPORT_ERROR_FORM_URL, _POLICIES_ERRORS_FORM_LABEL
    )
    if contact_email is None:
        return f"<p>{escape(_POLICIES_ERRORS_REPORT_PREFIX)}{form_link_html}.</p>"
    return (
        f"<p>{escape(_POLICIES_ERRORS_REPORT_PREFIX)}"
        f"{escape(_POLICIES_ERRORS_REPORT_BUTTON)}"
        f"{form_link_html}"
        f"{escape(_POLICIES_ERRORS_EMAIL_PREFIX)}"
        f"{_get_email_link_html(contact_email)}.</p>"
    )


def _get_policies_removal_introduction_html(contact_email: Optional[str]) -> str:
    if contact_email is None:
        return f"<p>{escape(_POLICIES_REMOVAL_INTRODUCTION)}</p>"
    return (
        f"<p>{escape(_POLICIES_REMOVAL_INTRODUCTION)} "
        f"{escape(_POLICIES_REMOVAL_EMAIL_PREFIX)}"
        f"{_get_email_link_html(contact_email)}"
        f"{escape(_POLICIES_REMOVAL_EMAIL_SUFFIX)}</p>"
    )


def _get_policies_accessibility_email_lines(contact_email: Optional[str]) -> list[str]:
    if contact_email is None:
        return []
    return [
        f"<p>{escape(_POLICIES_ACCESSIBILITY_EMAIL_PREFIX)}"
        f"{_get_email_link_html(contact_email)}.</p>"
    ]


def _get_policies_privacy_counting_lines(is_analytics_enabled: bool) -> list[str]:
    if not is_analytics_enabled:
        return []
    return [
        _get_policies_link_paragraph_html(
            _POLICIES_PRIVACY_COUNTING_PREFIX,
            _get_link_html(_POLICIES_GOATCOUNTER_URL, _POLICIES_PRIVACY_COUNTING_LABEL),
            _POLICIES_PRIVACY_COUNTING_SUFFIX,
        ),
        f"<p>{escape(_POLICIES_PRIVACY_LAST_VISIT_PARAGRAPH)}</p>",
    ]


def _get_policies_html(contact_email: Optional[str], is_analytics_enabled: bool) -> str:
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(_POLICIES_TITLE)}</h1>",
            "<h2>Why I built it</h2>",
            *_get_paragraph_lines(_POLICIES_WHY_PARAGRAPHS),
            "<h2>Leaving the conclusions to you</h2>",
            f"<p>{escape(_POLICIES_CONCLUSIONS_PARAGRAPH)}</p>",
            "<h2>Parliament's text</h2>",
            *_get_paragraph_lines(_POLICIES_WHOSE_PARAGRAPHS),
            "<h2>Names, constituencies, and parties</h2>",
            *_get_paragraph_lines(_POLICIES_NAMES_PARAGRAPHS),
            "<h2>Errors and corrections</h2>",
            f"<p>{escape(_POLICIES_ERRORS_PARAGRAPH)}</p>",
            f"<p>{escape(_POLICIES_ERRORS_LOG_PREFIX)}"
            f"{_get_link_html(_CORRECTIONS_LOG_URL, _POLICIES_ERRORS_LOG_LABEL)}"
            f"{escape(_POLICIES_ERRORS_LOG_SUFFIX)}"
            f"{_get_link_html(_POLICIES_COVERAGE_ATTRIBUTION_PATH, _POLICIES_ERRORS_COVERAGE_LABEL)}"
            f"{escape(_POLICIES_ERRORS_COVERAGE_SUFFIX)}</p>",
            _get_policies_report_an_error_html(contact_email),
            "<h2>Citing the record</h2>",
            f"<p>{escape(_POLICIES_CITING_PARAGRAPH)}</p>",
            _get_policies_link_paragraph_html(
                _POLICIES_CITING_COLUMN_PREFIX,
                _get_link_html(_OFFICIAL_RECORD_SEARCH_URL, _OFFICIAL_REPORT_LABEL),
                _POLICIES_CITING_COLUMN_SUFFIX,
            ),
            "<h2>Linking to the site</h2>",
            *_get_paragraph_lines(_POLICIES_LINKING_PARAGRAPHS),
            "<h2>Removing a report</h2>",
            _get_policies_removal_introduction_html(contact_email),
            *_get_paragraph_lines(_POLICIES_REMOVAL_TAKEDOWN_PARAGRAPHS),
            "<h2>Automated access</h2>",
            f"<p>{escape(_POLICIES_ACCESS_RATE_PREFIX)}"
            f"{_get_link_html(_API_DOCS_PATH, _POLICIES_ACCESS_RATE_API_LABEL)}"
            f"{escape(_POLICIES_ACCESS_RATE_SUFFIX)}"
            f"<!--email_off--><code>{escape(_POLICIES_ACCESS_RATE_EXAMPLE)}</code>"
            "<!--/email_off-->.</p>",
            "<h2>Who runs the site</h2>",
            *_get_paragraph_lines(_POLICIES_WHO_RUNS_PARAGRAPHS),
            "<h2>Accessibility</h2>",
            f"<p>{escape(_POLICIES_ACCESSIBILITY_PARAGRAPH)}</p>",
            *_get_policies_accessibility_email_lines(contact_email),
            "<h2>Privacy</h2>",
            f"<p>{escape(_POLICIES_PRIVACY_COOKIES_PARAGRAPH)}</p>",
            *_get_policies_privacy_counting_lines(is_analytics_enabled),
            f"<p>{escape(_LAST_REVISED_PREFIX)}"
            f"{escape(get_sitting_date_label(_POLICIES_LAST_REVISED_DATE))}.</p>",
            "</main>",
        ]
    )


def _get_how_parliament_works_note_id(footnote_number: int) -> str:
    return f"{_HOW_PARLIAMENT_WORKS_NOTE_ID_PREFIX}{footnote_number}"


def _get_how_parliament_works_note_ref_id(footnote_number: int) -> str:
    return f"{_get_how_parliament_works_note_id(footnote_number)}-ref"


def _get_how_parliament_works_note_marker_html(footnote_number: int) -> str:
    return (
        f'<sup><a id="{_get_how_parliament_works_note_ref_id(footnote_number)}" '
        f'href="#{_get_how_parliament_works_note_id(footnote_number)}" '
        f'aria-label="{footnote_number}{_HOW_PARLIAMENT_WORKS_NOTE_MARKER_NAME_SUFFIX}">'
        f"{footnote_number}</a></sup>"
    )


def _get_how_parliament_works_linked_text_html(
    text: str, links: tuple[tuple[str, str], ...]
) -> str:
    text_parts = escape(text).split(_HOW_PARLIAMENT_WORKS_LINK_SLOT)
    return text_parts[0] + "".join(
        f"{_get_link_html(href, link_text)}{text_part}"
        for (href, link_text), text_part in zip(links, text_parts[1:], strict=True)
    )


def _get_how_parliament_works_marked_text_html(
    passage: tuple[str, tuple[tuple[str, str], ...], Optional[int]],
) -> str:
    text, links, first_footnote_number = passage
    linked_text_html = _get_how_parliament_works_linked_text_html(text, links)
    if first_footnote_number is None:
        return linked_text_html
    text_parts = linked_text_html.split(_HOW_PARLIAMENT_WORKS_NOTE_SLOT)
    return text_parts[0] + "".join(
        f"{_get_how_parliament_works_note_marker_html(footnote_number)}{text_part}"
        for footnote_number, text_part in enumerate(
            text_parts[1:], start=first_footnote_number
        )
    )


def _get_how_parliament_works_paragraph_html(
    paragraph: tuple[str, tuple[tuple[str, str], ...], Optional[int]],
) -> str:
    return f"<p>{_get_how_parliament_works_marked_text_html(paragraph)}</p>"


def _get_how_parliament_works_paragraph_lines(
    paragraphs: tuple[tuple[str, tuple[tuple[str, str], ...], Optional[int]], ...],
) -> list[str]:
    return [
        _get_how_parliament_works_paragraph_html(paragraph) for paragraph in paragraphs
    ]


def _get_how_parliament_works_note_item_html(
    footnote_number: int, note: tuple[str, tuple[tuple[str, str], ...]]
) -> str:
    text, links = note
    back_link = (
        f'<a href="#{_get_how_parliament_works_note_ref_id(footnote_number)}" '
        f'aria-label="{escape(_FOOTNOTE_BACK_LINK_NAME)}">'
        f"{_FOOTNOTE_BACK_LINK_TEXT}</a>"
    )
    return (
        f'<li id="{_get_how_parliament_works_note_id(footnote_number)}">'
        f"<p>{back_link} {_get_how_parliament_works_linked_text_html(text, links)}</p></li>"
    )


def _get_how_parliament_works_html() -> str:
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(_HOW_PARLIAMENT_WORKS_LABEL)}</h1>",
            '<h2 id="parliament">What does Parliament do?</h2>',
            *_get_how_parliament_works_paragraph_lines(
                _HOW_PARLIAMENT_WORKS_PARLIAMENT_PARAGRAPHS
            ),
            '<h2 id="hansard">What is the Hansard?</h2>',
            *_get_how_parliament_works_paragraph_lines(
                _HOW_PARLIAMENT_WORKS_HANSARD_PARAGRAPHS
            ),
            '<h2 id="mps">Who are MPs?</h2>',
            f"<p>{escape(_HOW_PARLIAMENT_WORKS_MPS_INTRODUCTION)}</p>",
            *_get_list_lines(_HOW_PARLIAMENT_WORKS_MP_TYPES),
            *_get_how_parliament_works_paragraph_lines(
                _HOW_PARLIAMENT_WORKS_MPS_PARAGRAPHS
            ),
            '<h2 id="laws">How are laws made?</h2>',
            f"<p>{escape(_HOW_PARLIAMENT_WORKS_LAWS_INTRODUCTION)}</p>",
            "<ol>",
            *[
                f"<li>{_get_how_parliament_works_marked_text_html(reading)}</li>"
                for reading in _HOW_PARLIAMENT_WORKS_READINGS
            ],
            "</ol>",
            *_get_how_parliament_works_paragraph_lines(
                _HOW_PARLIAMENT_WORKS_LAWS_PARAGRAPHS
            ),
            '<h2 id="voting">How does Parliament vote?</h2>',
            *_get_how_parliament_works_paragraph_lines(
                _HOW_PARLIAMENT_WORKS_VOTING_PARAGRAPHS
            ),
            '<h2 id="spending">How does Parliament decide Government spending?</h2>',
            *_get_how_parliament_works_paragraph_lines(
                _HOW_PARLIAMENT_WORKS_SPENDING_PARAGRAPHS
            ),
            '<h2 id="account">How is the Government held to account?</h2>',
            *_get_how_parliament_works_paragraph_lines(
                _HOW_PARLIAMENT_WORKS_ACCOUNT_PARAGRAPHS
            ),
            '<h2 id="you">What does this mean for you?</h2>',
            *_get_how_parliament_works_paragraph_lines(
                _HOW_PARLIAMENT_WORKS_YOU_PARAGRAPHS
            ),
            f'<section aria-labelledby="{_NOTES_HEADING_ID}">'
            f'<h2 id="{_NOTES_HEADING_ID}">'
            f"{escape(_NOTES_HEADING)}</h2><ol>",
            *[
                _get_how_parliament_works_note_item_html(footnote_number, note)
                for footnote_number, note in enumerate(
                    _HOW_PARLIAMENT_WORKS_NOTES, start=1
                )
            ],
            "</ol></section>",
            f"<p>{escape(_LAST_REVISED_PREFIX)}"
            f"{escape(get_sitting_date_label(_HOW_PARLIAMENT_WORKS_LAST_REVISED_DATE))}.</p>",
            "</main>",
        ]
    )


def _get_coverage_summary_lines(coverage: GetCoverageResponse) -> list[str]:
    first_sitting_date = coverage.first_sitting_date
    last_sitting_date = coverage.last_sitting_date
    if first_sitting_date is None or last_sitting_date is None:
        return []
    summary = _COVERAGE_SUMMARY_TEMPLATE.format(
        first=get_sitting_date_label(first_sitting_date),
        last=get_sitting_date_label(last_sitting_date),
    )
    return [f"<p>{escape(summary)}</p>"]


def _get_coverage_excluded_lines() -> list[str]:
    return [
        f"<p>{escape(_COVERAGE_EXCLUDED_COUNCIL_PARAGRAPH)}</p>",
        f"<p>{escape(_COVERAGE_EXCLUDED_HOUSE_PARAGRAPH)}</p>",
    ]


def _get_coverage_report_an_error_lines(contact_email: Optional[str]) -> list[str]:
    if contact_email is None:
        return []
    return [
        f"<p>{escape(_COVERAGE_REPORT_AN_ERROR_PREFIX)}"
        f"{_get_email_link_html(contact_email)}.</p>"
    ]


# NOTE: the same words as REPORT_TYPE_DESCRIPTIONS in app/src/constants/reports/constants.ts
def _get_report_type_description(report_type: ReportType) -> str:
    if report_type == ReportType.ORAL_ANSWER:
        return (
            "A member's question asked in a sitting and answered aloud by a minister."
        )
    if report_type == ReportType.WRITTEN_ANSWER:
        return "A question a member sent in for a written reply, with the minister's reply."
    if report_type == ReportType.WRITTEN_ANSWER_TO_ORAL_QUESTION:
        return "A question a member sent in to be answered aloud. Time for questions ran out before it was reached. The minister replied in writing."
    if report_type == ReportType.CLARIFICATION:
        return "A correction or addition someone makes aloud to something said earlier."
    if report_type == ReportType.MOTION:
        return "A proposal put to Parliament to debate and decide on, including proposals to end a sitting."
    if report_type == ReportType.ADJOURNMENT_MATTER:
        return "A short debate a member raises at the end of a sitting."
    if report_type == ReportType.BILL:
        return "A Bill's first, second, or third reading. A Bill is a proposed law. Each reading is one stage of Parliament's work on it."
    if report_type == ReportType.BILL_INTRODUCTION:
        return "A notice that a Bill was brought before Parliament."
    if report_type == ReportType.MINISTERIAL_STATEMENT:
        return (
            "A statement a minister makes to Parliament, not in answer to a question."
        )
    if report_type == ReportType.WRITTEN_STATEMENT:
        return "A written correction to something a minister or other office holder said earlier. It needs the permission of the person running the sitting."
    if report_type == ReportType.BUDGET:
        return "Parliament's debate on Government spending. This includes the Committee of Supply, where MPs debate each ministry's spending."
    if report_type == ReportType.SPEAKER:
        return "A statement or decision by the presiding officer, the person running the sitting."
    if report_type == ReportType.DEPUTY_SPEAKER:
        return "A statement by the Deputy Speaker."
    if report_type == ReportType.PERSONAL_EXPLANATION:
        return "A member explaining or correcting something that concerns them. They need the permission of the person running the sitting."
    if report_type == ReportType.POINT_OF_ORDER:
        return "A member asking the person running the sitting to decide whether Parliament is following its rules."
    if report_type == ReportType.TRIBUTE:
        return "Words honouring a member or a public figure."
    if report_type == ReportType.PRESIDENT_ADDRESS:
        return "The President's speech at the opening of a session, a period of Parliament's work. This also covers the debate on the speech and each ministry's written plans."
    if report_type == ReportType.PETITION:
        return "A formal written request presented to Parliament."
    if report_type == ReportType.ADMIN_OATHS:
        return "Members taking the Oath of Allegiance or making the Affirmation of Allegiance, a formal promise of loyalty."
    if report_type == ReportType.OBITUARY_SPEECH:
        return "Speeches marking the death of a member or a public figure."
    if report_type == ReportType.YANG_DI_MESSAGE:
        return "A message from Singapore's head of state between 1959 and 1965, when the role was called the Yang di-Pertuan Negara."
    if report_type == ReportType.MISCELLANEOUS:
        return "Records that fit no other type."
    return "The record that Singapore's head of state approved Bills Parliament had passed."


def _get_coverage_section_heading_html(heading_id: str, heading: str) -> str:
    return f'<h2 id="{escape(heading_id)}">{escape(heading)}</h2>'


def _get_coverage_subsection_heading_html(heading_id: str, heading: str) -> str:
    return f'<h3 id="{escape(heading_id)}">{escape(heading)}</h3>'


def _get_coverage_percent_label(numerator: int, denominator: int) -> str:
    step_count = (
        Decimal(numerator) * _PERCENT_FACTOR / _SHARE_PERCENT_STEP / denominator
    )
    return f"{step_count.quantize(_WHOLE_NUMBER, rounding=ROUND_HALF_UP) * _SHARE_PERCENT_STEP}%"


def _get_coverage_holdings_counts(coverage: GetCoverageResponse) -> str:
    return _COVERAGE_HOLDINGS_COUNTS_TEMPLATE.format(
        reports=f"{coverage.report_count:,}",
        sittings=f"{coverage.sitting_count:,}",
        paragraphs=f"{coverage.speech_count:,}",
        people=f"{coverage.person_count:,}",
    )


def _get_coverage_holdings_lines(coverage: GetCoverageResponse) -> list[str]:
    if coverage.speech_count == 0:
        return []
    return [
        _get_coverage_section_heading_html(
            _COVERAGE_COUNTS_SECTION_ID, _COVERAGE_COUNTS_HEADING
        ),
        f"<p>{escape(_get_coverage_holdings_counts(coverage))}"
        f"{escape(_COVERAGE_HOLDINGS_SHARE_PREFIX)}"
        f"{_get_coverage_percent_label(coverage.linked_speech_count, coverage.speech_count)}"
        f"{escape(_COVERAGE_HOLDINGS_SHARE_SUFFIX)}</p>",
    ]


def _get_coverage_text_gathered_lines() -> list[str]:
    return [
        _get_coverage_section_heading_html(
            _COVERAGE_TEXT_GATHERED_SECTION_ID, _COVERAGE_TEXT_GATHERED_HEADING
        ),
        f"<p>{escape(_COVERAGE_TEXT_GATHERED_SOURCE_PREFIX)}"
        f"{_get_link_html(_OFFICIAL_RECORD_SEARCH_URL, _OFFICIAL_REPORT_LABEL)}"
        f"{escape(_COVERAGE_TEXT_GATHERED_SOURCE_SUFFIX)}</p>",
        f"<p>{escape(_COVERAGE_TEXT_GATHERED_SPEAKERS_PARAGRAPH)}</p>",
        f"<p>{_get_link_html(_COVERAGE_HOW_THIS_WAS_BUILT_URL, _COVERAGE_HOW_THIS_WAS_BUILT_LABEL)}"
        f"{escape(_COVERAGE_HOW_THIS_WAS_BUILT_SUFFIX)}</p>",
    ]


def _get_coverage_attribution_lines() -> list[str]:
    return [
        _get_coverage_section_heading_html(
            _COVERAGE_ATTRIBUTION_SECTION_ID, _COVERAGE_ATTRIBUTION_HEADING
        ),
        f"<p>{escape(_COVERAGE_ATTRIBUTION_PARAGRAPH)}</p>",
    ]


def _get_coverage_gaps_lines() -> list[str]:
    return [
        _get_coverage_section_heading_html(
            _COVERAGE_GAPS_SECTION_ID, _COVERAGE_GAPS_HEADING
        ),
        f"<p>{escape(_COVERAGE_GAPS_PARAGRAPH_PREFIX)}"
        f"{_get_link_html(_COVERAGE_CHECKS_AND_GAPS_URL, _COVERAGE_GAPS_LINK_LABEL)}.</p>",
    ]


# NOTE: the same as RECORDED_VOTE_OFFICIAL_NOTE in app/src/constants/constants.ts
_COVERAGE_TERM_ID_TO_NOTE = {"division": "Parliament calls this a division."}


def _get_coverage_term_lines(terms: tuple[tuple[str, str, str], ...]) -> list[str]:
    return [
        "<dl>",
        *[
            line
            for term_id, term, definition_html in terms
            for line in (
                f'<dt id="{escape(term_id)}">{escape(term)}</dt>',
                *(
                    [f"<dd>{escape(_COVERAGE_TERM_ID_TO_NOTE[term_id])}</dd>"]
                    if term_id in _COVERAGE_TERM_ID_TO_NOTE
                    else []
                ),
                f"<dd>{definition_html}</dd>",
            )
        ],
        "</dl>",
    ]


def _get_coverage_report_type_link_html(report_type: ReportType) -> str:
    return _get_link_html(
        f"{_COVERAGE_PATH}#{report_type}", get_report_type_label(report_type)
    )


def _get_coverage_record_term_group_lines(
    group_id: str, heading: str, terms: tuple[tuple[str, str, str], ...]
) -> list[str]:
    return [
        _get_coverage_subsection_heading_html(group_id, heading),
        *_get_coverage_term_lines(
            tuple(
                (
                    term_id,
                    term,
                    escape(definition).format(
                        oral_answer=_get_coverage_report_type_link_html(
                            ReportType.ORAL_ANSWER
                        ),
                        written_answer=_get_coverage_report_type_link_html(
                            ReportType.WRITTEN_ANSWER
                        ),
                        written_answer_na=_get_coverage_report_type_link_html(
                            ReportType.WRITTEN_ANSWER_TO_ORAL_QUESTION
                        ),
                    ),
                )
                for term_id, term, definition in terms
            )
        ),
    ]


def _get_coverage_report_type_group_lines(
    group_id: str, heading: str, report_type_group: ReportTypeGroup
) -> list[str]:
    return [
        _get_coverage_subsection_heading_html(group_id, heading),
        *_get_coverage_term_lines(
            tuple(
                (
                    report_type,
                    get_report_type_label(report_type),
                    escape(_get_report_type_description(report_type)),
                )
                for report_type in get_report_types_in_group(report_type_group)
            )
        ),
    ]


def _get_coverage_terms_lines() -> list[str]:
    return [
        _get_coverage_section_heading_html(
            _COVERAGE_TERMS_SECTION_ID, _COVERAGE_TERMS_HEADING
        ),
        f"<p>{escape(_COVERAGE_TERMS_PREFIX)}{len(ReportType):,}"
        f"{escape(_COVERAGE_TERMS_SUFFIX)}</p>",
        *[
            line
            for group_id, heading, terms in _COVERAGE_RECORD_TERM_GROUPS
            for line in _get_coverage_record_term_group_lines(group_id, heading, terms)
        ],
        *[
            line
            for group_id, heading, report_type_group in _COVERAGE_REPORT_TYPE_GROUPS
            for line in _get_coverage_report_type_group_lines(
                group_id, heading, report_type_group
            )
        ],
    ]


def _get_coverage_html(
    coverage: GetCoverageResponse, contact_email: Optional[str]
) -> str:
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(_COVERAGE_TITLE)}</h1>",
            *_get_coverage_summary_lines(coverage),
            *_get_coverage_excluded_lines(),
            *_get_coverage_holdings_lines(coverage),
            *_get_coverage_text_gathered_lines(),
            *_get_coverage_attribution_lines(),
            *_get_coverage_gaps_lines(),
            *_get_coverage_terms_lines(),
            f"<p>{escape(_LAST_REVISED_PREFIX)}"
            f"{escape(get_sitting_date_label(_COVERAGE_LAST_REVISED_DATE))}.</p>",
            *_get_coverage_report_an_error_lines(contact_email),
            f"<p>{_get_link_html(_SUPPORT_PATH, _SUPPORT_LINK_TEXT)}</p>",
            "</main>",
        ]
    )


def _get_person_membership_text(
    membership: MembershipData,
    election_year_to_legislative_assembly_label: dict[int, str],
) -> str:
    constituencies = "".join(
        f"{_CONSTITUENCY_SEPARATOR}{constituency}"
        for constituency in membership.constituencies
    )
    return (
        f"{_get_membership_label(membership.parliament_number, membership.legislative_assembly_election_year, election_year_to_legislative_assembly_label)}"
        f"{constituencies}{_CONSTITUENCY_SEPARATOR}{membership.party}"
    )


def _is_sitting_member(person: PersonData) -> bool:
    return any(membership.is_sitting for membership in person.memberships)


def _get_people_item_html(
    person: PersonData, election_year_to_legislative_assembly_label: dict[int, str]
) -> str:
    link = (
        f'<a href="{_PEOPLE_PATH}/{person.person_id}-{escape(person.person_slug)}">'
        f"{escape(person.canonical_name)}</a>"
    )
    mark = _SITTING_MEMBER_MARK if _is_sitting_member(person) else ""
    memberships = "; ".join(
        _get_person_membership_text(
            membership, election_year_to_legislative_assembly_label
        )
        for membership in person.memberships
    )
    return f"<li>{link}{mark}<br>{escape(memberships)}</li>"


def _get_people_html(
    persons: list[PersonData],
    election_year_to_legislative_assembly_label: dict[int, str],
) -> str:
    noun = _PERSON_NOUN if len(persons) == 1 else _PEOPLE_NOUN
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{_PEOPLE_TITLE}</h1>",
            f"<p>{len(persons):,} {noun}</p>",
            "<ul>",
            *[
                _get_people_item_html(
                    person, election_year_to_legislative_assembly_label
                )
                for person in persons
            ],
            "</ul>",
            "</main>",
        ]
    )


def _get_membership_row_html(
    membership: PersonMembershipData,
    election_year_to_legislative_assembly_label: dict[int, str],
) -> str:
    parliament_label = _get_membership_label(
        membership.parliament_number,
        membership.legislative_assembly_election_year,
        election_year_to_legislative_assembly_label,
    )
    member_label = (
        parliament_label
        if membership.is_member
        else f"{parliament_label}{_NOT_A_MEMBER_SUFFIX}"
    )
    constituencies = _CONSTITUENCY_SEPARATOR.join(membership.constituencies)
    return (
        f"<tr><td>{escape(member_label)}</td><td>{escape(membership.party)}</td>"
        f"<td>{escape(constituencies)}</td></tr>"
    )


# NOTE: no <time> here, unlike the report, sitting and search pages. Zotero, which Wikipedia's Cite button uses, takes the first <time datetime> as the page's date, and a person or ministry page has no date of its own, so a <time> would date it by its newest report
def _get_report_item_html(
    report_slug: str,
    title: str,
    sitting_date: date,
    report_type: str,
    anchor: str,
) -> str:
    return (
        f'<li><a href="{REPORT_PATH_PREFIX}{escape(quote(report_slug, safe=NO_SAFE_CHARACTERS))}{anchor}">'
        f"{escape(title)}</a>, "
        f"{escape(get_sitting_date_label(sitting_date))}, "
        f"{escape(get_report_type_label(report_type))}</li>"
    )


def _get_person_report_item_html(report: PersonReportData) -> str:
    anchor = (
        ""
        if report.first_speech_ordinal is None
        else f"#s{report.first_speech_ordinal}"
    )
    return _get_report_item_html(
        report.report_slug,
        report.title,
        report.sitting_date,
        report.report_type,
        anchor,
    )


def _get_parliament_report_lines(
    parliament_number: int, reports: list[PersonReportData]
) -> list[str]:
    noun = _REPORT_NOUN if len(reports) == 1 else _REPORTS_NOUN
    return [
        f"<h3>{escape(_get_parliament_label(parliament_number))}</h3>",
        f"<p>{len(reports):,} {noun}</p>",
        "<ol>",
        *[_get_person_report_item_html(report) for report in reports],
        "</ol>",
    ]


def _get_person_report_lines(
    person_reports: GetPersonReportsResponse, person_name: str
) -> list[str]:
    if person_reports.reports == []:
        return [
            f"<p>{escape(_NO_PERSON_REPORTS_NOTE.format(person_name=person_name))}</p>"
        ]
    parliament_number_to_reports: dict[int, list[PersonReportData]] = {}
    for report in person_reports.reports:
        parliament_number_to_reports.setdefault(report.parliament_number, []).append(
            report
        )
    return [
        line
        for parliament_number in sorted(parliament_number_to_reports, reverse=True)
        for line in _get_parliament_report_lines(
            parliament_number, parliament_number_to_reports[parliament_number]
        )
    ]


def _get_person_other_names_lines(person: GetPersonResponse) -> list[str]:
    other_names_line = get_other_names_line(
        [
            name_spelling.spelling
            for name_spelling in person.name_spellings
            if name_spelling.kind == PersonNameSpellingKind.OTHER_SPELLING
            or name_spelling.kind == PersonNameSpellingKind.TRANSLITERATION
        ],
        [
            name_spelling.spelling
            for name_spelling in person.name_spellings
            if name_spelling.kind == PersonNameSpellingKind.OTHER_NAME
        ],
    )
    if other_names_line == _NO_OTHER_NAMES:
        return []
    return [f"<p>{escape(other_names_line)}</p>"]


def _get_person_html(
    person: GetPersonResponse,
    person_reports: GetPersonReportsResponse,
    election_year_to_legislative_assembly_label: dict[int, str],
) -> str:
    person_search_query = urlencode({_PERSON_PARAMETER: person.person_id})
    person_search_lines = (
        [
            f'<p><a href="{_SEARCH_PATH}?{escape(person_search_query)}">'
            f"{escape(_PERSON_SPEECHES_LINK_TEXT)}</a></p>"
        ]
        if person_reports.reports != []
        else []
    )
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(person.canonical_name)}</h1>",
            *_get_person_other_names_lines(person),
            f"<h2>{_MEMBERSHIPS_HEADING}</h2>",
            "<table>",
            _MEMBERSHIPS_HEADER_ROW_HTML,
            *[
                _get_membership_row_html(
                    membership, election_year_to_legislative_assembly_label
                )
                for membership in person.memberships
            ],
            "</table>",
            f"<h2>{_PERSON_REPORTS_HEADING}</h2>",
            *person_search_lines,
            *_get_person_report_lines(person_reports, person.canonical_name),
            "</main>",
        ]
    )


@dataclass(frozen=True)
class _ActReadingEvent:
    bill: ActEntryLinkedBillData
    report: ActEntryReportData
    label: str
    sort_date: str
    is_newest_reading: bool
    is_lapsed_bill_newest: bool
    bill_text_url: Optional[str]


@dataclass(frozen=True)
class _ActSelectCommitteeEvent:
    bill_title: str
    select_committee_report: SelectCommitteeReportData
    sort_date: str
    is_lapsed_bill_newest: bool


@dataclass(frozen=True)
class _ActLegislationEvent:
    entry: ActEntryData
    sort_date: str


_ActEvent = Union[_ActReadingEvent, _ActSelectCommitteeEvent, _ActLegislationEvent]


def _get_act_entry_reports_oldest_first(
    entry: ActEntryData,
) -> list[ActEntryReportData]:
    if entry.bill is None:
        return []
    return sorted(entry.bill.reports, key=lambda report: report.sitting_date)


def _get_act_entry_date_text(entries_up_to_entry: list[ActEntryData]) -> str:
    for entry in reversed(entries_up_to_entry):
        if entry.commencement_date is not None:
            return entry.commencement_date.isoformat()
    return _NO_ACT_EVENT_DATE


def _get_first_reading_index(reports: list[ActEntryReportData]) -> Optional[int]:
    for index, report in enumerate(reports):
        if BillStage.FIRST_READING in report.stages:
            return index
    return None


def _get_act_bill_events_oldest_first(
    bill: ActEntryLinkedBillData, is_lapsed: bool
) -> list[_ActEvent]:
    reports = sorted(bill.reports, key=lambda report: report.sitting_date)
    first_reading_index = _get_first_reading_index(reports)
    reading_events: list[_ActEvent] = [
        _ActReadingEvent(
            bill=bill,
            report=report,
            label=get_bill_reading_label(
                report.stages,
                report.title,
                {
                    stage
                    for earlier_report in reports[:index]
                    for stage in earlier_report.stages
                },
            ),
            sort_date=report.sitting_date.isoformat(),
            is_newest_reading=not is_lapsed and index == len(reports) - 1,
            is_lapsed_bill_newest=False,
            bill_text_url=bill.bill_text_url if index == first_reading_index else None,
        )
        for index, report in enumerate(reports)
    ]
    select_committee_events: list[_ActEvent] = [
        _ActSelectCommitteeEvent(
            bill_title=bill.title,
            select_committee_report=select_committee_report,
            sort_date=select_committee_report.presentation_date.isoformat(),
            is_lapsed_bill_newest=False,
        )
        for select_committee_report in bill.select_committee_reports
    ]
    events = sorted(
        [*select_committee_events, *reading_events], key=attrgetter("sort_date")
    )
    if is_lapsed and events != []:
        events[-1] = replace(events[-1], is_lapsed_bill_newest=True)
    return events


def _get_act_entry_events(entry: ActEntryData, entry_date_text: str) -> list[_ActEvent]:
    legislation_event = _ActLegislationEvent(entry=entry, sort_date=entry_date_text)
    if entry.bill is None:
        return [legislation_event]
    return [
        *_get_act_bill_events_oldest_first(entry.bill, is_lapsed=False),
        legislation_event,
    ]


# NOTE: the order of getActEventsNewestFirst in app/src/lib/actTimeline.ts. Reversing the record order and sorting by date, newest first, keeps a later entry above an earlier one on one date, because the sort is stable. The Bills linked to the Act itself take their place by date
def _get_act_events_newest_first(
    entries: list[ActEntryData], bills_without_entry: list[ActEntryBillData]
) -> list[_ActEvent]:
    lapsed_bills = [
        *[
            lapsed_bill
            for entry in entries
            if entry.bill is not None
            for lapsed_bill in entry.bill.lapsed_bills
        ],
        *[
            lapsed_bill
            for bill in bills_without_entry
            for lapsed_bill in bill.lapsed_bills
        ],
    ]
    ordered_entries = sorted(entries, key=lambda entry: entry.ordinal)
    entry_events = [
        event
        for index, entry in enumerate(ordered_entries)
        for event in _get_act_entry_events(
            entry, _get_act_entry_date_text(ordered_entries[: index + 1])
        )
    ]
    bill_events = sorted(
        [
            event
            for bill, is_lapsed in [
                *[(bill, False) for bill in bills_without_entry],
                *[(lapsed_bill, True) for lapsed_bill in lapsed_bills],
            ]
            for event in _get_act_bill_events_oldest_first(bill, is_lapsed)
        ],
        key=attrgetter("sort_date"),
    )
    return sorted(
        reversed([*entry_events, *bill_events]),
        key=attrgetter("sort_date"),
        reverse=True,
    )


def _is_original_kind(kind: ActHistoryEntryKind) -> bool:
    return (
        kind == ActHistoryEntryKind.ACT
        or kind == ActHistoryEntryKind.ORDINANCE
        or kind == ActHistoryEntryKind.OTHER
    )


# NOTE: the earliest law that carries the Act's own name, as findOriginalEntryOrdinal in app/src/lib/actTimeline.ts finds it
def _get_original_act_ordinal(
    act_title: str, events_newest_first: list[_ActEvent]
) -> Optional[int]:
    act_name = get_law_name(act_title)
    named_ordinals = [
        event.entry.ordinal
        for event in events_newest_first
        if isinstance(event, _ActLegislationEvent)
        and _is_original_kind(event.entry.kind)
        and get_law_name(event.entry.printed_title) == act_name
    ]
    if named_ordinals == []:
        return None
    return named_ordinals[-1]


# NOTE: the record prints the In force date; "backdated" is our reading beside it (ADR 0006), worked out as isEntryBackdated in app/src/lib/actTimeline.ts does
def _is_act_entry_backdated(entry: ActEntryData) -> bool:
    reports = _get_act_entry_reports_oldest_first(entry)
    if entry.commencement_date is None or reports == []:
        return False
    return entry.commencement_date < reports[0].sitting_date


# NOTE: no <time> here, as on person pages. Zotero, which Wikipedia's Cite button uses, takes the first <time datetime> as the page's date, and an Act page has no date of its own, so a <time> would date it by its newest event
def _get_act_date_html(event_date: date) -> str:
    return escape(get_sitting_date_label(event_date))


def _get_other_act_count_text(act_count: int) -> str:
    other_act_count = act_count - 1
    noun = _ACT_NOUN if other_act_count == 1 else _ACTS_NOUN
    return f"Also changed {other_act_count:,} other {noun}"


def _get_other_act_count_html(event: _ActReadingEvent) -> str:
    if not event.is_newest_reading or event.bill.act_count < _MIN_ACT_COUNT_WITH_OTHERS:
        return ""
    return f" ({escape(_get_other_act_count_text(event.bill.act_count))})"


def _get_lapsed_html(event: Union[_ActReadingEvent, _ActSelectCommitteeEvent]) -> str:
    if not event.is_lapsed_bill_newest:
        return ""
    return f" ({_LAPSED_LABEL})"


def _get_bill_text_link_html(event: _ActReadingEvent) -> str:
    if event.bill_text_url is None:
        return ""
    return f' (<a href="{escape(event.bill_text_url)}">{escape(_BILL_TEXT_LABEL)}</a>)'


def _get_act_reading_item_html(event: _ActReadingEvent) -> str:
    return (
        f'<li><a href="{REPORT_PATH_PREFIX}{escape(quote(event.report.report_slug, safe=NO_SAFE_CHARACTERS))}">'
        f"{_get_act_date_html(event.report.sitting_date)}</a>, "
        f"{escape(event.label)}: {escape(get_report_heading(event.report.title, event.report.subtitle))}"
        f"{_get_other_act_count_html(event)}"
        f"{_get_lapsed_html(event)}"
        f"{_get_bill_text_link_html(event)}</li>"
    )


def _get_act_select_committee_item_html(event: _ActSelectCommitteeEvent) -> str:
    return (
        f'<li><a href="{escape(event.select_committee_report.pdf_url)}">'
        f"{_get_act_date_html(event.select_committee_report.presentation_date)}</a>, "
        f"{escape(_SELECT_COMMITTEE_REPORT_LABEL)}: {escape(event.bill_title)}"
        f"{_get_lapsed_html(event)}</li>"
    )


def _get_act_legislation_text(entry: ActEntryData, act_title: str) -> str:
    if entry.kind == ActHistoryEntryKind.REVISED_EDITION:
        if entry.printed_title == act_title:
            return entry.printed_law_number
        return f"{entry.printed_law_number}: {entry.printed_title}"
    if (
        entry.kind == ActHistoryEntryKind.SUBSIDIARY_LEGISLATION
        or entry.kind == ActHistoryEntryKind.OTHER
    ):
        return f"{entry.printed_law_number}: {entry.printed_title}"
    if entry.commencement_date is None:
        return entry.printed_title
    if _is_act_entry_backdated(entry):
        return f"{_IN_FORCE_LABEL}, {_BACKDATED_LABEL}: {entry.printed_title}"
    return f"{_IN_FORCE_LABEL}: {entry.printed_title}"


def _get_act_legislation_item_html(
    entry: ActEntryData, act_title: str, is_original: bool
) -> str:
    original_html = f" ({_ORIGINAL_LABEL})" if is_original else ""
    text_html = f"{escape(_get_act_legislation_text(entry, act_title))}{original_html}"
    if entry.commencement_date is None:
        return f"<li>{text_html}</li>"
    return f"<li>{_get_act_date_html(entry.commencement_date)}, {text_html}</li>"


def _get_act_event_item_html(
    event: _ActEvent, act_title: str, original_ordinal: Optional[int]
) -> str:
    if isinstance(event, _ActSelectCommitteeEvent):
        return _get_act_select_committee_item_html(event)
    if isinstance(event, _ActReadingEvent):
        return _get_act_reading_item_html(event)
    return _get_act_legislation_item_html(
        event.entry, act_title, event.entry.ordinal == original_ordinal
    )


def _is_act_with_reports(act: GetActResponse) -> bool:
    return any(
        bill is not None and bill.reports != []
        for bill in [act.bill, *[entry.bill for entry in act.entries], *act.bills]
    )


# NOTE: the date SSO's link gives and the status word as printed, first in the list, as RowActRepeal in app/src/components/acts/RowActEvent.tsx shows them
def _get_act_repeal_item_lines(act: GetActResponse) -> list[str]:
    if act.repeal_date is None or act.repeal_status is None:
        return []
    return [
        f"<li>{_get_act_date_html(act.repeal_date)}, {escape(act.repeal_status)}</li>"
    ]


def _get_act_event_lines(act: GetActResponse) -> list[str]:
    bills_without_entry = act.bills if act.bill is None else [act.bill]
    events = _get_act_events_newest_first(act.entries, bills_without_entry)
    if events == []:
        return [f"<p>{escape(_NO_ACT_HISTORY_NOTE)}</p>"]
    original_ordinal = _get_original_act_ordinal(act.title, events)
    return [
        "<ol>",
        *_get_act_repeal_item_lines(act),
        *[
            _get_act_event_item_html(event, act.title, original_ordinal)
            for event in events
        ],
        "</ol>",
    ]


def _get_act_search_lines(act: GetActResponse) -> list[str]:
    if not _is_act_with_reports(act):
        return []
    search_query = urlencode({_ACT_PARAMETER: act.sso_code})
    return [
        f"<p>{_get_link_html(f'{_SEARCH_PATH}?{search_query}', _ACT_SEARCH_LINK_TEXT)}</p>"
    ]


def _get_act_repeal_status_lines(act: GetActResponse) -> list[str]:
    if act.repeal_status is None:
        return []
    return [f"<p>{escape(act.repeal_status)}</p>"]


# NOTE: the same as getSupplyActBudgetYear in app/src/lib/budget.ts, where only a main Supply Act has an address of this form
_SUPPLY_ACT_CODE = re.compile(r"SA(\d{4})")


def _get_act_budget_lines(sso_code: str) -> list[str]:
    supply_act_match = _SUPPLY_ACT_CODE.fullmatch(sso_code)
    if supply_act_match is None:
        return []
    financial_year = int(supply_act_match.group(1))
    link_html = _get_link_html(
        f"{BUDGET_PATH_PREFIX}{financial_year}", get_budget_title(financial_year)
    )
    return [f"<p>{link_html}</p>"]


def _get_act_html(act: GetActResponse) -> str:
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(act.title)}</h1>",
            *_get_act_repeal_status_lines(act),
            f"<p>Source: {_get_link_html(act.sso_url, _ACT_SOURCE_NAME)}</p>",
            *_get_act_budget_lines(act.sso_code),
            *_get_act_search_lines(act),
            *_get_act_event_lines(act),
            "</main>",
        ]
    )


def _is_query_without_search_words(query: str) -> bool:
    return query == _NO_QUERY or is_query_only_excluded_words(query)


# NOTE: the API sorts by relevance by default, but the app asks for newest first unless the address names a sort, and without words it offers only newest or oldest first
def _get_search_sort(query: str, sort: Optional[SearchSort]) -> SearchSort:
    if _is_query_without_search_words(query):
        if sort == SearchSort.OLDEST:
            return SearchSort.OLDEST
        return SearchSort.DATE
    if sort is None:
        return SearchSort.DATE
    return sort


def _get_app_search_value(value: str) -> str:
    if _APP_JSON_VALUE_START.match(value) is None:
        return value
    try:
        json.loads(value)
    except json.JSONDecodeError:
        return value
    return json.dumps(value, ensure_ascii=False)


def _get_highlighted_report_url(report_slug: str, query: str) -> str:
    report_path = f"{REPORT_PATH_PREFIX}{quote(report_slug, safe=NO_SAFE_CHARACTERS)}"
    if _is_query_without_search_words(query):
        return report_path
    highlight_query = urlencode({_HIGHLIGHT_PARAMETER: _get_app_search_value(query)})
    return f"{report_path}?{highlight_query}"


def _get_speech_match_url(speech_match: SpeechMatchData, query: str) -> str:
    return (
        f"{_get_highlighted_report_url(speech_match.report_slug, query)}"
        f"#s{speech_match.ordinal}"
    )


def _get_reading_label_html(reading_label: str) -> str:
    if reading_label == _NO_READING_LABEL:
        return ""
    return f", {escape(reading_label)}"


def _get_quote_html(speaker_label: str, snippet: str) -> str:
    speaker_html = (
        ""
        if speaker_label == _NO_SPEAKER_LABEL
        else f"<strong>{escape(speaker_label)}</strong>: "
    )
    snippet_html = (
        escape(snippet)
        .replace(escape(_SNIPPET_MARK_START), _SNIPPET_MARK_START)
        .replace(escape(_SNIPPET_MARK_END), _SNIPPET_MARK_END)
    )
    return f"<br>{speaker_html}{snippet_html}"


def _get_speech_match_item_html(speech_match: SpeechMatchData, query: str) -> str:
    report_heading = get_report_heading(speech_match.title, speech_match.subtitle)
    return (
        f'<li><a href="{escape(_get_speech_match_url(speech_match, query))}">'
        f"{escape(report_heading)}</a>, "
        f'<time datetime="{escape(speech_match.sitting_date.isoformat())}">'
        f"{escape(get_sitting_date_label(speech_match.sitting_date))}</time>"
        f"{_get_reading_label_html(speech_match.reading_label)}"
        f"{_get_search_result_link_lines_html(speech_match.report_links)}"
        f"{_get_quote_html(speech_match.speaker_label, speech_match.snippet)}</li>"
    )


def _get_report_match_item_html(report_match: ReportMatchData, query: str) -> str:
    report_url = _get_highlighted_report_url(report_match.report_slug, query)
    report_heading = get_report_heading(report_match.title, report_match.subtitle)
    return (
        f'<li><a href="{escape(report_url)}">{escape(report_heading)}</a>, '
        f'<time datetime="{escape(report_match.sitting_date.isoformat())}">'
        f"{escape(get_sitting_date_label(report_match.sitting_date))}</time>"
        f"{_get_search_result_link_lines_html(report_match.report_links)}</li>"
    )


def _get_report_words_match_item_html(
    report_match: ReportWordsMatchData, query: str
) -> str:
    anchor = (
        ""
        if report_match.speech_ordinal is None
        else f"#s{report_match.speech_ordinal}"
    )
    quote_html = (
        ""
        if report_match.speech_ordinal is None
        else _get_quote_html(report_match.speaker_label, report_match.speech_snippet)
    )
    report_url = (
        f"{_get_highlighted_report_url(report_match.report_slug, query)}{anchor}"
    )
    report_heading = get_report_heading(report_match.title, report_match.subtitle)
    return (
        f'<li><a href="{escape(report_url)}">{escape(report_heading)}</a>, '
        f'<time datetime="{escape(report_match.sitting_date.isoformat())}">'
        f"{escape(get_sitting_date_label(report_match.sitting_date))}</time>"
        f"{_get_reading_label_html(report_match.reading_label)}"
        f"{_get_search_result_link_lines_html(report_match.report_links)}"
        f"{quote_html}</li>"
    )


def _get_match_count_html(
    total_count: int, is_total_capped: bool, singular_noun: str, plural_noun: str
) -> str:
    noun = singular_noun if total_count == 1 and not is_total_capped else plural_noun
    if is_total_capped:
        return f"<p>{_MORE_THAN_PREFIX} {total_count:,} {noun}</p>"
    return f"<p>{total_count:,} {noun}</p>"


def _get_search_url(
    query_parameters: Mapping[str, str], tab: Optional[str], page: Optional[int]
) -> str:
    kept_parameters = [
        (name, value)
        for name, value in query_parameters.items()
        if name != _PAGE_PARAMETER and name != _TAB_PARAMETER
    ]
    tab_parameters = [] if tab is None else [(_TAB_PARAMETER, tab)]
    page_parameters = [] if page is None else [(_PAGE_PARAMETER, str(page))]
    search_query = urlencode([*kept_parameters, *tab_parameters, *page_parameters])
    return f"{_SEARCH_PATH}?{search_query}"


# NOTE: a report title carries no seat and no Act, so the app offers the Reports tab only without a seat or Act filter, and without words only when no person is chosen
def _is_report_search_offered(parameters: _SearchPageParameters) -> bool:
    return (
        parameters.constituency is None
        and parameters.act_sso_code is None
        and (
            not _is_query_without_search_words(parameters.query)
            or parameters.person_id is None
        )
    )


# NOTE: with no words an old tab=titles address keeps listing reports by date, as the app's Reports tab does
def _should_list_reports(tab: Optional[str], parameters: _SearchPageParameters) -> bool:
    return (
        tab == _SearchTab.TITLES
        and _is_query_without_search_words(parameters.query)
        and _is_report_search_offered(parameters)
    )


# NOTE: the app's Reports tab searches whole reports, and opens an old tab=titles address that has words
def _should_search_report_matches(
    tab: Optional[str], parameters: _SearchPageParameters
) -> bool:
    if tab == _SearchTab.REPORTS:
        return True
    return (
        tab == _SearchTab.TITLES
        and not _is_query_without_search_words(parameters.query)
        and _is_report_search_offered(parameters)
    )


def _get_report_search_lines(
    query_parameters: Mapping[str, str],
    parameters: _SearchPageParameters,
    is_query_without_search_words: bool,
) -> list[str]:
    if not _is_report_search_offered(parameters):
        return []
    if is_query_without_search_words:
        report_list_url = _get_search_url(query_parameters, _SearchTab.TITLES, None)
        return [f'<p><a href="{escape(report_list_url)}">{_REPORTS_LINK_TEXT}</a></p>']
    report_matches_url = _get_search_url(query_parameters, _SearchTab.REPORTS, None)
    return [
        f'<p><a href="{escape(report_matches_url)}">{_REPORT_MATCHES_LINK_TEXT}</a></p>'
    ]


def _get_speech_search_line(
    query_parameters: Mapping[str, str], is_query_without_search_words: bool
) -> str:
    link_text = (
        _SPEECHES_LINK_TEXT
        if is_query_without_search_words
        else _SPEECH_MATCHES_LINK_TEXT
    )
    speech_search_url = _get_search_url(query_parameters, None, None)
    return f'<p><a href="{escape(speech_search_url)}">{link_text}</a></p>'


def _get_next_page_lines(
    query_parameters: Mapping[str, str],
    tab: Optional[str],
    page: int,
    has_next_page: bool,
) -> list[str]:
    if not has_next_page:
        return []
    next_page_url = _get_search_url(query_parameters, tab, page + 1)
    return [f'<p><a href="{escape(next_page_url)}">{_NEXT_PAGE_LINK_TEXT}</a></p>']


def _get_search_html(title: str, lines: list[str]) -> str:
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(title)}</h1>",
            f"<p>{escape(_COVERAGE_NOTE)}</p>",
            *lines,
            "</main>",
        ]
    )


def _get_search_note_html(title: str, note: str) -> str:
    return _get_search_html(title, [f"<p>{escape(note)}</p>"])


def _get_search_results_html(
    title: str,
    query_parameters: Mapping[str, str],
    parameters: _SearchPageParameters,
    search_speeches_response: SearchSpeechesResponse,
) -> str:
    is_query_without_search_words = _is_query_without_search_words(parameters.query)
    report_search_lines = _get_report_search_lines(
        query_parameters, parameters, is_query_without_search_words
    )
    if search_speeches_response.results == []:
        no_results_note = (
            _NO_SPEECHES_NOTE
            if is_query_without_search_words
            else (
                _NO_SPEECH_MATCHES_OPERATOR_WORDS_NOTE
                if is_operator_word_in_query(parameters.query)
                else _NO_SPEECH_MATCHES_NOTE
            )
        )
        return _get_search_html(
            title, [*report_search_lines, f"<p>{escape(no_results_note)}</p>"]
        )
    return _get_search_html(
        title,
        [
            _get_match_count_html(
                search_speeches_response.total_count,
                search_speeches_response.is_total_capped,
                _SPEECH_NOUN if is_query_without_search_words else _SPEECH_MATCH_NOUN,
                (
                    _SPEECHES_NOUN
                    if is_query_without_search_words
                    else _SPEECH_MATCHES_NOUN
                ),
            ),
            *report_search_lines,
            "<ol>",
            *[
                _get_speech_match_item_html(speech_match, parameters.query)
                for speech_match in search_speeches_response.results
            ],
            "</ol>",
            *_get_next_page_lines(
                query_parameters,
                None,
                parameters.page,
                search_speeches_response.has_next_page,
            ),
        ],
    )


def _get_report_list_results_html(
    title: str,
    query_parameters: Mapping[str, str],
    parameters: _SearchPageParameters,
    search_reports_response: SearchReportsResponse,
) -> str:
    speech_search_line = _get_speech_search_line(query_parameters, True)
    if search_reports_response.results == []:
        return _get_search_html(
            title, [speech_search_line, f"<p>{escape(_NO_REPORTS_NOTE)}</p>"]
        )
    return _get_search_html(
        title,
        [
            _get_match_count_html(
                search_reports_response.total_count,
                search_reports_response.is_total_capped,
                _REPORT_NOUN,
                _REPORTS_NOUN,
            ),
            speech_search_line,
            "<ol>",
            *[
                _get_report_match_item_html(report_match, parameters.query)
                for report_match in search_reports_response.results
            ],
            "</ol>",
            *_get_next_page_lines(
                query_parameters,
                _SearchTab.TITLES,
                parameters.page,
                search_reports_response.has_next_page,
            ),
        ],
    )


def _get_report_matches_results_html(
    title: str,
    query_parameters: Mapping[str, str],
    parameters: _SearchPageParameters,
    search_report_matches_response: SearchReportMatchesResponse,
) -> str:
    is_query_without_search_words = _is_query_without_search_words(parameters.query)
    speech_search_line = _get_speech_search_line(
        query_parameters, is_query_without_search_words
    )
    if search_report_matches_response.results == []:
        no_results_note = (
            _NO_REPORTS_NOTE
            if is_query_without_search_words
            else _NO_REPORT_MATCHES_NOTE
        )
        return _get_search_html(
            title, [speech_search_line, f"<p>{escape(no_results_note)}</p>"]
        )
    return _get_search_html(
        title,
        [
            _get_match_count_html(
                search_report_matches_response.total_count,
                search_report_matches_response.is_total_capped,
                _REPORT_NOUN if is_query_without_search_words else _REPORT_MATCH_NOUN,
                (
                    _REPORTS_NOUN
                    if is_query_without_search_words
                    else _REPORT_MATCHES_NOUN
                ),
            ),
            speech_search_line,
            "<ol>",
            *[
                _get_report_words_match_item_html(report_match, parameters.query)
                for report_match in search_report_matches_response.results
            ],
            "</ol>",
            *_get_next_page_lines(
                query_parameters,
                _SearchTab.REPORTS,
                parameters.page,
                search_report_matches_response.has_next_page,
            ),
        ],
    )


def _get_report_links(report_slug: str, session: Session) -> list[ReportLinkData]:
    if not settings.is_report_link_endpoints_enabled:
        return []
    return report_service.get_report_links(report_slug, session).links


def _get_report_page_text_html(report_slug: str) -> str:
    try:
        with Session(engine) as session:
            return _get_report_html(
                report_service.get_report(report_slug, None, None, session),
                _get_report_links(report_slug, session),
            )
    except ReportNotFoundException:
        return _NO_PAGE_TEXT
    except ReportTakenDownException:
        return _NO_PAGE_TEXT
    except DataError:
        return _NO_PAGE_TEXT


def _get_home_page_text_html(title: str) -> str:
    try:
        with Session(engine) as session:
            all_parliaments = parliament_service.get_all_parliaments(session)
            parliaments = all_parliaments.parliaments
            if not parliaments:
                return _NO_PAGE_TEXT
            latest_parliament_number = max(
                parliament.parliament_number for parliament in parliaments
            )
            sittings = sitting_service.get_all_sittings(
                latest_parliament_number, None, None, session
            ).sittings
            recent_sittings = sorted(
                sittings, key=lambda sitting: sitting.sitting_date, reverse=True
            )[:_RECENT_SITTING_COUNT]
            return _get_home_html(
                title,
                _get_search_example_url(settings.site_url),
                parliaments,
                all_parliaments.legislative_assemblies,
                recent_sittings,
            )
    except DataError:
        return _NO_PAGE_TEXT


def _get_parliament_sittings_page_text_html(title: str, parliament_text: str) -> str:
    try:
        parliament_number = int(parliament_text)
        with Session(engine) as session:
            sittings = sitting_service.get_all_sittings(
                parliament_number, None, None, session
            ).sittings
            if not sittings:
                return _NO_PAGE_TEXT
            return _get_parliament_sittings_html(
                title, _get_parliament_label(parliament_number), sittings
            )
    except ValueError:
        return _NO_PAGE_TEXT
    except DataError:
        return _NO_PAGE_TEXT


def _get_assembly_sittings_page_text_html(
    title: str, assembly_text: Optional[str]
) -> str:
    if assembly_text is None:
        return _NO_PAGE_TEXT
    try:
        election_year = int(assembly_text)
        with Session(engine) as session:
            sittings = sitting_service.get_all_sittings(
                None, None, election_year, session
            ).sittings
            if not sittings:
                return _NO_PAGE_TEXT
            election_year_to_legislative_assembly_label = (
                _get_election_year_to_legislative_assembly_label(
                    parliament_service.get_all_parliaments(
                        session
                    ).legislative_assemblies
                )
            )
            return _get_parliament_sittings_html(
                title,
                election_year_to_legislative_assembly_label[election_year],
                sittings,
            )
    except ValueError:
        return _NO_PAGE_TEXT
    except LegislativeAssemblyNotFoundException:
        return _NO_PAGE_TEXT
    except DataError:
        return _NO_PAGE_TEXT


def _get_minutes_file_url(sitting_date: date, session: Session) -> Optional[str]:
    minutes = minutes_service.get_all_minutes(
        _FIRST_PAGE,
        _SITTING_MINUTES_PAGE_SIZE,
        None,
        sitting_date,
        sitting_date,
        session,
    ).minutes
    if minutes == []:
        return None
    return minutes[0].file_url


def _get_sitting_page_text_html(sitting_date_text: str) -> str:
    try:
        sitting_date = date.fromisoformat(sitting_date_text)
        with Session(engine) as session:
            sitting = sitting_service.get_sitting(sitting_date, session)
            return _get_sitting_html(
                sitting,
                sitting_service.get_sitting_report_people(sitting_date, session),
                _get_minutes_file_url(sitting_date, session),
            )
    except ValueError:
        return _NO_PAGE_TEXT
    except SittingNotFoundException:
        return _NO_PAGE_TEXT
    except DataError:
        return _NO_PAGE_TEXT


def _get_person_page_text_html(person_id: int) -> str:
    try:
        with Session(engine) as session:
            return _get_person_html(
                person_service.get_person(person_id, session),
                person_service.get_person_reports(
                    person_id,
                    _FIRST_PAGE,
                    _ALL_PERSON_REPORTS_PAGE_SIZE,
                    None,
                    None,
                    session,
                ),
                _get_election_year_to_legislative_assembly_label(
                    parliament_service.get_all_parliaments(
                        session
                    ).legislative_assemblies
                ),
            )
    except PersonNotFoundException:
        return _NO_PAGE_TEXT
    except DataError:
        return _NO_PAGE_TEXT


def _get_shared_act_titles(acts: list[ActSummaryData]) -> set[str]:
    title_to_count = Counter(act.title for act in acts)
    return {title for title, count in title_to_count.items() if count > 1}


def _get_act_item_html(act: ActSummaryData, shared_titles: set[str]) -> str:
    link = _get_link_html(f"{_ACTS_PATH}/{act.sso_code}", act.title)
    if act.title not in shared_titles:
        return f"<li>{link}</li>"
    return f"<li>{link}<br>{_ACT_CODE_PREFIX}{escape(act.sso_code)}</li>"


def _get_act_group_lines(
    heading: str, acts: list[ActSummaryData], shared_titles: set[str]
) -> list[str]:
    return [
        f"<h2>{escape(heading)} ({len(acts):,})</h2>",
        "<ul>",
        *[_get_act_item_html(act, shared_titles) for act in acts],
        "</ul>",
    ]


# NOTE: the two groups and the code beside a shared title are the tabs and rows of app/src/routes/acts.index.tsx
def _get_acts_html(acts: list[ActSummaryData]) -> str:
    shared_titles = _get_shared_act_titles(acts)
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{_ACTS_TITLE}</h1>",
            *_get_act_group_lines(
                _CURRENT_ACTS_HEADING,
                [act for act in acts if act.repeal_status is None],
                shared_titles,
            ),
            *_get_act_group_lines(
                _REPEALED_ACTS_HEADING,
                [act for act in acts if act.repeal_status is not None],
                shared_titles,
            ),
            f"<p>{escape(_REPEALED_ACTS_NOTE)}</p>",
            "</main>",
        ]
    )


def _get_acts_page_text_html() -> str:
    try:
        with Session(engine) as session:
            return _get_acts_html(act_service.get_all_acts(session).acts)
    except DataError:
        return _NO_PAGE_TEXT


def _get_act_page_text_html(sso_code: str) -> str:
    try:
        with Session(engine) as session:
            return _get_act_html(act_service.get_act(sso_code, session))
    except ActNotFoundException:
        return _NO_PAGE_TEXT
    except DataError:
        return _NO_PAGE_TEXT


_MINISTRIES_PATH = "/ministries"
_MINISTRY_PATH = re.compile(r"^/ministries/([^/]+)$")
_MINISTRIES_TITLE = "Ministries"
_MINISTRIES_HEADING = "Ministries"
_PORTFOLIOS_HEADING = "Portfolios"
_OFFICES_HEADING = "Offices held today"
_MINISTRIES_FOLD_SUMMARY = "No longer printed"
_FORMER_MINISTRIES_HEADING = "Former ministries and portfolios"
_FORMER_OFFICES_HEADING = "Offices no longer printed"
_FORMER_LABEL = "Former"
_PRINTED_AS_HEADING = "Printed as"
_SEE_ALSO_HEADING = "See also"
_MINISTRY_SEARCH_LINK_TEXT = "Search questions to this ministry"
_MINISTRY_PARAMETER = "ministry"
_MINISTRY_REPORTS_HEADING = "Questions"
_MINISTRY_BUDGET_HEADS_HEADING = "Budget debates"
_QUESTION_NOUN = "question"
_QUESTIONS_NOUN = "questions"
_ALL_MINISTRY_REPORTS_PAGE_SIZE = 1_000_000
_MINISTRY_NAME_SLOT = "{name}"
_MINISTRY_DATE_SLOT = "{date}"
_MINISTRY_VACANT_TEMPLATE = "Vacant since {date}"
_MINISTRY_RENAMED_TEMPLATE = "Renamed Ministry of {name}, {date}"
_MINISTRY_SEE_ALSO_TO_OTHER_TEMPLATE = (
    "Work taken over by the new Ministry of {name}, {date}"
)
_MINISTRY_SEE_ALSO_FROM_OTHER_TEMPLATE = (
    "Took over work from the Ministry of {name}, {date}"
)
_MINISTRY_SOURCE_TEMPLATE = "Source: {name}"
_NOTES_HEADING = "Notes"
# NOTE: the same as NOTES_HEADING_ID and FOOTNOTE_BACK_LINK_NAME in app/src/constants/constants.ts
_NOTES_HEADING_ID = "notes"
_FOOTNOTE_BACK_LINK_NAME = "Back to text"
_FOOTNOTE_BACK_LINK_TEXT = "^"
_MINISTRY_NUMBER_SLOT = "{number}"
_MINISTRY_EARLIER_NAME_SLOT = "{earlier_name}"
_MINISTRY_LATER_NAME_SLOT = "{later_name}"
_MINISTRY_NOTE_RENAME_TEMPLATE = "{earlier_name} was renamed {later_name} {date}."
_MINISTRY_NOTE_MARKER_NAME_TEMPLATE = "{number}, earlier names of {name}"
_MINISTRY_NOTE_DATE_IN_PREFIX = "in "
_MINISTRY_NOTE_DATE_ON_PREFIX = "on "
_MINISTRY_SOURCE_SITE_HOST = "openhansard.sg"
_MINISTRY_SOURCE_REPORT_PATH_PREFIX = "/reports/"
_MINISTRY_SOURCE_REPORT_LINK_TEXT = "Hansard"
_MINISTRY_SOURCE_HOST_WWW_PREFIX = "www."
_MINISTRY_PRIME_MINISTERS_OFFICE_NAME = "Prime Minister's Office"
_MINISTRY_ACTING_PREFIX = "Acting "
_MINISTRY_HOLDER_ROLE_SEPARATOR = ", "
_MINISTRY_YEAR_TEXT_LENGTH = 4
_MINISTRY_MONTH_TEXT_LENGTH = 7
_MINISTRY_BLANK_ROLE = ""
_MINISTRY_ROLE_ORDER = (
    "Prime Minister",
    "Deputy Prime Minister",
    "First Deputy Prime Minister",
    "Second Deputy Prime Minister",
    "Minister",
    "Acting Minister",
    "Minister (Covering)",
    "Second Minister",
    "Coordinating Minister",
    "Senior Minister",
    "Minister Mentor",
    "Senior Minister of State",
    "Minister of State",
    "Senior Parliamentary Secretary",
    "Parliamentary Secretary",
    "Minister-in-charge",
    "Acting Minister-in-charge",
    "Assistant Minister",
    "",
)
_OFFICE_NOTE_READING_SLOT = "{reading}"
_OFFICE_NOTE_COUNT_SLOT = "{n}"
_OFFICE_NOTE_TOTAL_SLOT = "{m}"
_OFFICE_NOTE_MINUTES_SLOT = "{minutes}"
_OFFICE_MISREAD_NOTE_BOTH_SIDES = 'Likely misprint: Parliament\'s website lists "{reading}" at the sittings before and after.'
_OFFICE_MISREAD_NOTE_BEFORE = (
    'Likely misprint: Parliament\'s website lists "{reading}" at the sittings before.'
)
_OFFICE_MISREAD_NOTE_AFTER = (
    'Likely misprint: Parliament\'s website lists "{reading}" at the sittings after.'
)
_OFFICE_MINUTES_NOTE_OPENING = (
    "Title differs in minutes: Parliament's debate record and its sitting minutes disagree on this office title. "
    "This site shows the debate record's title without correcting either record."
)
_OFFICE_MINUTES_NOTE_SOME = (
    'The minutes list "{minutes}" for {n} of these {m} sittings.'
)
_OFFICE_MINUTES_NOTE_ONE = 'The minutes list "{minutes}" for this sitting.'
_OFFICE_NOTE_SEPARATOR = " "
_DATE_RANGE_SEPARATOR = " to "
_MIN_PRINTED_NAME_COUNT = 2


def _get_ministry_link_html(slug: str, name: str) -> str:
    return _get_link_html(
        f"{MINISTRY_PATH_PREFIX}{quote(slug, safe=NO_SAFE_CHARACTERS)}", name
    )


def _get_template_with_link_html(template: str, link_slot: str, link_html: str) -> str:
    before_link, _, after_link = template.partition(link_slot)
    return f"{escape(before_link)}{link_html}{escape(after_link)}"


def _get_date_range_text(first_date: date, last_date: date) -> str:
    if first_date == last_date:
        return get_sitting_date_label(first_date)
    return f"{get_sitting_date_label(first_date)}{_DATE_RANGE_SEPARATOR}{get_sitting_date_label(last_date)}"


def _get_ministry_years_text(first_date: date, last_date: date) -> str:
    if first_date.year == last_date.year:
        return str(first_date.year)
    return f"{first_date.year}{_DATE_RANGE_SEPARATOR}{last_date.year}"


def _get_effective_date_printed_text(effective_date_printed: str) -> str:
    if len(effective_date_printed) == _MINISTRY_YEAR_TEXT_LENGTH:
        return effective_date_printed
    effective_date = get_effective_date(effective_date_printed)
    if len(effective_date_printed) == _MINISTRY_MONTH_TEXT_LENGTH:
        return f"{effective_date:%B} {effective_date.year}"
    return get_sitting_date_label(effective_date)


def _join_names(names: list[str]) -> str:
    return "".join(
        f"{_get_name_list_separator(index, len(names))}{name}"
        for index, name in enumerate(names)
    )


def _get_ministry_role_group_line(role: str, names: list[str]) -> str:
    joined_names = _join_names(names)
    if not role.startswith(_MINISTRY_ACTING_PREFIX):
        return joined_names
    return f"{joined_names}{_MINISTRY_HOLDER_ROLE_SEPARATOR}{role}"


def _get_ministry_holder_lines(
    holders: list[MinistryIndexHolderData], is_prime_ministers_office: bool
) -> list[str]:
    if is_prime_ministers_office:
        return [
            f"{holder.name}{_MINISTRY_HOLDER_ROLE_SEPARATOR}{holder.role}"
            for holder in holders
        ]
    role_to_names: dict[str, list[str]] = {}
    for holder in holders:
        role_to_names.setdefault(holder.role, []).append(holder.name)
    return [
        _get_ministry_role_group_line(role, names)
        for role, names in role_to_names.items()
    ]


def _get_ministry_entry_lines(
    entry: MinistryIndexEntryData, is_former: bool
) -> list[str]:
    if is_former:
        return [
            _get_ministry_years_text(entry.first_sitting_date, entry.last_sitting_date)
        ]
    holder_lines = _get_ministry_holder_lines(
        entry.holders, entry.name == _MINISTRY_PRIME_MINISTERS_OFFICE_NAME
    )
    if entry.vacant_since is None:
        return holder_lines
    return [
        *holder_lines,
        _MINISTRY_VACANT_TEMPLATE.replace(
            _MINISTRY_DATE_SLOT, get_sitting_date_label(entry.vacant_since)
        ),
    ]


def _get_ministry_note_id(footnote_number: int) -> str:
    return f"ministry-note-{footnote_number}"


def _get_ministry_note_ref_id(footnote_number: int) -> str:
    return f"{_get_ministry_note_id(footnote_number)}-ref"


def _get_ministry_note_marker_html(footnote_number: int, name: str) -> str:
    marker_name = _MINISTRY_NOTE_MARKER_NAME_TEMPLATE.replace(
        _MINISTRY_NUMBER_SLOT, str(footnote_number)
    ).replace(_MINISTRY_NAME_SLOT, name)
    return (
        f'<sup><a id="{_get_ministry_note_ref_id(footnote_number)}" '
        f'href="#{_get_ministry_note_id(footnote_number)}" '
        f'aria-label="{escape(marker_name)}">{footnote_number}</a></sup>'
    )


def _get_ministry_entry_item_html(
    entry: MinistryIndexEntryData,
    is_former: bool,
    slug_to_footnote_number: dict[str, int],
) -> str:
    line_items = "".join(
        f"<p>{escape(line)}</p>" for line in _get_ministry_entry_lines(entry, is_former)
    )
    footnote_number = slug_to_footnote_number.get(entry.slug)
    marker_html = (
        ""
        if footnote_number is None
        else _get_ministry_note_marker_html(footnote_number, entry.name)
    )
    return (
        f"<li>{_get_ministry_link_html(entry.slug, entry.name)}"
        f"{marker_html}{line_items}</li>"
    )


def _get_ministry_group_lines(
    heading_level: int,
    heading: str,
    entries: list[MinistryIndexEntryData],
    is_former: bool,
    slug_to_footnote_number: dict[str, int],
) -> list[str]:
    if entries == []:
        return []
    return [
        f"<h{heading_level}>{escape(heading)} ({len(entries):,})</h{heading_level}>",
        "<ul>",
        *[
            _get_ministry_entry_item_html(entry, is_former, slug_to_footnote_number)
            for entry in entries
        ],
        "</ul>",
    ]


def _get_ministry_fold_lines(
    response: GetAllMinistriesResponse, slug_to_footnote_number: dict[str, int]
) -> list[str]:
    former_count = len(response.former_ministries) + len(response.former_offices)
    if former_count == 0:
        return []
    return [
        f"<h2>{escape(_MINISTRIES_FOLD_SUMMARY)} ({former_count:,})</h2>",
        *_get_ministry_group_lines(
            3,
            _FORMER_MINISTRIES_HEADING,
            response.former_ministries,
            True,
            slug_to_footnote_number,
        ),
        *_get_ministry_group_lines(
            3,
            _FORMER_OFFICES_HEADING,
            response.former_offices,
            True,
            slug_to_footnote_number,
        ),
    ]


def _get_ministry_entries_with_renames(
    response: GetAllMinistriesResponse,
) -> list[MinistryIndexEntryData]:
    return [
        entry
        for entry in [
            *response.ministries,
            *response.portfolios,
            *response.offices,
            *response.former_ministries,
            *response.former_offices,
        ]
        if entry.renames != []
    ]


def _get_ministry_note_date_text(effective_date_printed: str) -> str:
    is_reduced_precision = (
        len(effective_date_printed) == _MINISTRY_YEAR_TEXT_LENGTH
        or len(effective_date_printed) == _MINISTRY_MONTH_TEXT_LENGTH
    )
    prefix = (
        _MINISTRY_NOTE_DATE_IN_PREFIX
        if is_reduced_precision
        else _MINISTRY_NOTE_DATE_ON_PREFIX
    )
    return f"{prefix}{_get_effective_date_printed_text(effective_date_printed)}"


def _get_ministry_source_link_html(source_url: str) -> str:
    source_address = urlsplit(source_url)
    if (
        source_address.netloc == _MINISTRY_SOURCE_SITE_HOST
        and source_address.path.startswith(_MINISTRY_SOURCE_REPORT_PATH_PREFIX)
    ):
        return _get_link_html(source_address.path, _MINISTRY_SOURCE_REPORT_LINK_TEXT)
    return _get_link_html(
        source_url, source_address.netloc.removeprefix(_MINISTRY_SOURCE_HOST_WWW_PREFIX)
    )


def _get_ministry_note_rename_line(rename: MinistryIndexRenameData) -> str:
    return (
        _MINISTRY_NOTE_RENAME_TEMPLATE.replace(
            _MINISTRY_EARLIER_NAME_SLOT, rename.earlier_name
        )
        .replace(_MINISTRY_LATER_NAME_SLOT, rename.later_name)
        .replace(
            _MINISTRY_DATE_SLOT,
            _get_ministry_note_date_text(rename.effective_date_printed),
        )
    )


def _get_ministry_note_source_run_html(
    renames: list[MinistryIndexRenameData],
) -> str:
    rename_lines = " ".join(
        escape(_get_ministry_note_rename_line(rename)) for rename in renames
    )
    return f"{rename_lines} ({_get_ministry_source_link_html(renames[-1].source_url)})"


def _get_ministry_note_item_html(
    footnote_number: int, entry: MinistryIndexEntryData
) -> str:
    back_link = (
        f'<a href="#{_get_ministry_note_ref_id(footnote_number)}" '
        f'aria-label="{escape(_FOOTNOTE_BACK_LINK_NAME)}">'
        f"{_FOOTNOTE_BACK_LINK_TEXT}</a>"
    )
    source_runs = " ".join(
        _get_ministry_note_source_run_html(list(renames))
        for _, renames in groupby(entry.renames, key=attrgetter("source_url"))
    )
    return (
        f'<li id="{_get_ministry_note_id(footnote_number)}">'
        f"<p>{back_link} {source_runs}</p></li>"
    )


def _get_ministry_notes_lines(
    entries_with_renames: list[MinistryIndexEntryData],
) -> list[str]:
    if entries_with_renames == []:
        return []
    return [
        f'<section aria-labelledby="{_NOTES_HEADING_ID}">'
        f'<h2 id="{_NOTES_HEADING_ID}">'
        f"{escape(_NOTES_HEADING)}</h2><ol>",
        *[
            _get_ministry_note_item_html(footnote_number, entry)
            for footnote_number, entry in enumerate(entries_with_renames, start=1)
        ],
        "</ol></section>",
    ]


def _get_ministries_html(response: GetAllMinistriesResponse) -> str:
    entries_with_renames = _get_ministry_entries_with_renames(response)
    slug_to_footnote_number = {
        entry.slug: footnote_number
        for footnote_number, entry in enumerate(entries_with_renames, start=1)
    }
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(_MINISTRIES_TITLE)}</h1>",
            *_get_ministry_group_lines(
                2,
                _MINISTRIES_HEADING,
                response.ministries,
                False,
                slug_to_footnote_number,
            ),
            *_get_ministry_group_lines(
                2,
                _PORTFOLIOS_HEADING,
                response.portfolios,
                False,
                slug_to_footnote_number,
            ),
            *_get_ministry_group_lines(
                2,
                _OFFICES_HEADING,
                response.offices,
                False,
                slug_to_footnote_number,
            ),
            *_get_ministry_fold_lines(response, slug_to_footnote_number),
            *_get_ministry_notes_lines(entries_with_renames),
            "</main>",
        ]
    )


def _get_ministry_rename_line(rename: MinistryRenameData) -> str:
    return _MINISTRY_RENAMED_TEMPLATE.replace(_MINISTRY_NAME_SLOT, rename.name).replace(
        _MINISTRY_DATE_SLOT,
        _get_effective_date_printed_text(rename.effective_date_printed),
    )


def _get_ministry_source_html(source_title: str, source_url: str) -> str:
    return _get_template_with_link_html(
        _MINISTRY_SOURCE_TEMPLATE,
        _MINISTRY_NAME_SLOT,
        _get_link_html(source_url, source_title),
    )


def _get_ministry_printed_name_item_html(printed_name: MinistryPrintedNameData) -> str:
    renamed_to = printed_name.renamed_to
    rename_lines = (
        []
        if renamed_to is None
        else [
            f"<p>{escape(_get_ministry_rename_line(renamed_to))}</p>",
            f"<p>{_get_ministry_source_html(renamed_to.source_title, renamed_to.source_url)}</p>",
        ]
    )
    return "".join(
        [
            "<li>",
            f"<p>{escape(printed_name.name)}</p>",
            f"<p>{escape(_get_date_range_text(printed_name.first_sitting_date, printed_name.last_sitting_date))}</p>",
            *rename_lines,
            "</li>",
        ]
    )


def _get_ministry_printed_as_lines(response: GetMinistryResponse) -> list[str]:
    if len(response.names) < _MIN_PRINTED_NAME_COUNT:
        return []
    return [
        f"<h2>{escape(_PRINTED_AS_HEADING)}</h2>",
        "<ul>",
        *[_get_ministry_printed_name_item_html(name) for name in response.names],
        "</ul>",
    ]


def _get_office_misread_note_template(
    neighbour_side: OfficeMisreadNeighbourSide,
) -> str:
    if neighbour_side == OfficeMisreadNeighbourSide.BOTH:
        return _OFFICE_MISREAD_NOTE_BOTH_SIDES
    if neighbour_side == OfficeMisreadNeighbourSide.BEFORE:
        return _OFFICE_MISREAD_NOTE_BEFORE
    return _OFFICE_MISREAD_NOTE_AFTER


def _get_office_misread_note(misread: OfficeMisreadData) -> str:
    return _get_office_misread_note_template(misread.neighbour_side).replace(
        _OFFICE_NOTE_READING_SLOT, misread.neighbour_office_printed
    )


def _get_office_minutes_sentence(
    minutes_title: MinutesTitleData, sitting_count: int
) -> str:
    if sitting_count == 1:
        return _OFFICE_MINUTES_NOTE_ONE.replace(
            _OFFICE_NOTE_MINUTES_SLOT, minutes_title.office_printed
        )
    return (
        _OFFICE_MINUTES_NOTE_SOME.replace(
            _OFFICE_NOTE_COUNT_SLOT, f"{minutes_title.sitting_count:,}"
        )
        .replace(_OFFICE_NOTE_TOTAL_SLOT, f"{sitting_count:,}")
        .replace(_OFFICE_NOTE_MINUTES_SLOT, minutes_title.office_printed)
    )


def _get_office_range_note(printed_range: PrintedRangeData) -> str:
    sentences: list[str] = []
    if printed_range.misread is not None:
        sentences.append(_get_office_misread_note(printed_range.misread))
    if printed_range.minutes_titles != []:
        sentences.append(_OFFICE_MINUTES_NOTE_OPENING)
    for minutes_title in printed_range.minutes_titles:
        sentences.append(
            _get_office_minutes_sentence(minutes_title, printed_range.sitting_count)
        )
    return _OFFICE_NOTE_SEPARATOR.join(sentences)


def _get_ministry_range_item_html(printed_range: PrintedRangeData) -> str:
    note = _get_office_range_note(printed_range)
    note_html = "" if note == "" else f"<p>{escape(note)}</p>"
    period = _get_date_range_text(
        printed_range.first_print.sitting_date, printed_range.last_print.sitting_date
    )
    return "".join(
        [
            "<li>",
            f"<p>{escape(printed_range.office_printed)}</p>",
            f"<p>{escape(period)}</p>",
            note_html,
            "</li>",
        ]
    )


@dataclass(frozen=True)
class _MinistryLaneRow:
    holder: MinistryPageHolderData
    printed_ranges: list[PrintedRangeData]


def _get_printed_range_first_print_date(printed_range: PrintedRangeData) -> date:
    return printed_range.first_print.sitting_date


def _get_ministry_lane_row_sort_key(lane_row: _MinistryLaneRow) -> tuple[date, str]:
    return (
        lane_row.printed_ranges[0].first_print.sitting_date,
        lane_row.holder.name,
    )


def _get_ministry_role_to_lane_rows(
    holders: list[MinistryPageHolderData],
) -> dict[str, list[_MinistryLaneRow]]:
    role_to_lane_rows: dict[str, list[_MinistryLaneRow]] = {}
    for holder in holders:
        role_to_printed_ranges: dict[str, list[PrintedRangeData]] = {}
        for printed_range in sorted(
            (
                printed_range
                for membership in holder.memberships
                for printed_range in membership.ranges
            ),
            key=_get_printed_range_first_print_date,
        ):
            for lane in printed_range.lanes:
                role_to_printed_ranges.setdefault(lane.role, []).append(printed_range)
        for role, printed_ranges in role_to_printed_ranges.items():
            role_to_lane_rows.setdefault(role, []).append(
                _MinistryLaneRow(holder=holder, printed_ranges=printed_ranges)
            )
    return role_to_lane_rows


def _get_ministry_role_rank(role: str) -> int:
    if role == _MINISTRY_BLANK_ROLE:
        return len(_MINISTRY_ROLE_ORDER)
    try:
        return _MINISTRY_ROLE_ORDER.index(role)
    except ValueError:
        return len(_MINISTRY_ROLE_ORDER) - 1


def _get_ministry_role_sort_key(role: str) -> tuple[int, str]:
    return (_get_ministry_role_rank(role), role)


def _get_ministry_lane_row_item_html(lane_row: _MinistryLaneRow) -> str:
    holder = lane_row.holder
    holder_link_html = _get_link_html(
        f"{_PEOPLE_PATH}/{holder.person_id}-{holder.person_slug}", holder.name
    )
    return "".join(
        [
            "<li>",
            holder_link_html,
            "<ul>",
            *[
                _get_ministry_range_item_html(printed_range)
                for printed_range in lane_row.printed_ranges
            ],
            "</ul>",
            "</li>",
        ]
    )


def _get_ministry_lane_lines(response: GetMinistryResponse) -> list[str]:
    role_to_lane_rows = _get_ministry_role_to_lane_rows(response.holders)
    lane_lines: list[str] = []
    for role in sorted(role_to_lane_rows, key=_get_ministry_role_sort_key):
        label = response.name if role == _MINISTRY_BLANK_ROLE else role
        lane_lines.extend(
            [
                f"<h2>{escape(label)}</h2>",
                "<ul>",
                *[
                    _get_ministry_lane_row_item_html(lane_row)
                    for lane_row in sorted(
                        role_to_lane_rows[role], key=_get_ministry_lane_row_sort_key
                    )
                ],
                "</ul>",
            ]
        )
    return lane_lines


def _get_ministry_see_also_item_html(see_also: MinistrySeeAlsoData) -> str:
    template = (
        _MINISTRY_SEE_ALSO_TO_OTHER_TEMPLATE
        if see_also.direction == MinistrySeeAlsoDirection.TO_OTHER
        else _MINISTRY_SEE_ALSO_FROM_OTHER_TEMPLATE
    )
    line_html = _get_template_with_link_html(
        template.replace(
            _MINISTRY_DATE_SLOT,
            _get_effective_date_printed_text(see_also.effective_date_printed),
        ),
        _MINISTRY_NAME_SLOT,
        _get_ministry_link_html(see_also.slug, see_also.name),
    )
    return (
        f"<li><p>{line_html}</p>"
        f"<p>{_get_ministry_source_link_html(see_also.source_url)}</p></li>"
    )


def _get_ministry_see_also_lines(response: GetMinistryResponse) -> list[str]:
    if response.see_also == []:
        return []
    return [
        f"<h2>{escape(_SEE_ALSO_HEADING)}</h2>",
        "<ul>",
        *[_get_ministry_see_also_item_html(see_also) for see_also in response.see_also],
        "</ul>",
    ]


def _get_ministry_former_lines(response: GetMinistryResponse) -> list[str]:
    if not response.is_former:
        return []
    return [f"<p>{escape(_FORMER_LABEL)}</p>"]


def _get_ministry_search_lines(response: GetMinistryResponse) -> list[str]:
    if not response.is_ministry_with_questions:
        return []
    search_query = urlencode({_MINISTRY_PARAMETER: response.slug})
    return [
        f"<p>{_get_link_html(f'{_SEARCH_PATH}?{search_query}', _MINISTRY_SEARCH_LINK_TEXT)}</p>"
    ]


def _get_ministry_parliament_report_lines(
    parliament_number: int, reports: list[MinistryReportData]
) -> list[str]:
    return [
        f"<h3>{escape(_get_parliament_label(parliament_number))}</h3>",
        "<ol>",
        *[
            _get_report_item_html(
                report.report_slug,
                report.title,
                report.sitting_date,
                report.report_type,
                _NO_ANCHOR,
            )
            for report in reports
        ],
        "</ol>",
    ]


def _get_ministry_report_lines(
    response: GetMinistryResponse, reports: list[MinistryReportData]
) -> list[str]:
    if reports == []:
        return []
    parliament_number_to_reports: dict[int, list[MinistryReportData]] = {}
    for report in reports:
        parliament_number_to_reports.setdefault(report.parliament_number, []).append(
            report
        )
    noun = _QUESTION_NOUN if len(reports) == 1 else _QUESTIONS_NOUN
    return [
        f"<h2>{_MINISTRY_REPORTS_HEADING}</h2>",
        *_get_ministry_search_lines(response),
        f"<p>{len(reports):,} {noun}</p>",
        *[
            line
            for parliament_number in sorted(parliament_number_to_reports, reverse=True)
            for line in _get_ministry_parliament_report_lines(
                parliament_number, parliament_number_to_reports[parliament_number]
            )
        ],
    ]


def _get_ministry_budget_head_item_html(budget_head: MinistryBudgetHeadData) -> str:
    title_link_html = _get_budget_report_link_html(
        budget_head.debates[0].report_slug, get_budget_title(budget_head.financial_year)
    )
    return f"{title_link_html}<br>{_get_budget_debate_links_html(budget_head.debates)}"


def _get_ministry_budget_year_head_html(budget_head: MinistryBudgetHeadData) -> str:
    head_name = budget_head.body_printed or ""
    if head_name == "" and budget_head.head_code is not None:
        head_name = _get_budget_heads_text([budget_head.head_code])
    return _BUDGET_PART_SEPARATOR.join(
        [
            _get_budget_report_link_html(budget_head.debates[0].report_slug, head_name),
            _get_budget_debate_links_html(budget_head.debates),
        ]
    )


# NOTE: the same rows as app/src/components/ministries/ListMinistryBudgetHeads.tsx, where a year with one head links its title and a year with several names each head
def _get_ministry_budget_year_item_html(
    financial_year: int, budget_heads: list[MinistryBudgetHeadData]
) -> str:
    joined_ministry_name = budget_heads[0].joined_ministry_name
    if len(budget_heads) == 1 and joined_ministry_name is None:
        return _get_ministry_budget_head_item_html(budget_heads[0])
    title = get_budget_title(financial_year)
    if joined_ministry_name is not None:
        title = f"{title}{_BUDGET_PART_SEPARATOR}{joined_ministry_name}"
    development_heads = [
        budget_head
        for budget_head in budget_heads
        if budget_head.side == BudgetSide.DEVELOPMENT
    ]
    other_heads = [
        budget_head
        for budget_head in budget_heads
        if budget_head.side != BudgetSide.DEVELOPMENT
    ]
    lines = [
        escape(title),
        *[_get_ministry_budget_year_head_html(head) for head in other_heads],
    ]
    if development_heads:
        lines.append(_BUDGET_DEVELOPMENT_ESTIMATES_LABEL)
    return "<br>".join(
        [
            *lines,
            *[_get_ministry_budget_year_head_html(head) for head in development_heads],
        ]
    )


def _get_ministry_html(
    response: GetMinistryResponse, reports: list[MinistryReportData]
) -> str:
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(response.name)}</h1>",
            *_get_ministry_former_lines(response),
            *_get_ministry_printed_as_lines(response),
            *_get_ministry_lane_lines(response),
            *_get_ministry_see_also_lines(response),
            *_get_ministry_report_lines(response, reports),
            *_get_budget_list_lines(
                _MINISTRY_BUDGET_HEADS_HEADING,
                [
                    _get_ministry_budget_year_item_html(
                        financial_year, list(budget_heads)
                    )
                    for financial_year, budget_heads in groupby(
                        response.budget_heads,
                        key=lambda budget_head: budget_head.financial_year,
                    )
                ],
            ),
            "</main>",
        ]
    )


def _get_ministries_page_text_html() -> str:
    try:
        with Session(engine) as session:
            return _get_ministries_html(office_service.get_all_ministries(session))
    except DataError:
        return _NO_PAGE_TEXT


_ORGANISATIONS_PATH = "/organisations"
_ORGANISATIONS_TITLE = "Organisations"
_ORGANISATION_LAST_YEAR_PREFIX = "Until "
_WORDS_PARAMETER = "q"
_DATE_FROM_PARAMETER = "from"
_DATE_TO_PARAMETER = "to"
_SHORT_FORM_WORD_SEPARATOR = re.compile(r"[ -]")


def _get_organisation_search_path(organisation: OrganisationData) -> str:
    parameters = [
        (_WORDS_PARAMETER, _get_app_search_value(organisation.search)),
    ]
    if organisation.date_from is not None:
        parameters.append((_DATE_FROM_PARAMETER, organisation.date_from.isoformat()))
    if organisation.date_to is not None:
        parameters.append((_DATE_TO_PARAMETER, organisation.date_to.isoformat()))
    return f"{_SEARCH_PATH}?{urlencode(parameters)}"


# NOTE: the same rule as formatOrganisationShortForm in app/src/lib/organisations.ts, which leaves out a short form the name already opens with, such as JTC Corporation
def _get_organisation_short_form_text(organisation: OrganisationData) -> str:
    first_word = _SHORT_FORM_WORD_SEPARATOR.split(organisation.name)[0]
    if organisation.short_form == "" or organisation.short_form == first_word:
        return ""
    return f" ({organisation.short_form})"


def _get_organisation_years_html(organisation: OrganisationData) -> str:
    if not organisation.is_former:
        return ""
    if organisation.last_year is None:
        return ""
    if organisation.first_year is None:
        return f"<p>{_ORGANISATION_LAST_YEAR_PREFIX}{organisation.last_year}</p>"
    if organisation.first_year == organisation.last_year:
        return f"<p>{organisation.first_year}</p>"
    return f"<p>{organisation.first_year}{_DATE_RANGE_SEPARATOR}{organisation.last_year}</p>"


def _get_organisation_item_html(organisation: OrganisationData) -> str:
    link_html = _get_link_html(
        _get_organisation_search_path(organisation), organisation.name
    )
    return (
        f"<li>{link_html}{escape(_get_organisation_short_form_text(organisation))}"
        f"{_get_organisation_years_html(organisation)}</li>"
    )


def _get_organisation_group_lines(group: OrganisationGroupData) -> list[str]:
    heading_html = (
        escape(group.heading)
        if group.ministry_slug is None
        else _get_link_html(
            f"{_MINISTRIES_PATH}/{quote(group.ministry_slug, safe=NO_SAFE_CHARACTERS)}",
            group.heading,
        )
    )
    return [
        f"<h2>{heading_html}</h2><ul>",
        *[
            _get_organisation_item_html(organisation)
            for organisation in group.organisations
        ],
        "</ul>",
    ]


def _get_organisations_html(response: GetAllOrganisationsResponse) -> str:
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(_ORGANISATIONS_TITLE)}</h1>",
            *[
                line
                for group in response.groups
                for line in _get_organisation_group_lines(group)
            ],
            "</main>",
        ]
    )


def _get_organisations_page_text_html() -> str:
    try:
        with Session(engine) as session:
            return _get_organisations_html(
                organisation_service.get_all_organisations(session)
            )
    except DataError:
        return _NO_PAGE_TEXT


def _get_ministry_page_text_html(ministry_slug: str) -> str:
    try:
        with Session(engine) as session:
            ministry = office_service.get_ministry(ministry_slug, session)
            return _get_ministry_html(
                ministry,
                (
                    ministry_report_service.get_ministry_reports(
                        ministry.slug,
                        _FIRST_PAGE,
                        _ALL_MINISTRY_REPORTS_PAGE_SIZE,
                        session,
                    ).reports
                    if ministry.is_ministry_with_questions
                    else []
                ),
            )
    except OfficeMinistryNotFoundException:
        return _NO_PAGE_TEXT
    except DataError:
        return _NO_PAGE_TEXT


_BUDGET_PATH = re.compile(r"^/budgets/(\d{4})$")
_BUDGET_STATEMENT_HEADING = "Budget Statement"
_BUDGET_COMMITTEE_HEADING = "Committee of Supply"
_BUDGET_TOTALS_HEADING = "Totals voted"
_BUDGET_APPROPRIATION_BILL_HEADING = "Appropriation Bill"
_BUDGET_SUPPLY_BILL_HEADING = "Supply Bill"
# NOTE: the record prints the Bill's title as APPROPRIATION BILL for every Budget to 1963 and as SUPPLY BILL or Supply Bill from 1964
_BUDGET_FIRST_SUPPLY_BILL_YEAR = 1964
_BUDGET_VOTE_ON_ACCOUNT_LABEL = "Vote on account"
_BUDGET_READING_SLOT = "{reading}"
_BUDGET_STATEMENT_IN_BILL_TEMPLATE = "The Budget speech was made in a {reading}."
_BUDGET_STATEMENT_IN_BILL_LINK_TEXT = "reading of the Appropriation Bill"
_BUDGET_YEAR_WITHOUT_TOTAL_TEXT = 2006
_BUDGET_NO_TOTALS_LINE = "Parliament's online record has no text for the last Committee of Supply debate on 9 March 2006. The totals are usually printed there."
_BUDGET_PERIOD_PREFIX = "Financial year "
_BUDGET_YEAR_SLOT = "{year}"
_BUDGET_YEAR_COVERED_TEMPLATE = "The record names {year} as the year covered."
_BUDGET_PAPER_CONNECTOR = " in Paper "
_BUDGET_PAPER_IGNORED_CHARACTERS = re.compile(r"[.\s]")
_BUDGET_ESTIMATES_LABEL = "Estimates"
_BUDGET_MAIN_ESTIMATES_LABEL = "Main Estimates"
_BUDGET_DEVELOPMENT_ESTIMATES_LABEL = "Development Estimates"
_BUDGET_HEAD_NOUN = "Head"
_BUDGET_HEADS_NOUN = "Heads"
_BUDGET_DATE_SLOT = "{date}"
_BUDGET_WITHOUT_DEBATE_TEMPLATE = "Voted without debate, {date}"
_BUDGET_PART_SEPARATOR = ", "
_BUDGET_HEAD_PATH = re.compile(
    rf"^/budgets/(\d{{4}})/head-({BUDGET_HEAD_CODE_PATTERN})$"
)
_BUDGET_HEAD_DATES_PREFIX = "Debated on "
_BUDGET_HEAD_SUBJECT_RAISERS_HEADING = "MPs who raised subjects"
_BUDGET_HEAD_MEMBERS_HEADING = "Members who spoke"
_BUDGET_HEAD_OFFICE_HOLDERS_HEADING = "Office holders who spoke"
_BUDGET_HEAD_ONE_SUM_HEADING = "Sum voted"
_BUDGET_HEAD_SUMS_HEADING = "Sums voted"
_BUDGET_HEAD_PRINTED_HEAD_TEMPLATE = (
    "This sum belongs here, though the record gives Head {head} instead."
)
# NOTE: the record prints a zero for the letter O on some heads, and the two look alike
_BUDGET_ZERO_HEAD_PRINTED = "0"
_BUDGET_ZERO_HEAD_TEXT = "0 (zero)"
_BUDGET_HEAD_MISPRINTED_FIGURE_LINE = "Parliament's copy gives this figure as shown."


def _get_budget_report_link_html(report_slug: str, text: str) -> str:
    return _get_link_html(
        f"{REPORT_PATH_PREFIX}{quote(report_slug, safe=NO_SAFE_CHARACTERS)}", text
    )


def _get_budget_date_link_html(report_slug: str, sitting_date: date) -> str:
    return _get_budget_report_link_html(
        report_slug, get_sitting_date_label(sitting_date)
    )


def _get_budget_row_html(name: str, detail_html: str) -> str:
    return f"{escape(name)}<br>{detail_html}"


def _get_budget_list_lines(heading: str, item_htmls: list[str]) -> list[str]:
    if not item_htmls:
        return []
    return [
        f"<h2>{escape(heading)}</h2>",
        "<ul>",
        *[f"<li>{item_html}</li>" for item_html in item_htmls],
        "</ul>",
    ]


# NOTE: a row links one report a sitting day, the first in the record's order, as getFirstDebateOfEachDate does in app/src/lib/budget.ts
def _get_budget_debate_links_html(debates: list[BudgetDebateData]) -> str:
    sitting_date_to_report_slug: dict[date, str] = {}
    for debate in debates:
        sitting_date_to_report_slug.setdefault(debate.sitting_date, debate.report_slug)
    return _join_names(
        [
            _get_budget_date_link_html(report_slug, sitting_date)
            for sitting_date, report_slug in sitting_date_to_report_slug.items()
        ]
    )


def _get_budget_statement_item_htmls(budget: GetBudgetResponse) -> list[str]:
    reading = budget.statement_in_bill_reading
    if reading is None:
        return [
            _get_budget_row_html(
                statement.title, _get_budget_debate_links_html(statement.reports)
            )
            for statement in budget.statements
        ]
    sentence_html = _get_template_with_link_html(
        _BUDGET_STATEMENT_IN_BILL_TEMPLATE,
        _BUDGET_READING_SLOT,
        _get_budget_report_link_html(
            reading.report_slug, _BUDGET_STATEMENT_IN_BILL_LINK_TEXT
        ),
    )
    return [
        f"{sentence_html}<br>{escape(get_sitting_date_label(reading.sitting_date))}"
    ]


def _get_budget_heads_text(heads_printed: list[str]) -> str:
    noun = _BUDGET_HEAD_NOUN if len(heads_printed) == 1 else _BUDGET_HEADS_NOUN
    return f"{noun} {_join_names(heads_printed)}"


def _get_budget_head_item_html(head: BudgetHeadData) -> str:
    date_links_html = _get_budget_debate_links_html(head.debates)
    detail_html = date_links_html
    if head.head_printed is not None:
        head_text = _get_budget_heads_text([head.head_printed])
        detail_html = f"{escape(head_text)}{_BUDGET_PART_SEPARATOR}{date_links_html}"
    if head.body_printed is None:
        return detail_html
    head_link_html = _get_budget_report_link_html(
        head.debates[0].report_slug, head.body_printed
    )
    return f"{head_link_html}<br>{detail_html}"


def _get_budget_section_item_htmls(section: BudgetHeadSectionData) -> list[str]:
    return [
        *[_get_budget_head_item_html(head) for head in section.heads],
        *[
            _get_budget_row_html(
                _get_budget_heads_text(unnamed.heads_printed),
                _get_template_with_link_html(
                    _BUDGET_WITHOUT_DEBATE_TEMPLATE,
                    _BUDGET_DATE_SLOT,
                    _get_budget_date_link_html(
                        unnamed.report_slug, unnamed.sitting_date
                    ),
                ),
            )
            for unnamed in section.unnamed
        ],
    ]


# NOTE: the same headings as app/src/components/budgets/ListBudgetHeads.tsx, where a Main list beside a Development list reads "Estimates"
def _get_budget_committee_heading(
    side: Optional[BudgetSide], is_numbered_apart: bool
) -> str:
    if not is_numbered_apart:
        return _BUDGET_COMMITTEE_HEADING
    estimates_label = (
        _BUDGET_DEVELOPMENT_ESTIMATES_LABEL
        if side == BudgetSide.DEVELOPMENT
        else _BUDGET_ESTIMATES_LABEL
    )
    return f"{_BUDGET_COMMITTEE_HEADING}{_BUDGET_PART_SEPARATOR}{estimates_label}"


def _get_budget_committee_lines(budget: GetBudgetResponse) -> list[str]:
    vote_on_account_item_htmls = []
    if budget.vote_on_account is not None:
        vote_on_account_item_htmls.append(
            _get_budget_row_html(
                _BUDGET_VOTE_ON_ACCOUNT_LABEL,
                _get_budget_debate_links_html(budget.vote_on_account.reports),
            )
        )
    if not budget.head_sections:
        return _get_budget_list_lines(
            _BUDGET_COMMITTEE_HEADING, vote_on_account_item_htmls
        )
    lines = []
    for section_index, section in enumerate(budget.head_sections):
        item_htmls = _get_budget_section_item_htmls(section)
        if section_index == 0:
            item_htmls = [*vote_on_account_item_htmls, *item_htmls]
        lines.extend(
            _get_budget_list_lines(
                _get_budget_committee_heading(
                    section.side, len(budget.head_sections) > 1
                ),
                item_htmls,
            )
        )
    return lines


def _get_budget_estimates_label(side: Optional[BudgetSide]) -> str:
    if side == BudgetSide.MAIN:
        return _BUDGET_MAIN_ESTIMATES_LABEL
    if side == BudgetSide.DEVELOPMENT:
        return _BUDGET_DEVELOPMENT_ESTIMATES_LABEL
    return _BUDGET_ESTIMATES_LABEL


def _get_budget_total_item_html(total: BudgetTotalData) -> str:
    amount_text = total.amount_printed
    if total.wording_printed is not None:
        amount_text = f"{total.amount_printed} {total.wording_printed}"
    return escape(
        _BUDGET_PART_SEPARATOR.join(
            [_get_budget_estimates_label(total.side), amount_text]
        )
    )


def _get_budget_total_lines(budget: GetBudgetResponse) -> list[str]:
    if budget.totals:
        return _get_budget_list_lines(
            _BUDGET_TOTALS_HEADING,
            [_get_budget_total_item_html(total) for total in budget.totals],
        )
    if budget.financial_year != _BUDGET_YEAR_WITHOUT_TOTAL_TEXT:
        return []
    return [
        f"<h2>{escape(_BUDGET_TOTALS_HEADING)}</h2>",
        f"<p>{escape(_BUDGET_NO_TOTALS_LINE)}</p>",
    ]


# NOTE: the same as formatBudgetPapers in app/src/lib/budget.ts, where a paper that holds only the Development Estimates says so, and two prints that differ only in full stops and spaces are one paper, shown as first printed
def _get_budget_paper_lines(totals: list[BudgetTotalData]) -> list[str]:
    paper_key_to_paper_and_sides: dict[str, tuple[str, set[Optional[BudgetSide]]]] = {}
    for total in totals:
        if total.paper_printed is None:
            continue
        paper_key = _BUDGET_PAPER_IGNORED_CHARACTERS.sub("", total.paper_printed)
        _, sides = paper_key_to_paper_and_sides.setdefault(
            paper_key, (total.paper_printed, set())
        )
        sides.add(total.side)
    lines = []
    for paper, sides in paper_key_to_paper_and_sides.values():
        estimates_label = (
            _BUDGET_DEVELOPMENT_ESTIMATES_LABEL
            if sides == {BudgetSide.DEVELOPMENT}
            else _BUDGET_ESTIMATES_LABEL
        )
        lines.append(
            f"<p>{escape(f'{estimates_label}{_BUDGET_PAPER_CONNECTOR}{paper}')}</p>"
        )
    return lines


def _get_budget_bill_lines(budget: GetBudgetResponse) -> list[str]:
    supply_bill = budget.supply_bill
    if not supply_bill:
        return []
    item_htmls = []
    for reading_index, reading in enumerate(supply_bill):
        earlier_stages = {
            stage
            for earlier_reading in supply_bill[:reading_index]
            for stage in earlier_reading.stages
        }
        reading_label = reading.title
        if reading.stages:
            reading_label = get_bill_reading_label(
                reading.stages, reading.title, earlier_stages
            )
        item_htmls.append(
            _get_budget_row_html(
                reading_label,
                _get_budget_date_link_html(reading.report_slug, reading.sitting_date),
            )
        )
    heading = (
        _BUDGET_APPROPRIATION_BILL_HEADING
        if budget.financial_year < _BUDGET_FIRST_SUPPLY_BILL_YEAR
        else _BUDGET_SUPPLY_BILL_HEADING
    )
    return _get_budget_list_lines(heading, item_htmls)


def _get_budget_year_lines(financial_years: list[int]) -> list[str]:
    return [
        "<ul>",
        *[
            f"<li>{_get_link_html(f'{BUDGET_PATH_PREFIX}{financial_year}', get_budget_title(financial_year))}</li>"
            for financial_year in financial_years
        ],
        "</ul>",
    ]


# NOTE: where the record prints no period and the Budget began the year before, a line says which year it covers
def _get_budget_period_lines(budget: GetBudgetResponse) -> list[str]:
    if budget.period_printed is not None:
        return [f"<p>{escape(f'{_BUDGET_PERIOD_PREFIX}{budget.period_printed}')}</p>"]
    if budget.first_sitting_date.year >= budget.financial_year:
        return []
    year_covered_line = _BUDGET_YEAR_COVERED_TEMPLATE.replace(
        _BUDGET_YEAR_SLOT, str(budget.financial_year)
    )
    return [f"<p>{escape(year_covered_line)}</p>"]


def _get_budget_html(
    title: str, budget: GetBudgetResponse, financial_years: list[int]
) -> str:
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(title)}</h1>",
            *_get_budget_period_lines(budget),
            *_get_budget_paper_lines(budget.totals),
            *_get_budget_list_lines(
                _BUDGET_STATEMENT_HEADING, _get_budget_statement_item_htmls(budget)
            ),
            *_get_budget_committee_lines(budget),
            *_get_budget_total_lines(budget),
            *_get_budget_bill_lines(budget),
            *_get_budget_year_lines(financial_years),
            "</main>",
        ]
    )


def _get_budget_page_text_html(title: str, financial_year: int) -> str:
    try:
        with Session(engine) as session:
            return _get_budget_html(
                title,
                budget_service.get_budget(financial_year, session),
                budget_service.get_all_budgets(session).financial_years,
            )
    except BudgetNotFoundException:
        return _NO_PAGE_TEXT


def _get_budget_speaker_html(speaker: BudgetHeadSpeakerData) -> str:
    if speaker.person_id is None:
        return escape(speaker.name)
    return _get_link_html(
        get_person_path(speaker.person_id, speaker.person_slug), speaker.name
    )


def _get_budget_subject_link_html(subject: BudgetSubjectData) -> str:
    return _get_link_html(
        get_speech_path(subject.report_slug, subject.speech_ordinal, subject.anchor),
        subject.title,
    )


def _get_budget_vote_item_html(vote: BudgetVoteData) -> str:
    vote_html = escape(
        _BUDGET_PART_SEPARATOR.join(
            [_get_budget_estimates_label(vote.side), vote.amount_printed]
        )
    )
    notes = []
    if vote.is_figure_misprinted:
        notes.append(_BUDGET_HEAD_MISPRINTED_FIGURE_LINE)
    if vote.head_printed is not None:
        head_text = (
            _BUDGET_ZERO_HEAD_TEXT
            if vote.head_printed == _BUDGET_ZERO_HEAD_PRINTED
            else vote.head_printed
        )
        notes.append(_BUDGET_HEAD_PRINTED_HEAD_TEMPLATE.format(head=head_text))
    return "<br>".join([vote_html, *[escape(note) for note in notes]])


def _get_budget_head_vote_lines(votes: list[BudgetVoteData]) -> list[str]:
    heading = (
        _BUDGET_HEAD_ONE_SUM_HEADING if len(votes) == 1 else _BUDGET_HEAD_SUMS_HEADING
    )
    return _get_budget_list_lines(
        heading, [_get_budget_vote_item_html(vote) for vote in votes]
    )


def _get_budget_head_html(budget_head: GetBudgetHeadResponse) -> str:
    head_text = _get_budget_heads_text([budget_head.head_printed])
    year_link_html = _get_link_html(
        f"{BUDGET_PATH_PREFIX}{budget_head.financial_year}",
        get_budget_title(budget_head.financial_year),
    )
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(budget_head.body_printed or head_text)}</h1>",
            f"<p>{year_link_html}</p>",
            f"<p>{escape(head_text)}</p>",
            f"<p>{_BUDGET_HEAD_DATES_PREFIX}{_get_budget_debate_links_html(budget_head.debates)}</p>",
            *_get_budget_list_lines(
                _BUDGET_HEAD_SUBJECT_RAISERS_HEADING,
                [
                    "<br>".join(
                        [
                            _get_budget_speaker_html(raiser),
                            *[
                                _get_budget_subject_link_html(subject)
                                for subject in raiser.subjects
                            ],
                        ]
                    )
                    for raiser in budget_head.subject_raisers
                ],
            ),
            *_get_budget_list_lines(
                _BUDGET_HEAD_MEMBERS_HEADING,
                [_get_budget_speaker_html(member) for member in budget_head.members],
            ),
            *_get_budget_list_lines(
                _BUDGET_HEAD_OFFICE_HOLDERS_HEADING,
                [
                    f"{_get_budget_speaker_html(office_holder)}<br>{escape(office_holder.office_printed)}"
                    for office_holder in budget_head.office_holders
                ],
            ),
            *_get_budget_head_vote_lines(budget_head.votes),
            "</main>",
        ]
    )


def _get_budget_head_page_text_html(financial_year: int, head_code: str) -> str:
    try:
        with Session(engine) as session:
            return _get_budget_head_html(
                budget_service.get_budget_head(financial_year, head_code, session)
            )
    except BudgetNotFoundException:
        return _NO_PAGE_TEXT


def _get_coverage_page_text_html() -> str:
    try:
        with Session(engine) as session, Session(engine) as refresh_run_session:
            return _get_coverage_html(
                coverage_service.get_coverage(session, refresh_run_session),
                settings.contact_email,
            )
    except DataError:
        return _NO_PAGE_TEXT


def _get_people_page_text_html() -> str:
    try:
        with Session(engine) as session:
            return _get_people_html(
                person_service.get_all_persons(None, None, None, session).persons,
                _get_election_year_to_legislative_assembly_label(
                    parliament_service.get_all_parliaments(
                        session
                    ).legislative_assemblies
                ),
            )
    except DataError:
        return _NO_PAGE_TEXT


def _get_report_list_html(
    title: str, query_parameters: Mapping[str, str], parameters: _SearchPageParameters
) -> str:
    validate_can_search_reports(
        parameters.query,
        parameters.parliament_number,
        parameters.date_from,
        parameters.date_to,
        parameters.report_type,
        None,
        parameters.ministry_slug,
    )
    with Session(search_engine) as session:
        return _get_report_list_results_html(
            title,
            query_parameters,
            parameters,
            search_service.search_reports(
                parameters.query,
                parameters.parliament_number,
                parameters.date_from,
                parameters.date_to,
                parameters.report_type,
                None,
                parameters.ministry_slug,
                _get_search_sort(parameters.query, parameters.sort),
                parameters.page,
                _SEARCH_PAGE_SIZE,
                session,
            ),
        )


def _get_asked_by_person_id(parameters: _SearchPageParameters) -> Optional[int]:
    if parameters.is_asked:
        return parameters.person_id
    return None


# NOTE: the app opens Report matches at relevance, where speech matches open newest first
def _get_report_matches_sort(query: str, sort: Optional[SearchSort]) -> SearchSort:
    if _is_query_without_search_words(query) or sort is not None:
        return _get_search_sort(query, sort)
    return SearchSort.RELEVANCE


def _get_report_matches_html(
    title: str, query_parameters: Mapping[str, str], parameters: _SearchPageParameters
) -> str:
    validate_can_search_report_matches(
        parameters.query,
        parameters.parliament_number,
        parameters.date_from,
        parameters.date_to,
        parameters.report_type,
        parameters.person_id,
        parameters.act_sso_code,
        parameters.ministry_slug,
        _get_asked_by_person_id(parameters),
    )
    with Session(search_engine) as session:
        return _get_report_matches_results_html(
            title,
            query_parameters,
            parameters,
            search_service.search_report_matches(
                parameters.query,
                parameters.parliament_number,
                parameters.date_from,
                parameters.date_to,
                parameters.report_type,
                parameters.person_id,
                parameters.act_sso_code,
                parameters.ministry_slug,
                _get_asked_by_person_id(parameters),
                _get_report_matches_sort(parameters.query, parameters.sort),
                parameters.page,
                _SEARCH_PAGE_SIZE,
                session,
            ),
        )


def _get_search_page_text_html(title: str, query_parameters: Mapping[str, str]) -> str:
    try:
        parameters = _SearchPageParameters.model_validate(dict(query_parameters))
    except ValidationError:
        return _get_search_note_html(title, _SEARCH_FAILED_NOTE)
    try:
        tab = query_parameters.get(_TAB_PARAMETER)
        if _should_search_report_matches(tab, parameters):
            return _get_report_matches_html(title, query_parameters, parameters)
        if _should_list_reports(tab, parameters):
            return _get_report_list_html(title, query_parameters, parameters)
        validate_can_search_speeches(
            parameters.query,
            parameters.parliament_number,
            parameters.date_from,
            parameters.date_to,
            parameters.report_type,
            parameters.person_id,
            parameters.constituency,
            parameters.act_sso_code,
            parameters.ministry_slug,
            _get_asked_by_person_id(parameters),
        )
        with Session(search_engine) as session:
            return _get_search_results_html(
                title,
                query_parameters,
                parameters,
                search_service.search_speeches(
                    parameters.query,
                    parameters.parliament_number,
                    parameters.date_from,
                    parameters.date_to,
                    parameters.report_type,
                    parameters.person_id,
                    parameters.constituency,
                    None,
                    parameters.act_sso_code,
                    parameters.ministry_slug,
                    _get_asked_by_person_id(parameters),
                    _get_search_sort(parameters.query, parameters.sort),
                    parameters.page,
                    _SEARCH_PAGE_SIZE,
                    None,
                    session,
                ),
            )
    except SearchFilterRequiredException:
        return _NO_PAGE_TEXT
    except SearchExcludedWordsOnlyException:
        return _get_search_note_html(title, _SEARCH_EXCLUDED_WORDS_ONLY_NOTE)
    except SearchTooManyAlternativesException:
        return _get_search_note_html(title, _SEARCH_TOO_MANY_ALTERNATIVES_NOTE)
    except SearchConnectorWithoutOperandException:
        return _get_search_note_html(title, _SEARCH_CONNECTOR_WITHOUT_OPERAND_NOTE)
    except SearchWildcardRootTooShortException:
        return _get_search_note_html(title, _SEARCH_WILDCARD_ROOT_TOO_SHORT_NOTE)
    except SearchTooManyDistanceChecksException:
        return _get_search_note_html(title, _SEARCH_TOO_MANY_DISTANCE_CHECKS_NOTE)
    except SearchWildcardInNegatedProximityException:
        return _get_search_note_html(title, _SEARCH_WILDCARD_IN_NEGATED_PROXIMITY_NOTE)
    except SearchConstituencyNotFoundException:
        constituency = parameters.constituency
        return _get_search_note_html(
            title,
            f"{_SEARCH_CONSTITUENCY_NOT_FOUND_NOTE_PREFIX} {constituency}. "
            f"{_SEARCH_CONSTITUENCY_NOT_FOUND_NOTE}",
        )
    except ActNotFoundException:
        act_sso_code = parameters.act_sso_code
        return _get_search_note_html(
            title,
            f"{_SEARCH_ACT_NOT_FOUND_NOTE_PREFIX} {act_sso_code}. "
            f"{_SEARCH_ACT_NOT_FOUND_NOTE}",
        )
    except SearchMinistryNotFoundException:
        ministry_slug = parameters.ministry_slug
        return _get_search_note_html(
            title,
            f"{_SEARCH_MINISTRY_NOT_FOUND_NOTE_PREFIX} {ministry_slug}. "
            f"{_SEARCH_MINISTRY_NOT_FOUND_NOTE}",
        )
    except PersonNotFoundException:
        return _get_search_note_html(title, _SEARCH_PERSON_NOT_FOUND_NOTE)
    except SearchBusyException:
        return _get_search_note_html(title, _SEARCH_BUSY_NOTE)
    except SearchRateLimitedException:
        return _get_search_note_html(title, _SEARCH_RATE_LIMITED_NOTE)
    except SearchTimedOutException:
        return _get_search_note_html(title, _SEARCH_TIMED_OUT_NOTE)
    except DataError:
        return _NO_PAGE_TEXT


# NOTE: a report is the only page whose preview carries a sitting date, so a report that was not found costs no second lookup
def get_page_text_html(
    path: str,
    query_parameters: Mapping[str, str],
    preview: PreviewData,
) -> str:
    if path == _HOME_PATH:
        return _get_home_page_text_html(preview.title)
    if path == _ABOUT_PATH:
        return _get_about_html(settings.contact_email)
    if path == _COVERAGE_PATH:
        return _get_coverage_page_text_html()
    if path == _POLICIES_PATH:
        return _get_policies_html(
            settings.contact_email, settings.goatcounter_site_url is not None
        )
    if path == _HOW_PARLIAMENT_WORKS_PATH:
        return _get_how_parliament_works_html()
    if path == _AI_ASSISTANTS_PATH:
        return _get_ai_assistants_html(settings.site_url)
    if path == _PEOPLE_PATH:
        return _get_people_page_text_html()
    if path == _SITTINGS_PATH:
        parliament_text = query_parameters.get(_PARLIAMENT_PARAMETER)
        if parliament_text is None:
            return _get_assembly_sittings_page_text_html(
                preview.title, query_parameters.get(_ASSEMBLY_PARAMETER)
            )
        return _get_parliament_sittings_page_text_html(preview.title, parliament_text)
    if path == _SEARCH_PATH:
        return _get_search_page_text_html(preview.title, query_parameters)
    report_match = _REPORT_PATH.match(path)
    if report_match is not None and preview.sitting_date is not None:
        return _get_report_page_text_html(report_match.group(1))
    sitting_match = _SITTING_PATH.match(path)
    if sitting_match is not None and preview.is_found:
        return _get_sitting_page_text_html(sitting_match.group(1))
    person_match = _PERSON_PATH.match(path)
    if person_match is not None and preview.is_found:
        return _get_person_page_text_html(int(person_match.group(1)))
    if path == _ACTS_PATH:
        return _get_acts_page_text_html()
    act_match = _ACT_PATH.match(path)
    if act_match is not None and preview.is_found:
        return _get_act_page_text_html(act_match.group(1))
    if path == _MINISTRIES_PATH:
        return _get_ministries_page_text_html()
    if path == _ORGANISATIONS_PATH:
        return _get_organisations_page_text_html()
    ministry_match = _MINISTRY_PATH.match(path)
    if ministry_match is not None and preview.is_found:
        return _get_ministry_page_text_html(ministry_match.group(1))
    # NOTE: /budgets shows the newest Budget, and only its preview names the year
    budget_match = _BUDGET_PATH.match(preview.path)
    if budget_match is not None and preview.is_found:
        return _get_budget_page_text_html(preview.title, int(budget_match.group(1)))
    budget_head_match = _BUDGET_HEAD_PATH.match(preview.path)
    if budget_head_match is not None and preview.is_found:
        return _get_budget_head_page_text_html(
            int(budget_head_match.group(1)), budget_head_match.group(2)
        )
    return _NO_PAGE_TEXT


# NOTE: createRoot in app/src/main.tsx empties #root on its first render, so React replaces this text rather than hydrating it, and the text need not match the React markup
def get_index_html_with_page_text(index_html: str, page_text_html: str) -> str:
    head, root_element, tail = index_html.partition(_ROOT_ELEMENT)
    if root_element == _NO_ROOT_ELEMENT:
        return index_html
    return f'{head}<div id="root">{page_text_html}</div>{tail}'
