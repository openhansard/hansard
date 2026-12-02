import json
import re
from dataclasses import dataclass
from datetime import date
from decimal import ROUND_HALF_UP, Decimal
from enum import StrEnum
from html import escape
from itertools import groupby
from operator import attrgetter
from typing import Mapping, Optional
from urllib.parse import quote, urlencode, urlsplit

from pydantic import BaseModel, ConfigDict, Field, ValidationError
from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import Session

from database.engine import engine, search_engine
from enums import (
    ActHistoryEntryKind,
    BillStage,
    ColumnNote,
    MinistrySeeAlsoDirection,
    OfficeMisreadNeighbourSide,
    PictureKind,
    ReportType,
    SearchSort,
)
from exceptions.act import ActNotFoundException
from exceptions.office import OfficeMinistryNotFoundException
from exceptions.person import PersonNotFoundException
from exceptions.report import ReportNotFoundException, ReportTakenDownException
from exceptions.search import (
    SearchBusyException,
    SearchConnectorWithoutOperandException,
    SearchConstituencyNotFoundException,
    SearchExcludedWordsOnlyException,
    SearchFilterRequiredException,
    SearchTimedOutException,
    SearchTooManyAlternativesException,
    SearchTooManyDistanceChecksException,
    SearchWildcardInNegatedProximityException,
    SearchWildcardRootTooShortException,
)
from exceptions.sitting import SittingNotFoundException
from schemas.act import ActEntryData, ActEntryReportData, GetActResponse
from schemas.coverage import GetCoverageResponse, YearCoverageData
from schemas.office import (
    GetAllMinistriesResponse,
    GetMinistryResponse,
    MinistryIndexEntryData,
    MinistryIndexHolderData,
    MinistryIndexRenameData,
    MinistryPageHolderData,
    MinistryPrintedNameData,
    MinistryRenameData,
    MinistrySeeAlsoData,
    MinutesTitleData,
    OfficeMisreadData,
    PrintedRangeData,
)
from schemas.parliament import ParliamentData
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
    ReportColumnRangeData,
    ReportPictureData,
    SpeechData,
    TypedTableData,
)
from schemas.search import (
    ReportMatchData,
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
from services import coverage as coverage_service
from services import office as office_service
from services import parliament as parliament_service
from services import person as person_service
from services import report as report_service
from services import search as search_service
from services import sitting as sitting_service
from settings import settings
from utils.effective_date import get_effective_date
from utils.law_name import get_law_name
from utils.search_query import (
    MIN_WILDCARD_ROOT_LETTER_COUNT,
    is_operator_word_in_query,
    is_query_only_excluded_words,
)
from utils.site_address import (
    ACT_PATH_PREFIX,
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
    MAX_SEARCH_QUERY_LENGTH,
    NO_NUL_BYTE_PATTERN,
)
from validators.search import (
    MAX_SEARCH_QUERY_GROUP_COUNT,
    validate_can_search_reports,
    validate_can_search_speeches,
)

_NO_PAGE_TEXT = ""
_NO_ROOT_ELEMENT = ""
_NO_SPEAKER_LABEL = ""
_NO_SUBTITLE = ""
_NO_CAPTION = ""
_NO_HEADING = ""
_NO_QUERY = ""
_ROOT_ELEMENT = '<div id="root"></div>'
# NOTE: nothing here reads the attribute. app/src/index.css hides the element once the inline script in app/index.html marks the page as running JavaScript, so a browser shows only React's page while a reader without JavaScript still gets this text
_PAGE_TEXT_START = "<main data-page-text>"
_LINE_SEPARATOR = "\n"
_HOME_PATH = "/"
_REPORT_PATH = re.compile(r"^/reports/([^/]+)$")
_SITTINGS_PATH = "/sittings"
_SITTING_PATH = re.compile(r"^/sittings/(\d{4}-\d{2}-\d{2})$")
_SITTING_TITLE_PREFIX = "Sitting of"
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
    "Legislative Assembly and Parliament since 22 April 1955. The archive copies text "
    "from Parliament's Official Report, splits each report where a new speaker begins, "
    "and links speeches to a person when it can identify who spoke. Speeches given in "
    "Malay, Mandarin or Tamil appear here in the Official Report's English translation, "
    "marked with the language used."
)
_SOURCE_CODE_URL = "https://github.com/roycehoe/hansard"
_ORIENTATION_CHINESE = "Open Hansard 是一个非官方的档案库，以英语作为唯一的收录语言，收录自1955年4月22日以来新加坡立法议会及国会的辩论内容。这个档案库从国会的《正式议事记录》复制文字，在每一位新的发言者开始讲话的地方，将每一份议事记录分成不同的发言；如果能够辨认出讲话的人是谁，就将有关发言与作出这段发言的人关联起来。使用马来语、华语或淡米尔语发表的讲话，在这里呈现的是《正式议事记录》所刊载的英语翻译，并标明讲话时所使用的语言。"
_ORIENTATION_MALAY = "Open Hansard ialah arkib tidak rasmi berbahasa Inggeris sahaja bagi perbahasan Dewan Perundangan dan Parlimen Singapura sejak 22 April 1955. Arkib ini menyalin teks Laporan Rasmi Parlimen, membahagi setiap laporan ketika penutur bertukar, dan memautkan ucapan kepada penuturnya jika dikenal pasti. Ucapan bahasa Melayu, Mandarin atau Tamil dipaparkan dalam terjemahan Inggeris Laporan Rasmi dengan bahasa asal dinyatakan."
_ORIENTATION_TAMIL = "Open Hansard அதிகாரப்பூர்வமற்ற காப்பகம். இதில் 22 ஏப்ரல் 1955 முதல் சிங்கப்பூர் சட்டசபை, நாடாளுமன்ற விவாதங்கள் ஆங்கிலத்தில் மட்டும் உள்ளன. நாடாளுமன்ற அதிகாரத்துவ அறிக்கையை நகலெடுத்து, ஒவ்வொன்றையும் பேசுபவர் மாறும்போது பிரித்து, அடையாளம் தெரிந்தவருடன் உரையை இணைக்கிறது. மலாய், மாண்டரின், தமிழ் உரைகள் அதன் ஆங்கில மொழிபெயர்ப்பில் மொழிக் குறிப்புடன் உள்ளன."
_OFFICIAL_RECORD_SEARCH_URL = "https://sprs.parl.gov.sg/search/"
_ABOUT_CLOSING_PREFIX = "I'm Royce, and I run the site on my own"
_ABOUT_CLOSING_EMAIL_PREFIX = "; you can email me at "
_COVERAGE_PATH = "/about/coverage"
_COVERAGE_LABEL = "Coverage"
_HOW_PARLIAMENT_WORKS_PATH = "/about/how-parliament-works"
_HOW_PARLIAMENT_WORKS_LABEL = "How Parliament works"
_OFFICIAL_REPORT_LABEL = "Official Report"
_POLICIES_PATH = "/about/policies"
_POLICIES_LABEL = "Policies"
_CHANGES_PATH = "/about/changes"
_CHANGES_LABEL = "What's new"
_GITHUB_LABEL = "GitHub"
_POLICIES_TITLE = "Policies"
_POLICIES_LAST_REVISED_DATE = date(2026, 12, 2)
_LAST_REVISED_PREFIX = "Last revised "
# NOTE: the same as CORRECTIONS_LOG_URL in app/src/constants/coverage/constants.ts
_CORRECTIONS_LOG_URL = f"{_SOURCE_CODE_URL}/blob/master/docs/corrections.md"
_POLICIES_REPORT_ERROR_FORM_URL = (
    f"{_SOURCE_CODE_URL}/issues/new?template=report-an-error.yml"
)
_POLICIES_COVERAGE_ATTRIBUTION_PATH = f"{_COVERAGE_PATH}#attribution"
_POLICIES_GOATCOUNTER_URL = "https://www.goatcounter.com/"
_POLICIES_WHY_PARAGRAPHS = (
    "I've always been curious about what MPs have said over the years. Do they still stand by what they said ten or twenty years ago? Have their views changed? Are there issues they've been particularly passionate about? I wanted to read their speeches and answer those questions for myself.",
    "The speeches are public on Parliament's website, but they aren't linked to the people who gave them, which makes it difficult to follow an MP across decades. I built it to make Singapore's parliamentary record easier for anyone to look through. I've spent the past three years building this, mostly for fun.",
)
_POLICIES_CONCLUSIONS_PARAGRAPHS = (
    "Open Hansard makes it easier to find and read what MPs have said in Parliament. What you make of their words is up to you.",
    "I have political views of my own, and they would inevitably influence any analysis I published. For that reason, the site does not rank MPs, compare political parties or offer interpretations of the parliamentary record.",
)
_POLICIES_WHOSE_PARAGRAPHS = (
    "The words in the reports belong to the Parliament of Singapore, which publishes them on its website as the Official Report. The archive copies that text and splits each report into speeches so you can search them. When the speaker label is enough to tell who spoke, the archive links the speech to that person.",
    "The code is open source under the MIT licence. That licence does not cover Parliament's text.",
)
_POLICIES_ACCURACY_PARAGRAPHS = (
    "The site keeps speech text and office titles as Parliament's online copy gives them, faults included. Where I think a value is wrong, a note beside it gives my reading. These notes cover column numbers out of step with those around them and, on a Member's Offices chart, office titles misread in Parliament's copy.",
    "Member names, constituencies, and parties follow the site's standardised reading. Names use one form, given name first, without titles such as Dr or Mdm. Elected Members' names use the Elections Department's spelling. Constituencies use the department's division names. Parties are those on the ballot at the election that seated the Member, and a Speaker who holds a seat shows that party. A Nominated Member shows \"Nominated Member of Parliament\", the label Parliament's list of Members gives. \"Non-partisan\" is kept for Presidents, and for the Speaker and the nominated and official Members of the Legislative Assembly before 1963. Members' pages list other spellings of their names in the record, where there are any.",
    "The archive can introduce mistakes that the Official Report does not have. It can credit a speech to the wrong person, leave out or repeat text, or show something that happened in the chamber as someone's words.",
    "Checks against the Official Report found:",
)
# NOTE: the same as ERROR_SHARE_TO_PARLIAMENT_ELEVEN and ERROR_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN in app/src/constants/coverage/constants.ts
_ERROR_SHARE_TO_PARLIAMENT_ELEVEN = "0.07%"
_ERROR_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN = "0.02%"
_POLICIES_ACCURACY_CHECK_ITEMS = (
    f"In reports from 1955 to 2011, {_ERROR_SHARE_TO_PARLIAMENT_ELEVEN} of paragraphs had one of these mistakes.",
    f"In reports from 2011 to 2025, {_ERROR_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN} of paragraphs did.",
    "In the current Parliament, no mistakes were found in the paragraphs checked.",
)
_POLICIES_ACCURACY_COVERAGE_PREFIX = "These checks cover only part of the archive, so they can miss mistakes, including in the current Parliament. I explain how the checks were done on "
_POLICIES_ACCURACY_COVERAGE_LABEL = "the coverage page"
_POLICIES_ERRORS_PREFIX = "If the text here doesn't match the Official Report, or a speech is credited to the wrong person, tell me and I'll fix it. The "
_POLICIES_ERRORS_LOG_LABEL = "corrections log"
_POLICIES_ERRORS_LOG_SUFFIX = (
    " lists each fix, newest first, with what changed and when."
)
_POLICIES_ERRORS_LIST_INTRODUCTION = "You can report an error through:"
_POLICIES_ERRORS_LINK_ITEM = '"Report an error" on a paragraph, a report page, or a Member\'s page. Each opens an email with the link filled in.'
_POLICIES_ERRORS_FORM_PREFIX = "The "
_POLICIES_ERRORS_FORM_LABEL = "Report an error form"
_POLICIES_ERRORS_FORM_SUFFIX = " on GitHub, where issues are public."
_POLICIES_ERRORS_EMAIL_PREFIX = "Email to "
_POLICIES_CITING_FIRST_PREFIX = "Cite on a paragraph copies its citation, a link to the paragraph here, and a link to the Official Report. Parliament's printed record numbers its columns of text. The citation includes the paragraph's column number where the record prints one. It copies the number as printed, even if the site marks it as a likely misprint. Copy citation on a report adds no column number. A court document needs one, so if your citation has none, find the passage in the "
_POLICIES_CITING_FIRST_SUFFIX = " and add the column number from there."
_POLICIES_CITING_SECOND_PARAGRAPH = "A link to a report or a sitting never changes. A link to a paragraph carries the paragraph's number and its first 8 words, and each time it opens, the site checks that the paragraph still starts with those words. If the paragraph has moved within the report, the link opens it in its new place and says so. If no paragraph starts with those words, the link opens the report and says the paragraph is no longer there. Older links that end in #s12 carry no words to check, so after the archive is updated they can lead to a different paragraph."
_POLICIES_REMOVAL_INTRODUCTION = "Anyone can ask me to take a report off the site."
_POLICIES_REMOVAL_EMAIL_PREFIX = "Email "
_POLICIES_REMOVAL_EMAIL_SUFFIX = " with the report's address and tell me who you are."
_POLICIES_REMOVAL_TAKEDOWN_DEADLINE_WORKING_DAYS = 2
_POLICIES_REMOVAL_TAKEDOWN_PARAGRAPH = f"If Parliament asks, I'll take the report down within {_POLICIES_REMOVAL_TAKEDOWN_DEADLINE_WORKING_DAYS} working days without asking for a reason. For requests from anyone else, I'll decide whether to remove the report."
_POLICIES_REMOVAL_PAGE_PARAGRAPH = 'The page at that address will say "Report removed". The report will also disappear from search, its sitting\'s list and the pages of the people who spoke in it.'
_POLICIES_ACCESS_RATE_PREFIX = "Scripts and crawlers may read the site and its API at one request per second or slower. Send a User-Agent header that identifies who runs the script or crawler and how to contact them, such as "
_POLICIES_ACCESS_RATE_EXAMPLE = "research-bot (+name@example.org)"
_POLICIES_ACCESS_BULK_PARAGRAPH = (
    "Do not copy the whole archive through the site. There is no bulk download yet."
)
_POLICIES_WHO_RUNS_PARAGRAPH = "I run the site on my own. Each day, the site adds any new day of debates by itself, for as long as the hosting is paid for and Parliament's website doesn't change. No one else has access to the hosting or the database. The code for the site and for the program that copies Parliament's text is public on GitHub, so anyone can rebuild the archive from Parliament's website."
_POLICIES_ACCESSIBILITY_PARAGRAPHS = (
    "I aim for the site to meet WCAG 2.2 at level AA, a standard for making websites usable by people with disabilities. Before each update goes live, a script checks that the site's text, border and focus ring colours have enough contrast against the backgrounds they are meant for. After each update, an automated checker tests the home page, a report, and a search on the live site.",
    "I've also gone through those three pages with the keyboard alone and with VoiceOver, the screen reader on a Mac, and found no problems. Automated checks find only some problems, and no one who uses a screen reader every day has tested the site.",
)
_POLICIES_ACCESSIBILITY_EMAIL_PREFIX = "To report a problem, email "
_POLICIES_PRIVACY_COOKIES_PARAGRAPH = "The site sets no cookies of its own. A cookie is a small file a site keeps in your browser. Cloudflare, which runs the network in front of the site, sets one cookie, __cf_bm, to tell bots from people, and it lasts 30 minutes. Cloudflare and DigitalOcean, which hosts the site, see the IP address of each request, the address of your device on the internet."
_POLICIES_PRIVACY_COUNTING_PREFIX = "The site counts visits with "
_POLICIES_PRIVACY_COUNTING_LABEL = "GoatCounter"
_POLICIES_PRIVACY_COUNTING_SUFFIX = ", which stores no IP addresses or other personal data. For each visit it records the page address, the site the visitor came from, the browser, the screen size, and the country and region. Search words are never sent."
_POLICIES_PRIVACY_EVENTS_PARAGRAPH = 'Copy link, Cite, and the links in search notes are counted when used, without the text copied or the words searched. The site also counts each time it shows the "Search is busy" notice. The site keeps the date of your last visit in your browser and counts a return visit, without sending that date or anything that identifies you. When an app such as WhatsApp or Telegram fetches a page to show a preview of a link, the site counts the fetch under the page address and the app\'s name.'
_COVERAGE_TITLE = "What the archive covers"
# NOTE: the same templates as COVERAGE_SUMMARY_TEMPLATES in app/src/constants/coverage/constants.ts, in Parliament's order of the four languages
_COVERAGE_SUMMARY_TEMPLATES = (
    (
        "en",
        "The archive covers debates of the Legislative Assembly and Parliament from {first} to {last}, with {reports} reports from {sittings} sittings, {paragraphs} paragraphs and {people} people. It copies text from Parliament's Official Report.",
    ),
    (
        "ms",
        "Arkib ini meliputi perbahasan Dewan Perundangan dan Parlimen dari {first} hingga {last}, dengan {reports} laporan daripada {sittings} sidang, {paragraphs} perenggan dan {people} orang. Teks disalin daripada Laporan Rasmi Parlimen.",
    ),
    (
        "zh",
        "这个档案库收录了立法议会及国会从{first}至{last}期间的辩论内容。其中收录的{sittings}次会议共有{reports}份议事记录，合计{paragraphs}个文字段落，涉及{people}人。这里收录的文字，是从国会所出版的《正式议事记录》中复制而来的。",
    ),
    (
        "ta",
        "காப்பகத்தில் {first} முதல் {last} வரை சட்டசபை, நாடாளுமன்ற விவாதங்கள்: {sittings} கூட்டங்களின் {reports} அறிக்கைகள், {paragraphs} பத்திகள், {people} பேர். பனுவல் நாடாளுமன்ற அதிகாரத்துவ அறிக்கையின் நகல்.",
    ),
)
_MALAY_MONTH_NAMES = (
    "Januari",
    "Februari",
    "Mac",
    "April",
    "Mei",
    "Jun",
    "Julai",
    "Ogos",
    "September",
    "Oktober",
    "November",
    "Disember",
)
_TAMIL_MONTH_NAMES = (
    "ஜனவரி",
    "பிப்ரவரி",
    "மார்ச்",
    "ஏப்ரல்",
    "மே",
    "ஜூன்",
    "ஜூலை",
    "ஆகஸ்ட்",
    "செப்டம்பர்",
    "அக்டோபர்",
    "நவம்பர்",
    "டிசம்பர்",
)
_COVERAGE_REPORT_AN_ERROR_PREFIX = "To report an error, email "
# NOTE: the same as METHODS_LAST_REVISED in app/src/constants/coverage/constants.ts
_COVERAGE_LAST_REVISED_DATE = date(2026, 12, 1)
_COVERAGE_PARLIAMENT_LINKS_HEADING_ID = "parliament-links-heading"
_COVERAGE_PARLIAMENT_LINKS_HEADING = "Parliament"
# NOTE: the same as METHODS_ANNEX_SECTION_ID, METHODS_ATTRIBUTION_HEADING_ID and METHODS_TERMS_SECTION_ID in app/src/constants/coverage/constants.ts
_COVERAGE_ANNEX_SECTION_ID = "annex"
_COVERAGE_ATTRIBUTION_SECTION_ID = "attribution"
_COVERAGE_TERMS_SECTION_ID = "terms"
_COVERAGE_COUNTS_SECTION_ID = "counts"
_COVERAGE_COUNTS_HEADING = "What the archive holds"
_COVERAGE_HOLDINGS_PREFIX = "The archive holds "
_COVERAGE_HOLDINGS_AMOUNT_SUFFIX = " paragraphs of Parliament's written record"
_COVERAGE_HOLDINGS_RANGE = " from {first} to {last}"
_COVERAGE_HOLDINGS_SHARE_PREFIX = ". It credits about "
_COVERAGE_HOLDINGS_SHARE_SUFFIX = " of those paragraphs to a named person. See the "
_COVERAGE_HOLDINGS_ANNEX_LINK_LABEL = "full counts and counts by year"
_PERCENT_FACTOR = Decimal(100)
_WHOLE_NUMBER = Decimal(1)
_COVERAGE_TEXT_GATHERED_SECTION_ID = "text-gathered"
_COVERAGE_TEXT_GATHERED_HEADING = "How the archive was made"
_COVERAGE_TEXT_GATHERED_PARAGRAPHS = (
    "The archive copies its text from the Official Report, the written record Parliament publishes on its website. The record prints a name, called a speaker label, before each speech, and the archive splits the text into speeches at each label. A speech is one or more paragraphs by one person.",
    'When the label says who spoke, the archive credits the speech to that person. If the label gives only a role, such as "Mr Speaker" or "The Chairman", the archive credits the person who held that role at the time. If the role changed hands and the record doesn\'t say so, that credit can be wrong.',
)
_COVERAGE_HOW_THIS_WAS_BUILT_PREFIX = "For the tools I used and how the work ran, read "
_COVERAGE_HOW_THIS_WAS_BUILT_LABEL = "How this was built"
# NOTE: the same as HOW_THIS_WAS_BUILT_URL in app/src/constants/coverage/constants.ts
_COVERAGE_HOW_THIS_WAS_BUILT_URL = (
    f"{_SOURCE_CODE_URL}/blob/master/docs/how-this-was-built.md"
)
_COVERAGE_ATTRIBUTION_HEADING = "How accurate it is"
_COVERAGE_ATTRIBUTION_FIRST_PARAGRAPH = f"Checks of paragraphs picked at random found mistakes in {_ERROR_SHARE_TO_PARLIAMENT_ELEVEN} of paragraphs in reports from 1955 to 2011, and in {_ERROR_SHARE_PARLIAMENTS_TWELVE_TO_FOURTEEN} of paragraphs in reports from 2011 to 2025. They found none in the paragraphs checked from the current Parliament. The checks compared each paragraph with Parliament's text and looked for three kinds of mistake: words credited to the wrong person, text lost or repeated, and something that happened in the chamber shown as someone's words."
_SCRAPER_SOURCE_CODE_URL = "https://github.com/roycehoe/hansard-scraper"
# NOTE: the same as SCRAPER_REPORTS_URL and DATA_LOSS_REGISTER_URL in app/src/constants/coverage/constants.ts
_COVERAGE_CHECK_REPORTS_URL = f"{_SCRAPER_SOURCE_CODE_URL}/tree/master/docs/report"
_COVERAGE_DATA_LOSS_REGISTER_URL = (
    f"{_SCRAPER_SOURCE_CODE_URL}/blob/master/docs/data-loss-register.md"
)
_COVERAGE_CHECK_REPORTS_PREFIX = "The "
_COVERAGE_CHECK_REPORTS_LABEL = "check reports"
_COVERAGE_CORRECTIONS_LOG_PREFIX = " give the full findings. The "
_COVERAGE_CORRECTIONS_LOG_LABEL = "corrections log"
_COVERAGE_DATA_LOSS_REGISTER_PREFIX = " lists every mistake I've fixed, and the "
_COVERAGE_DATA_LOSS_REGISTER_LABEL = "data-loss register"
_COVERAGE_DATA_LOSS_REGISTER_SUFFIX = (
    " lists what the archive changes or leaves out when it copies Parliament's text."
)
_COVERAGE_GAPS_SECTION_ID = "gaps"
_COVERAGE_GAPS_HEADING = "What's missing or could be wrong"
_COVERAGE_GAPS_PARAGRAPH = "Most of these affect reports from before 10 September 2012, when Parliament's website moved to a newer system."
# NOTE: the same as LOST_CHARACTER in app/src/constants/reports/constants.ts
_COVERAGE_LOST_CHARACTER = "�"
# NOTE: each subsection is the gap list of the same id in app/src/routes/about.coverage.index.tsx; {lost_character}, {speaker_type_label} and {act_source_name} are filled in when it prints
_COVERAGE_GAP_SUBSECTIONS = (
    (
        "missing-text",
        "Missing or damaged text",
        (
            "Report pages leave out text that isn't part of a speech, such as headings and the lines before the first speaker. This is about 1.2% of the text from before 10 September 2012.",
            "In 149 reports from before that date, some words run together, so a search for either word can miss the passage.",
            "Parliament's copy of some older reports lost characters, mostly fractions such as ½ and ¾. The archive shows each lost character as {lost_character}, because the true character isn't known.",
            'Parliament\'s copy of some older reports misreads letters in office titles. About 70 of the 1,519 office bars on Member pages, from 1957 to 2006, show these titles. The attendance list of 27 March 1985, for example, reads "Prime Ministdr" for Lee Kuan Yew; the sittings before and after read "Prime Minister".',
        ),
    ),
    (
        "who-spoke",
        "Who spoke",
        (
            'About 9,000 paragraphs are labelled "The Chairman" with no name, so the archive can\'t credit them to a person.',
            "19 reports don't yet have the latest corrections to who said what.",
            "A member's party is the one they stood for at the election that won them their seat. If they changed party during that Parliament, a note beside the party gives the date, what happened, and a source. Without a note, the change doesn't show.",
        ),
    ),
    (
        "incomplete-details",
        "Incomplete details",
        (
            'Some documents attached to the record, such as the lists of planned spending, have the type "{speaker_type_label}".',
            "An Act is a law Parliament has passed, and a Bill is a proposed law. The links from each Act's page to its Bills come from copies of {act_source_name} taken between July and December 2024, so later changes to the law aren't listed yet.",
            "As of 30 November 2026, Parliament's online list is missing at least two Select Committee reports that the debates show were presented. Bill timelines use that list, so a missing \"Select Committee report\" row doesn't mean the committee never reported.",
        ),
    ),
)
_COVERAGE_TERMS_HEADING = "Terms"
_COVERAGE_TERMS_PREFIX = (
    "These are the words the archive uses for its records, and the "
)
_COVERAGE_TERMS_SUFFIX = " types of report."
_COVERAGE_RECORD_TERMS_ID = "record"
_COVERAGE_RECORD_TERMS_HEADING = "The record"
# NOTE: the same as TEXT_NOT_IN_ARCHIVE_LABEL, ABSENCE_DEFINITION, QUESTION_DEFINITION, OFFICE_DATES_DEFINITION, REVISED_EDITION_DEFINITION and BACKDATED_DEFINITION in app/src/constants/constants.ts and app/src/constants/coverage/constants.ts; {oral_answer}, {written_answer} and {written_answer_na} are filled in when it prints
_COVERAGE_RECORD_TERMS = (
    ("Sitting", "A day Parliament met."),
    (
        "Report",
        "One piece of business in a sitting, such as one question and its answer, or one stage of a Bill.",
    ),
    (
        "Text not in this archive",
        "Parliament's website lists the report, but the archive couldn't get its text. Only the title and details are here.",
    ),
    (
        "Absent",
        "The sitting's list of who attended marks the member as absent. An absence can have many causes, such as leave or official duties.",
    ),
    (
        "Parliamentary question (PQ)",
        "A question a member asks a minister. Three types of report hold a question and its answer: {oral_answer}, {written_answer}, and {written_answer_na}. A question counts for the member who asked it. If another member read out an absent member's question for them, it still counts for the absent member, and the question's page names the member who read it. When a minister answers several questions together, each member who asked one gets a count.",
    ),
    (
        "Questions asked",
        "A question a member asks a minister, either aloud at Question Time, the part of a sitting set aside for questions, or in writing. Ministers answer questions, and the Speaker and Deputy Speakers run the sitting, so members in those roles ask few or none.",
    ),
    (
        "Office dates",
        "The first and last sittings whose attendance list prints this office beside the name. They are not the dates of appointment or of leaving office.",
    ),
    (
        "Revised Edition",
        "A new copy of an Act with every change made to it up to then written into the text.",
    ),
    (
        "Backdated",
        "The law takes effect from a date earlier than the day its Bill, the proposed law, was first read in Parliament.",
    ),
)
# NOTE: the same as REPORT_TYPE_GROUPS in app/src/constants/reports/constants.ts
_COVERAGE_REPORT_TYPE_GROUPS = (
    (
        "questions",
        "Questions",
        (
            ReportType.ORAL_ANSWER,
            ReportType.WRITTEN_ANSWER,
            ReportType.WRITTEN_ANSWER_TO_ORAL_QUESTION,
        ),
    ),
    (
        "bills-and-money",
        "Bills and money",
        (
            ReportType.BILL,
            ReportType.BILL_INTRODUCTION,
            ReportType.ASSENT_TO_BILLS_PASSED,
            ReportType.BUDGET,
        ),
    ),
    (
        "statements",
        "Statements",
        (
            ReportType.MINISTERIAL_STATEMENT,
            ReportType.CLARIFICATION,
            ReportType.WRITTEN_STATEMENT,
            ReportType.PERSONAL_EXPLANATION,
            ReportType.SPEAKER,
            ReportType.DEPUTY_SPEAKER,
        ),
    ),
    (
        "proceedings",
        "Proceedings and occasions",
        (
            ReportType.MOTION,
            ReportType.ADJOURNMENT_MATTER,
            ReportType.POINT_OF_ORDER,
            ReportType.PETITION,
            ReportType.PRESIDENT_ADDRESS,
            ReportType.YANG_DI_MESSAGE,
            ReportType.ADMIN_OATHS,
            ReportType.TRIBUTE,
            ReportType.OBITUARY_SPEECH,
            ReportType.MISCELLANEOUS,
        ),
    ),
)
_COVERAGE_ANNEX_HEADING = "Full counts"
_COVERAGE_ANNEX_PARAGRAPHS = (
    "I haven't checked the counts one by one against Parliament's record.",
    "A sitting is a day Parliament met, and a report is one piece of business that day, such as a question and its answer. A paragraph is one paragraph as Parliament's record prints it. A person counts once, however long they served. A membership is one person's seat in one Parliament, the term between general elections. The people and membership counts also include Governors and Presidents, who were never members. An attendance record is one name on a sitting's list of who attended.",
)
_COVERAGE_COUNTS_CAPTION = "Archive counts"
_COVERAGE_COUNTS_HEADER_ROW_HTML = (
    '<tr><th scope="col">Measure</th><th scope="col">Count</th></tr>'
)
_COVERAGE_COUNT_LABELS = (
    "Reports",
    "Reports with text",
    "Paragraphs",
    "Paragraphs credited to a named person",
    "People",
    "Memberships",
    "Sittings",
    "Attendance records",
    "Attendance records credited to a named person",
)
_COVERAGE_YEARS_ID = "years"
_COVERAGE_YEARS_HEADING = "By year"
_COVERAGE_YEARS_CAPTION = "Sittings and reports by year"
_COVERAGE_YEARS_HEADER_ROW_HTML = (
    '<tr><th scope="col">Year</th><th scope="col">Sittings</th>'
    '<th scope="col">Reports</th><th scope="col">With text</th>'
    '<th scope="col">Without text</th></tr>'
)
# NOTE: the same as CHANGEOVER_YEAR, LEGISLATIVE_ASSEMBLY_LAST_SITTING and PARLIAMENT_ONE_FIRST_SITTING in app/src/constants/coverage/constants.ts
_COVERAGE_CHANGEOVER_YEAR = 1965
_COVERAGE_LEGISLATIVE_ASSEMBLY_LAST_SITTING_DATE = date(1965, 6, 16)
_COVERAGE_PARLIAMENT_ONE_FIRST_SITTING_DATE = date(1965, 12, 8)
_COVERAGE_CHANGEOVER_NOTE = (
    "{legislative_assembly} to {assembly_last}, Parliament from {parliament_first}"
)
_COVERAGE_FIRST_YEAR_NOTE_PREFIX = "From "
_COVERAGE_LAST_YEAR_NOTE_PREFIX = "To "
_SUPPORT_PATH = "/support"
_SUPPORT_LINK_TEXT = "Support the site"
_PEOPLE_TITLE = "People"
_LATEST_MEMBERSHIP_PARLIAMENT_NUMBER = 15
_SITTING_MEMBER_MARK = " (Sitting MP)"
_PEOPLE_LINK_TEXT = "Members of Parliament"
_PERSON_PATH = re.compile(r"^/people/(\d+)(?:-[^/]*)?$")
_ACT_PATH = re.compile(r"^/acts/([^/]+)$")
_ACT_SOURCE_NAME = "Singapore Statutes Online"
_ACT_SEARCH_LINK_TEXT = "Search the debates on this Act"
_NO_ACT_HISTORY_NOTE = "No history is listed for this Act."
_FIRST_READING_LABEL = "First reading"
_SECOND_READING_LABEL = "Second reading"
_THIRD_READING_LABEL = "Third reading"
_SECOND_READING_CONTINUED_LABEL = "Second reading continued"
_THIRD_READING_CONTINUED_LABEL = "Third reading continued"
_SELECT_COMMITTEE_REPORT_LABEL = "Select Committee report"
_NO_BILL_TITLE = ""
_DEBATE_LABEL = "Debate"
_IN_FORCE_LABEL = "In force"
_BACKDATED_LABEL = "backdated"
_ORIGINAL_LABEL = "Original"
_NO_ACT_EVENT_DATE = ""
_NO_ACT_EVENT_LABEL = ""
_MEMBERSHIPS_HEADING = "Memberships"
_MEMBERSHIPS_HEADER_ROW_HTML = (
    "<tr><th>Parliament</th><th>Party</th><th>Constituencies</th></tr>"
)
_NOT_A_MEMBER_SUFFIX = " (not a member)"
_CONSTITUENCY_SEPARATOR = ", "
_PERSON_REPORTS_HEADING = "Reports"
_PERSON_SPEECHES_LINK_TEXT = "Search this person's speeches"
_NO_PERSON_REPORTS_NOTE = "No paragraphs by this person are in the archive yet."
_FIRST_PAGE = 1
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
_NO_COLUMNS_NOTE = "The record gives no column numbers for this report."
_LIKELY_MISPRINT_NOTE = (
    "The record prints column {column_start} here. It is likely a misprint, "
    "out of step with the columns around it."
)
_LIKELY_MISPRINT_SUGGESTED_NOTE = (
    "The record prints column {column_start} here. It is likely a misprint: "
    "the columns around it suggest {column_suggested}."
)
_SPEAKER_NAMED_IN_COLUMN_BEFORE_NOTE = (
    "The record names the speaker at the end of column {column_start}. "
    "The speech starts in the next column. "
    "The archive cites the column where the speaker is named."
)
_PRINTED_WITH_L_FOR_1_NOTE = (
    "The record prints this column number with a letter l in place of a 1."
)
_NAME_LIST_SEPARATOR = ", "
_NAME_LIST_LAST_SEPARATOR = " and "
_PARLIAMENT_PARAMETER = "parliament"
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
# NOTE: the same as HOW_PARLIAMENT_WORKS_LAST_REVISED, OFFICIAL_REPORTS_URL, ORDER_PAPER_URL and LEARNING_RESOURCES_URL in app/src/constants/howParliamentWorks/constants.ts
_HOW_PARLIAMENT_WORKS_LAST_REVISED_DATE = date(2026, 11, 17)
_OFFICIAL_REPORTS_URL = (
    "https://www.parliament.gov.sg/parliamentary-business/official-reports"
)
_ORDER_PAPER_URL = "https://www.parliament.gov.sg/parliamentary-business/order-paper"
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
# NOTE: the copy of app/src/routes/about.how-parliament-works.tsx, word for word; each paragraph is its text with {link} where each of its links goes and {note} where its footnote marker goes, then its links as (address, words) and its footnote number
_HOW_PARLIAMENT_WORKS_PARLIAMENT_PARAGRAPHS = (
    (
        "Parliament makes laws, decides what the Government may spend, and holds the Government to account. Members of Parliament (MPs) debate these matters.",
        (),
        None,
    ),
)
_HOW_PARLIAMENT_WORKS_HANSARD_PARAGRAPHS = (
    (
        "The Hansard is the official written record of Parliament's debates. In Singapore, it is called the {link}. Its records go back to 1955, when Parliament was known as the Legislative Assembly.",
        ((_OFFICIAL_REPORTS_URL, _OFFICIAL_REPORT_LABEL),),
        None,
    ),
    (
        "Parliament publishes each sitting's report within seven working days of the sitting. Before the sitting, it publishes the {link}, the day's agenda.",
        ((_ORDER_PAPER_URL, "Order Paper"),),
        None,
    ),
)
_HOW_PARLIAMENT_WORKS_MPS_INTRODUCTION = "There are three types of MP:"
_HOW_PARLIAMENT_WORKS_MP_TYPES = (
    "Elected MPs win seats at a general election or a by-election. Each represents a Single Member Constituency (SMC) or, as part of a team, a Group Representation Constituency (GRC). A GRC team includes at least one member of a minority community.",
    "Non-Constituency MPs (NCMPs) are drawn from opposition candidates with the highest vote shares among those who did not win their constituencies.",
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
        "The Constitution provides for Ministers to be appointed from among MPs, without excluding NCMPs or NMPs.{note}",
        (),
        1,
    ),
)
_HOW_PARLIAMENT_WORKS_LAWS_INTRODUCTION = (
    "A Bill is a proposed law. It goes through three readings in Parliament:"
)
_HOW_PARLIAMENT_WORKS_READINGS = (
    "At the first reading, the Bill's title is read out without debate.",
    "At the second reading, MPs debate the Bill's main ideas. Parliament usually then forms a committee of all MPs to go through the Bill. Any MP can propose a change to the Bill's wording, called an amendment. The committee votes on each amendment.",
    "At the third reading, only minor corrections can be made to the Bill. Parliament then votes on whether to pass it.",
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
        "Most Bills are then referred to the Presidential Council for Minority Rights.{note} Once the President approves a Bill, it becomes an Act, as the Active Mobility Bill became {link}. An Act is published in the Government Gazette and takes effect on publication or on the date stated there.",
        ((f"{ACT_PATH_PREFIX}AMA2017", "the Active Mobility Act 2017"),),
        2,
    ),
    (
        "An Act often sets out the main law and leaves some details to be filled in later, without passing a new Act. These details are called subsidiary legislation. The Active Mobility Bill, for example, left the speed limit on footpaths to subsidiary legislation. Ministers and government agencies make subsidiary legislation using powers given to them by an Act.",
        (),
        None,
    ),
    (
        "Subsidiary legislation doesn't go through the three readings, but it must be presented to Parliament. It generally takes effect on publication in the Government Gazette, unless another date is provided. MPs can question Ministers about it in Parliament, through oral or written questions, and the Minister or agency that made it can amend or revoke it.",
        (),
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
        "MPs can also question a Minister after a ministerial statement. A Minister chooses when to make one, on a matter of public importance such as a Government policy or decision, and MPs can ask for clarification but cannot debate it.",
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
    "By convention, Ministers are elected MPs from the party that forms the Government. NCMPs come from outside the Government, while NMPs cannot vote on Government spending Bills or a vote of no confidence, making either appointment highly unusual.",
    "Money Bills deal only with financial matters such as taxation, public spending, or Government loans, and are exempt. Bills are also exempt if the Prime Minister certifies that they concern defence, security, public safety, peace, or good order, or are too urgent to delay in the public interest. An urgent Bill must still be sent to the Presidential Council for Minority Rights after it becomes an Act.",
)
_COVERAGE_NOTE = (
    "This is an unofficial, English-only archive of Singapore's "
    "parliamentary debates since 1955."
)
_SPEECH_MATCH_NOUN = "speech match"
_SPEECH_MATCHES_NOUN = "speech matches"
_SPEECH_NOUN = "speech"
_SPEECHES_NOUN = "speeches"
_TITLE_MATCH_NOUN = "title match"
_TITLE_MATCHES_NOUN = "title matches"
_REPORT_NOUN = "report"
_REPORTS_NOUN = "reports"
_PERSON_NOUN = "person"
_PEOPLE_NOUN = "people"
_ACT_NOUN = "Act"
_ACTS_NOUN = "Acts"
_MORE_THAN_PREFIX = "more than"
_NO_SPEECH_MATCHES_NOTE = (
    "No speech matches. All search terms must appear in the same paragraph. "
    'Try using fewer words. Common words like "the" are ignored.'
)
_NO_SPEECH_MATCHES_OPERATOR_WORDS_NOTE = (
    'No speech matches. Try using fewer words. Common words like "the" are ignored.'
)
_NO_SPEECHES_NOTE = "No speeches. Try a wider date range or another Parliament."
_NO_TITLE_MATCHES_NOTE = (
    "No title matches. All search terms must appear in the title. "
    'Try using fewer words. Common words like "the" are ignored.'
)
_NO_TITLE_MATCHES_OPERATOR_WORDS_NOTE = (
    'No title matches. Try using fewer words. Common words like "the" are ignored.'
)
_NO_REPORTS_NOTE = "No reports. Try a wider date range or another Parliament."
_TITLE_MATCHES_LINK_TEXT = "Title matches"
_REPORTS_LINK_TEXT = "Reports"
_SPEECH_MATCHES_LINK_TEXT = "Speech matches"
_SPEECHES_LINK_TEXT = "Speeches"
_NEXT_PAGE_LINK_TEXT = "Next page"
_SEARCH_BUSY_NOTE = (
    "Search is busy. Too many searches are running. Try again in a moment."
)
_SEARCH_TIMED_OUT_NOTE = (
    "The search took too long. Choose a report type or use From and To to search "
    "a shorter period. Then try again."
)
_SEARCH_TOO_MANY_ALTERNATIVES_NOTE = (
    "Remove some alternatives joined by OR to bring this search within the "
    f"limit of {MAX_SEARCH_QUERY_GROUP_COUNT} combinations."
)
_SEARCH_CONNECTOR_WITHOUT_OPERAND_NOTE = (
    "Put a plain word or phrase on each side of every connector. To leave out "
    "linked words, place the exclusion before their first word and remove any "
    "exclusions inside the linked words or on a bracket."
)
_SEARCH_WILDCARD_ROOT_TOO_SHORT_NOTE = (
    f"Type at least {MIN_WILDCARD_ROOT_LETTER_COUNT} letters before the wildcard mark."
)
_SEARCH_TOO_MANY_DISTANCE_CHECKS_NOTE = (
    "Use smaller numbers in the connectors, fewer alternatives joined by OR beside "
    "them, or /p to find words in the same paragraph."
)
_SEARCH_WILDCARD_IN_NEGATED_PROXIMITY_NOTE = (
    "Replace each wildcard word in the linked words affected by an exclusion "
    "with a whole word."
)
_SEARCH_EXCLUDED_WORDS_ONLY_NOTE = (
    "A minus sign excludes a word. Add a word to search for, "
    "or choose a person or constituency."
)
_SEARCH_CONSTITUENCY_NOT_FOUND_NOTE_PREFIX = "No constituency called"
_SEARCH_CONSTITUENCY_NOT_FOUND_NOTE = (
    "Check the spelling. A constituency can be listed under another name "
    "after its boundaries change."
)
_SEARCH_ACT_NOT_FOUND_NOTE_PREFIX = "No Act has the code"
_SEARCH_FAILED_NOTE = "Couldn't run the search."


class _SearchTab(StrEnum):
    TITLES = "titles"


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
    report_type: Optional[ReportType] = Field(default=None, alias="type")
    person_id: Optional[int] = Field(
        default=None, alias="person", ge=1, le=MAX_INTEGER_COLUMN_VALUE
    )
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
    return (
        f"{paragraph_start}<strong>{_get_speaker_label_html(speech)}</strong>"
        f"{language_note}: {escape(speech.transcript)}</p>"
    )


def _get_report_citation_html(
    report: GetReportResponse, column_range: ReportColumnRangeData
) -> str:
    citation_title = (
        _LEGISLATIVE_ASSEMBLY_CITATION_TITLE
        if report.parliament_number == _LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
        else _PARLIAMENT_CITATION_TITLE
    )
    citation = (
        f"{citation_title} ({get_sitting_date_label(report.sitting_date)}) "
        f"vol {report.volume_number}"
    )
    if column_range.column_start is None or column_range.column_end is None:
        return f"<p>{escape(citation)}. {_NO_COLUMNS_NOTE}</p>"
    if column_range.column_start == column_range.column_end:
        return f"<p>{escape(citation)} at col {column_range.column_start}</p>"
    return (
        f"<p>{escape(citation)} at cols "
        f"{column_range.column_start} to {column_range.column_end}</p>"
    )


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


def _get_report_html(
    report: GetReportResponse, column_range: ReportColumnRangeData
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
            _get_report_citation_html(report, column_range),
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


def _get_sitting_item_html(sitting: SittingData) -> str:
    return (
        f'<li><a href="{SITTING_PATH_PREFIX}{escape(sitting.sitting_date.isoformat())}">'
        f"{escape(get_sitting_date_label(sitting.sitting_date))}</a></li>"
    )


def _get_search_example_url(site_url: Optional[str]) -> str:
    if site_url is None:
        return _SEARCH_EXAMPLE_PATH
    return f"{site_url.rstrip(URL_SEPARATOR)}{_SEARCH_EXAMPLE_PATH}"


def _get_home_html(
    title: str,
    description: str,
    search_example_url: str,
    parliaments: list[ParliamentData],
    recent_sittings: list[SittingData],
) -> str:
    parliament_items = [
        f'<li><a href="/sittings?parliament={escape(str(parliament.parliament_number))}">'
        f"{escape(_get_parliament_label(parliament.parliament_number))}</a></li>"
        for parliament in parliaments
    ]
    sitting_items = [_get_sitting_item_html(sitting) for sitting in recent_sittings]
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(title)}</h1>",
            f"<p>{escape(description)}</p>",
            f"<p>Search: {escape(search_example_url)}</p>",
            _SEARCH_FORM_HTML,
            f'<p><a href="{_PEOPLE_PATH}">{_PEOPLE_LINK_TEXT}</a></p>',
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
    title: str, parliament_number: int, sittings: list[SittingData]
) -> str:
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(title)}</h1>",
            f"<h2>{escape(_get_parliament_label(parliament_number))}</h2>",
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
    return _NAME_LIST_LAST_SEPARATOR if index == count - 1 else _NAME_LIST_SEPARATOR


def _get_asker_names_html(askers: list[SittingPersonData]) -> str:
    return "".join(
        f"{_get_name_list_separator(index, len(askers))}{_get_person_link_html(asker)}"
        for index, asker in enumerate(askers)
    )


# NOTE: the words of REPORT_TYPE_LABELS in app/src/constants/reports/constants.ts; a type missing here prints as the record stores it, as BadgeReportType.tsx does
def _get_report_type_label(report_type: str) -> str:
    if report_type == ReportType.ORAL_ANSWER:
        return "Oral answer"
    if report_type == ReportType.WRITTEN_ANSWER:
        return "Written answer"
    if report_type == ReportType.WRITTEN_ANSWER_TO_ORAL_QUESTION:
        return "Written answer to oral question"
    if report_type == ReportType.CLARIFICATION:
        return "Clarification"
    if report_type == ReportType.MOTION:
        return "Motion"
    if report_type == ReportType.ADJOURNMENT_MATTER:
        return "Adjournment matter"
    if report_type == ReportType.BILL:
        return "Bill"
    if report_type == ReportType.BILL_INTRODUCTION:
        return "Bill introduction"
    if report_type == ReportType.MINISTERIAL_STATEMENT:
        return "Ministerial statement"
    if report_type == ReportType.WRITTEN_STATEMENT:
        return "Written statement"
    if report_type == ReportType.BUDGET:
        return "Budget"
    if report_type == ReportType.SPEAKER:
        return "Presiding officer's statement"
    if report_type == ReportType.DEPUTY_SPEAKER:
        return "Deputy Speaker's statement"
    if report_type == ReportType.PERSONAL_EXPLANATION:
        return "Personal explanation"
    if report_type == ReportType.POINT_OF_ORDER:
        return "Point of order"
    if report_type == ReportType.TRIBUTE:
        return "Tribute"
    if report_type == ReportType.PRESIDENT_ADDRESS:
        return "President's address"
    if report_type == ReportType.PETITION:
        return "Petition"
    if report_type == ReportType.ADMIN_OATHS:
        return "Administration of oaths"
    if report_type == ReportType.OBITUARY_SPEECH:
        return "Obituary speech"
    if report_type == ReportType.YANG_DI_MESSAGE:
        return "Message from the Yang di-Pertuan Negara"
    if report_type == ReportType.MISCELLANEOUS:
        return "Miscellaneous"
    if report_type == ReportType.ASSENT_TO_BILLS_PASSED:
        return "Assent to Bills passed"
    return report_type


def _get_sitting_report_type_line_html(
    report: SittingReportData, people: SittingReportPeopleData
) -> str:
    type_label = escape(_get_report_type_label(report.report_type))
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
) -> str:
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{_SITTING_TITLE_PREFIX} "
            f'<time datetime="{escape(sitting.sitting_date.isoformat())}">'
            f"{escape(get_sitting_date_label(sitting.sitting_date))}</time></h1>",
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
    if contact_email is None:
        return f"<p>{escape(_ABOUT_CLOSING_PREFIX)}.</p>"
    return (
        f"<p>{escape(_ABOUT_CLOSING_PREFIX)}{escape(_ABOUT_CLOSING_EMAIL_PREFIX)}"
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
            _get_link_item_html(_SUPPORT_PATH, _SUPPORT_LINK_TEXT),
            _get_link_item_html(_SOURCE_CODE_URL, _GITHUB_LABEL),
            "</ul>",
            _get_about_closing_html(contact_email),
            "</main>",
        ]
    )


def _get_paragraph_lines(paragraphs: tuple[str, ...]) -> list[str]:
    return [f"<p>{escape(paragraph)}</p>" for paragraph in paragraphs]


def _get_list_lines(items: tuple[str, ...]) -> list[str]:
    return ["<ul>", *[f"<li>{escape(item)}</li>" for item in items], "</ul>"]


def _get_policies_link_paragraph_html(prefix: str, link_html: str, suffix: str) -> str:
    return f"<p>{escape(prefix)}{link_html}{escape(suffix)}</p>"


def _get_policies_errors_list_lines(contact_email: Optional[str]) -> list[str]:
    form_item_html = (
        f"<li>{escape(_POLICIES_ERRORS_FORM_PREFIX)}"
        f"{_get_link_html(_POLICIES_REPORT_ERROR_FORM_URL, _POLICIES_ERRORS_FORM_LABEL)}"
        f"{escape(_POLICIES_ERRORS_FORM_SUFFIX)}</li>"
    )
    if contact_email is None:
        return ["<ul>", form_item_html, "</ul>"]
    return [
        "<ul>",
        f"<li>{escape(_POLICIES_ERRORS_LINK_ITEM)}</li>",
        form_item_html,
        f"<li>{escape(_POLICIES_ERRORS_EMAIL_PREFIX)}"
        f"{_get_email_link_html(contact_email)}.</li>",
        "</ul>",
    ]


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
        f"<p>{escape(_POLICIES_PRIVACY_EVENTS_PARAGRAPH)}</p>",
    ]


def _get_policies_html(contact_email: Optional[str], is_analytics_enabled: bool) -> str:
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(_POLICIES_TITLE)}</h1>",
            "<h2>Why I built it</h2>",
            *_get_paragraph_lines(_POLICIES_WHY_PARAGRAPHS),
            "<h2>Leaving the conclusions to you</h2>",
            *_get_paragraph_lines(_POLICIES_CONCLUSIONS_PARAGRAPHS),
            "<h2>Parliament's text</h2>",
            *_get_paragraph_lines(_POLICIES_WHOSE_PARAGRAPHS),
            "<h2>How accurate is the copy?</h2>",
            *_get_paragraph_lines(_POLICIES_ACCURACY_PARAGRAPHS),
            *_get_list_lines(_POLICIES_ACCURACY_CHECK_ITEMS),
            _get_policies_link_paragraph_html(
                _POLICIES_ACCURACY_COVERAGE_PREFIX,
                _get_link_html(
                    _POLICIES_COVERAGE_ATTRIBUTION_PATH,
                    _POLICIES_ACCURACY_COVERAGE_LABEL,
                ),
                ".",
            ),
            "<h2>Errors and corrections</h2>",
            _get_policies_link_paragraph_html(
                _POLICIES_ERRORS_PREFIX,
                _get_link_html(_CORRECTIONS_LOG_URL, _POLICIES_ERRORS_LOG_LABEL),
                _POLICIES_ERRORS_LOG_SUFFIX,
            ),
            f"<p>{escape(_POLICIES_ERRORS_LIST_INTRODUCTION)}</p>",
            *_get_policies_errors_list_lines(contact_email),
            "<h2>Citing and linking</h2>",
            _get_policies_link_paragraph_html(
                _POLICIES_CITING_FIRST_PREFIX,
                _get_link_html(_OFFICIAL_RECORD_SEARCH_URL, _OFFICIAL_REPORT_LABEL),
                _POLICIES_CITING_FIRST_SUFFIX,
            ),
            f"<p>{escape(_POLICIES_CITING_SECOND_PARAGRAPH)}</p>",
            "<h2>Removing a report</h2>",
            _get_policies_removal_introduction_html(contact_email),
            f"<p>{escape(_POLICIES_REMOVAL_TAKEDOWN_PARAGRAPH)}</p>",
            f"<p>{escape(_POLICIES_REMOVAL_PAGE_PARAGRAPH)}</p>",
            "<h2>Automated access</h2>",
            f"<p>{escape(_POLICIES_ACCESS_RATE_PREFIX)}"
            f"<!--email_off--><code>{escape(_POLICIES_ACCESS_RATE_EXAMPLE)}</code>"
            "<!--/email_off-->.</p>",
            f"<p>{escape(_POLICIES_ACCESS_BULK_PARAGRAPH)}</p>",
            "<h2>Who runs the site</h2>",
            f"<p>{escape(_POLICIES_WHO_RUNS_PARAGRAPH)}</p>",
            "<h2>Accessibility</h2>",
            *_get_paragraph_lines(_POLICIES_ACCESSIBILITY_PARAGRAPHS),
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


def _get_how_parliament_works_paragraph_html(
    paragraph: tuple[str, tuple[tuple[str, str], ...], Optional[int]],
) -> str:
    text, links, footnote_number = paragraph
    text_parts = escape(text).split(_HOW_PARLIAMENT_WORKS_LINK_SLOT)
    linked_text_html = text_parts[0] + "".join(
        f"{_get_link_html(href, link_text)}{text_part}"
        for (href, link_text), text_part in zip(links, text_parts[1:], strict=True)
    )
    if footnote_number is None:
        return f"<p>{linked_text_html}</p>"
    marker_html = _get_how_parliament_works_note_marker_html(footnote_number)
    return f"<p>{linked_text_html.replace(_HOW_PARLIAMENT_WORKS_NOTE_SLOT, marker_html)}</p>"


def _get_how_parliament_works_paragraph_lines(
    paragraphs: tuple[tuple[str, tuple[tuple[str, str], ...], Optional[int]], ...],
) -> list[str]:
    return [
        _get_how_parliament_works_paragraph_html(paragraph) for paragraph in paragraphs
    ]


def _get_how_parliament_works_note_item_html(footnote_number: int, note: str) -> str:
    back_link = (
        f'<a href="#{_get_how_parliament_works_note_ref_id(footnote_number)}" '
        f'aria-label="{escape(_FOOTNOTE_BACK_LINK_NAME)}">'
        f"{_FOOTNOTE_BACK_LINK_TEXT}</a>"
    )
    return (
        f'<li id="{_get_how_parliament_works_note_id(footnote_number)}">'
        f"<p>{back_link} {escape(note)}</p></li>"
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
                f"<li>{escape(reading)}</li>"
                for reading in _HOW_PARLIAMENT_WORKS_READINGS
            ],
            "</ol>",
            *_get_how_parliament_works_paragraph_lines(
                _HOW_PARLIAMENT_WORKS_LAWS_PARAGRAPHS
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


def _get_coverage_date_label(sitting_date: date, language: str) -> str:
    if language == "ms":
        month_name = _MALAY_MONTH_NAMES[sitting_date.month - 1]
        return f"{sitting_date.day} {month_name} {sitting_date.year}"
    if language == "zh":
        return f"{sitting_date.year}年{sitting_date.month}月{sitting_date.day}日"
    if language == "ta":
        month_name = _TAMIL_MONTH_NAMES[sitting_date.month - 1]
        return f"{sitting_date.day} {month_name} {sitting_date.year}"
    return get_sitting_date_label(sitting_date)


def _get_coverage_summary_lines(coverage: GetCoverageResponse) -> list[str]:
    first_sitting_date = coverage.first_sitting_date
    last_sitting_date = coverage.last_sitting_date
    if first_sitting_date is None or last_sitting_date is None:
        return []
    return [
        f'<p lang="{language}">'
        + escape(
            template.format(
                first=_get_coverage_date_label(first_sitting_date, language),
                last=_get_coverage_date_label(last_sitting_date, language),
                reports=f"{coverage.report_count:,}",
                sittings=f"{coverage.sitting_count:,}",
                paragraphs=f"{coverage.speech_count:,}",
                people=f"{coverage.person_count:,}",
            )
        )
        + "</p>"
        for language, template in _COVERAGE_SUMMARY_TEMPLATES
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
        return "A member's question asked in a sitting and answered aloud by a minister during Question Time."
    if report_type == ReportType.WRITTEN_ANSWER:
        return "A question a member sent in for a written reply, with the minister's reply."
    if report_type == ReportType.WRITTEN_ANSWER_TO_ORAL_QUESTION:
        return "A question a member sent in to be answered aloud. Question Time ran out before it was reached, so the minister replied in writing."
    if report_type == ReportType.CLARIFICATION:
        return "A correction or addition someone makes aloud to something said earlier."
    if report_type == ReportType.MOTION:
        return "A proposal put to Parliament to debate and decide on, including proposals to end a sitting."
    if report_type == ReportType.ADJOURNMENT_MATTER:
        return "A short debate a member raises at the end of a sitting."
    if report_type == ReportType.BILL:
        return "A Bill's first, second, or third reading. A Bill is a proposed law, and each reading is one stage of Parliament's work on it."
    if report_type == ReportType.BILL_INTRODUCTION:
        return "A notice that a Bill was brought before Parliament."
    if report_type == ReportType.MINISTERIAL_STATEMENT:
        return (
            "A statement a minister makes to Parliament, not in answer to a question."
        )
    if report_type == ReportType.WRITTEN_STATEMENT:
        return "A written correction to something a minister or other office holder said earlier, shared with the permission of the person running the sitting."
    if report_type == ReportType.BUDGET:
        return "Parliament's debate on Government spending, including the Committee of Supply, where it debates each ministry's spending."
    if report_type == ReportType.SPEAKER:
        return "A statement or decision by the presiding officer, the person running the sitting."
    if report_type == ReportType.DEPUTY_SPEAKER:
        return "A statement by the Deputy Speaker."
    if report_type == ReportType.PERSONAL_EXPLANATION:
        return "A member explaining or correcting something that concerns them, with the permission of the person running the sitting."
    if report_type == ReportType.POINT_OF_ORDER:
        return "A member asking the person running the sitting to decide whether Parliament is following its rules."
    if report_type == ReportType.TRIBUTE:
        return "Words honouring a member or a public figure."
    if report_type == ReportType.PRESIDENT_ADDRESS:
        return "The President's speech at the opening of a session, a period of Parliament's work, with the debate on it and each ministry's written plans."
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
    share = Decimal(numerator / denominator) * _PERCENT_FACTOR
    return f"{share.quantize(_WHOLE_NUMBER, rounding=ROUND_HALF_UP)}%"


def _get_coverage_text_date_range(coverage: GetCoverageResponse) -> str:
    first_sitting_date = coverage.text_first_sitting_date
    last_sitting_date = coverage.text_last_sitting_date
    if first_sitting_date is None or last_sitting_date is None:
        return ""
    return _COVERAGE_HOLDINGS_RANGE.format(
        first=get_sitting_date_label(first_sitting_date),
        last=get_sitting_date_label(last_sitting_date),
    )


def _get_coverage_holdings_lines(coverage: GetCoverageResponse) -> list[str]:
    if coverage.speech_count == 0:
        return []
    annex_link_html = _get_link_html(
        f"{_COVERAGE_PATH}#{_COVERAGE_ANNEX_SECTION_ID}",
        _COVERAGE_HOLDINGS_ANNEX_LINK_LABEL,
    )
    return [
        _get_coverage_section_heading_html(
            _COVERAGE_COUNTS_SECTION_ID, _COVERAGE_COUNTS_HEADING
        ),
        f"<p>{escape(_COVERAGE_HOLDINGS_PREFIX)}{coverage.speech_count:,}"
        f"{escape(_COVERAGE_HOLDINGS_AMOUNT_SUFFIX)}"
        f"{escape(_get_coverage_text_date_range(coverage))}"
        f"{escape(_COVERAGE_HOLDINGS_SHARE_PREFIX)}"
        f"{_get_coverage_percent_label(coverage.linked_speech_count, coverage.speech_count)}"
        f"{escape(_COVERAGE_HOLDINGS_SHARE_SUFFIX)}{annex_link_html}.</p>",
    ]


def _get_coverage_text_gathered_lines() -> list[str]:
    return [
        _get_coverage_section_heading_html(
            _COVERAGE_TEXT_GATHERED_SECTION_ID, _COVERAGE_TEXT_GATHERED_HEADING
        ),
        *_get_paragraph_lines(_COVERAGE_TEXT_GATHERED_PARAGRAPHS),
        f"<p>{escape(_COVERAGE_HOW_THIS_WAS_BUILT_PREFIX)}"
        f"{_get_link_html(_COVERAGE_HOW_THIS_WAS_BUILT_URL, _COVERAGE_HOW_THIS_WAS_BUILT_LABEL)}.</p>",
    ]


def _get_coverage_attribution_lines() -> list[str]:
    return [
        _get_coverage_section_heading_html(
            _COVERAGE_ATTRIBUTION_SECTION_ID, _COVERAGE_ATTRIBUTION_HEADING
        ),
        f"<p>{escape(_COVERAGE_ATTRIBUTION_FIRST_PARAGRAPH)}</p>",
        f"<p>{escape(_COVERAGE_CHECK_REPORTS_PREFIX)}"
        f"{_get_link_html(_COVERAGE_CHECK_REPORTS_URL, _COVERAGE_CHECK_REPORTS_LABEL)}"
        f"{escape(_COVERAGE_CORRECTIONS_LOG_PREFIX)}"
        f"{_get_link_html(_CORRECTIONS_LOG_URL, _COVERAGE_CORRECTIONS_LOG_LABEL)}"
        f"{escape(_COVERAGE_DATA_LOSS_REGISTER_PREFIX)}"
        f"{_get_link_html(_COVERAGE_DATA_LOSS_REGISTER_URL, _COVERAGE_DATA_LOSS_REGISTER_LABEL)}"
        f"{escape(_COVERAGE_DATA_LOSS_REGISTER_SUFFIX)}</p>",
    ]


def _get_coverage_gap_subsection_lines(
    subsection_id: str, heading: str, items: tuple[str, ...]
) -> list[str]:
    return [
        _get_coverage_subsection_heading_html(subsection_id, heading),
        *_get_list_lines(
            tuple(
                item.format(
                    lost_character=_COVERAGE_LOST_CHARACTER,
                    speaker_type_label=_get_report_type_label(ReportType.SPEAKER),
                    act_source_name=_ACT_SOURCE_NAME,
                )
                for item in items
            )
        ),
    ]


def _get_coverage_gaps_lines() -> list[str]:
    return [
        _get_coverage_section_heading_html(
            _COVERAGE_GAPS_SECTION_ID, _COVERAGE_GAPS_HEADING
        ),
        f"<p>{escape(_COVERAGE_GAPS_PARAGRAPH)}</p>",
        *[
            line
            for subsection_id, heading, items in _COVERAGE_GAP_SUBSECTIONS
            for line in _get_coverage_gap_subsection_lines(
                subsection_id, heading, items
            )
        ],
    ]


def _get_coverage_term_lines(terms: tuple[tuple[str, str], ...]) -> list[str]:
    return [
        "<dl>",
        *[
            line
            for term, definition in terms
            for line in (f"<dt>{escape(term)}</dt>", f"<dd>{escape(definition)}</dd>")
        ],
        "</dl>",
    ]


def _get_coverage_record_terms() -> tuple[tuple[str, str], ...]:
    return tuple(
        (
            term,
            definition.format(
                oral_answer=_get_report_type_label(ReportType.ORAL_ANSWER),
                written_answer=_get_report_type_label(ReportType.WRITTEN_ANSWER),
                written_answer_na=_get_report_type_label(
                    ReportType.WRITTEN_ANSWER_TO_ORAL_QUESTION
                ),
            ),
        )
        for term, definition in _COVERAGE_RECORD_TERMS
    )


def _get_coverage_report_type_group_lines(
    group_id: str, heading: str, report_types: tuple[ReportType, ...]
) -> list[str]:
    return [
        _get_coverage_subsection_heading_html(group_id, heading),
        *_get_coverage_term_lines(
            tuple(
                (
                    _get_report_type_label(report_type),
                    _get_report_type_description(report_type),
                )
                for report_type in report_types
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
        _get_coverage_subsection_heading_html(
            _COVERAGE_RECORD_TERMS_ID, _COVERAGE_RECORD_TERMS_HEADING
        ),
        *_get_coverage_term_lines(_get_coverage_record_terms()),
        *[
            line
            for group_id, heading, report_types in _COVERAGE_REPORT_TYPE_GROUPS
            for line in _get_coverage_report_type_group_lines(
                group_id, heading, report_types
            )
        ],
    ]


def _get_coverage_counts_table_lines(coverage: GetCoverageResponse) -> list[str]:
    counts = (
        coverage.report_count,
        coverage.text_report_count,
        coverage.speech_count,
        coverage.linked_speech_count,
        coverage.person_count,
        coverage.membership_count,
        coverage.sitting_count,
        coverage.attendance_count,
        coverage.linked_attendance_count,
    )
    return [
        "<table>",
        f"<caption>{escape(_COVERAGE_COUNTS_CAPTION)}</caption>",
        "<thead>",
        _COVERAGE_COUNTS_HEADER_ROW_HTML,
        "</thead>",
        "<tbody>",
        *[
            f'<tr><th scope="row">{escape(label)}</th><td>{count:,}</td></tr>'
            for label, count in zip(_COVERAGE_COUNT_LABELS, counts)
        ],
        "</tbody>",
        "</table>",
    ]


def _get_coverage_day_month_label(sitting_date: date) -> str:
    return f"{sitting_date.day} {sitting_date:%B}"


def _get_coverage_year_note(
    year: int, first_sitting_date: date, last_sitting_date: date
) -> Optional[str]:
    if year == _COVERAGE_CHANGEOVER_YEAR:
        return _COVERAGE_CHANGEOVER_NOTE.format(
            legislative_assembly=_LEGISLATIVE_ASSEMBLY_LABEL,
            assembly_last=_get_coverage_day_month_label(
                _COVERAGE_LEGISLATIVE_ASSEMBLY_LAST_SITTING_DATE
            ),
            parliament_first=_get_coverage_day_month_label(
                _COVERAGE_PARLIAMENT_ONE_FIRST_SITTING_DATE
            ),
        )
    if year == first_sitting_date.year:
        return (
            f"{_COVERAGE_FIRST_YEAR_NOTE_PREFIX}"
            f"{_get_coverage_day_month_label(first_sitting_date)}"
        )
    if year == last_sitting_date.year:
        return (
            f"{_COVERAGE_LAST_YEAR_NOTE_PREFIX}"
            f"{_get_coverage_day_month_label(last_sitting_date)}"
        )
    return None


def _get_coverage_year_row_html(
    year: YearCoverageData, first_sitting_date: date, last_sitting_date: date
) -> str:
    year_note = _get_coverage_year_note(
        year.year, first_sitting_date, last_sitting_date
    )
    year_note_html = "" if year_note is None else f"<br>{escape(year_note)}"
    without_text_count = year.report_count - year.text_report_count
    without_text_label = f"{without_text_count:,}" if without_text_count > 0 else ""
    return (
        f'<tr><th scope="row">{year.year}{year_note_html}</th>'
        f"<td>{year.sitting_count:,}</td><td>{year.report_count:,}</td>"
        f"<td>{year.text_report_count:,}</td><td>{without_text_label}</td></tr>"
    )


def _get_coverage_years_lines(
    coverage: GetCoverageResponse, first_sitting_date: date, last_sitting_date: date
) -> list[str]:
    return [
        _get_coverage_subsection_heading_html(
            _COVERAGE_YEARS_ID, _COVERAGE_YEARS_HEADING
        ),
        "<table>",
        f"<caption>{escape(_COVERAGE_YEARS_CAPTION)}</caption>",
        "<thead>",
        _COVERAGE_YEARS_HEADER_ROW_HTML,
        "</thead>",
        "<tbody>",
        *[
            _get_coverage_year_row_html(year, first_sitting_date, last_sitting_date)
            for year in coverage.years
        ],
        "</tbody>",
        "</table>",
    ]


def _get_coverage_annex_years_lines(coverage: GetCoverageResponse) -> list[str]:
    first_sitting_date = coverage.first_sitting_date
    last_sitting_date = coverage.last_sitting_date
    if first_sitting_date is None or last_sitting_date is None:
        return []
    return _get_coverage_years_lines(coverage, first_sitting_date, last_sitting_date)


def _get_coverage_annex_lines(coverage: GetCoverageResponse) -> list[str]:
    return [
        _get_coverage_section_heading_html(
            _COVERAGE_ANNEX_SECTION_ID, _COVERAGE_ANNEX_HEADING
        ),
        *_get_paragraph_lines(_COVERAGE_ANNEX_PARAGRAPHS),
        *_get_coverage_counts_table_lines(coverage),
        *_get_coverage_annex_years_lines(coverage),
    ]


def _get_coverage_html(
    coverage: GetCoverageResponse, contact_email: Optional[str]
) -> str:
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(_COVERAGE_TITLE)}</h1>",
            *_get_coverage_summary_lines(coverage),
            _get_coverage_section_heading_html(
                _COVERAGE_PARLIAMENT_LINKS_HEADING_ID,
                _COVERAGE_PARLIAMENT_LINKS_HEADING,
            ),
            "<ul>",
            _get_link_item_html(_OFFICIAL_RECORD_SEARCH_URL, _OFFICIAL_REPORT_LABEL),
            "</ul>",
            *_get_coverage_holdings_lines(coverage),
            *_get_coverage_text_gathered_lines(),
            *_get_coverage_attribution_lines(),
            *_get_coverage_gaps_lines(),
            *_get_coverage_terms_lines(),
            *_get_coverage_annex_lines(coverage),
            f"<p>{escape(_LAST_REVISED_PREFIX)}"
            f"{escape(get_sitting_date_label(_COVERAGE_LAST_REVISED_DATE))}.</p>",
            *_get_coverage_report_an_error_lines(contact_email),
            f"<p>{_get_link_html(_SUPPORT_PATH, _SUPPORT_LINK_TEXT)}</p>",
            "</main>",
        ]
    )


def _get_person_membership_text(membership: MembershipData) -> str:
    constituencies = "".join(
        f"{_CONSTITUENCY_SEPARATOR}{constituency}"
        for constituency in membership.constituencies
    )
    return (
        f"{_get_parliament_label(membership.parliament_number)}"
        f"{constituencies}{_CONSTITUENCY_SEPARATOR}{membership.party}"
    )


def _is_sitting_member(person: PersonData) -> bool:
    return any(
        membership.parliament_number == _LATEST_MEMBERSHIP_PARLIAMENT_NUMBER
        and membership.is_member
        for membership in person.memberships
    )


def _get_people_item_html(person: PersonData) -> str:
    link = (
        f'<a href="{_PEOPLE_PATH}/{person.person_id}-{escape(person.person_slug)}">'
        f"{escape(person.canonical_name)}</a>"
    )
    mark = _SITTING_MEMBER_MARK if _is_sitting_member(person) else ""
    memberships = "; ".join(
        _get_person_membership_text(membership) for membership in person.memberships
    )
    return f"<li>{link}{mark}<br>{escape(memberships)}</li>"


def _get_people_html(persons: list[PersonData]) -> str:
    noun = _PERSON_NOUN if len(persons) == 1 else _PEOPLE_NOUN
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{_PEOPLE_TITLE}</h1>",
            f"<p>{len(persons):,} {noun}</p>",
            "<ul>",
            *[_get_people_item_html(person) for person in persons],
            "</ul>",
            "</main>",
        ]
    )


def _get_membership_row_html(membership: PersonMembershipData) -> str:
    parliament_label = _get_parliament_label(membership.parliament_number)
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


def _get_person_report_item_html(report: PersonReportData) -> str:
    anchor = (
        ""
        if report.first_speech_ordinal is None
        else f"#s{report.first_speech_ordinal}"
    )
    return (
        f'<li><a href="{REPORT_PATH_PREFIX}{escape(quote(report.report_slug, safe=NO_SAFE_CHARACTERS))}{anchor}">'
        f"{escape(report.title)}</a>, "
        f'<time datetime="{escape(report.sitting_date.isoformat())}">'
        f"{escape(get_sitting_date_label(report.sitting_date))}</time>, "
        f"{escape(_get_report_type_label(report.report_type))}</li>"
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


def _get_person_report_lines(person_reports: GetPersonReportsResponse) -> list[str]:
    if person_reports.reports == []:
        return [f"<p>{escape(_NO_PERSON_REPORTS_NOTE)}</p>"]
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


def _get_person_html(
    person: GetPersonResponse, person_reports: GetPersonReportsResponse
) -> str:
    person_search_query = urlencode({_PERSON_PARAMETER: person.person_id})
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(person.canonical_name)}</h1>",
            f"<h2>{_MEMBERSHIPS_HEADING}</h2>",
            "<table>",
            _MEMBERSHIPS_HEADER_ROW_HTML,
            *[
                _get_membership_row_html(membership)
                for membership in person.memberships
            ],
            "</table>",
            f"<h2>{_PERSON_REPORTS_HEADING}</h2>",
            f'<p><a href="{_SEARCH_PATH}?{escape(person_search_query)}">'
            f"{escape(_PERSON_SPEECHES_LINK_TEXT)}</a></p>",
            *_get_person_report_lines(person_reports),
            "</main>",
        ]
    )


@dataclass(frozen=True)
class _ActEvent:
    entry: ActEntryData
    report: Optional[ActEntryReportData]
    select_committee_report: Optional[SelectCommitteeReportData]
    bill_title: str
    label: str
    sort_date: str
    is_newest_reading: bool


def _get_act_entry_reports_oldest_first(
    entry: ActEntryData,
) -> list[ActEntryReportData]:
    if entry.bill is None:
        return []
    return sorted(entry.bill.reports, key=lambda report: report.sitting_date)


def _get_act_reading_label(
    report: ActEntryReportData, earlier_reports: list[ActEntryReportData]
) -> str:
    earlier_stages = {
        stage for earlier_report in earlier_reports for stage in earlier_report.stages
    }
    is_continued = (
        BillStage.SECOND_READING_ORDER in earlier_stages
        and BillStage.SECOND_READING_AGREED not in earlier_stages
    )
    is_third_reading_continued = (
        BillStage.THIRD_READING_ORDER in earlier_stages
        and BillStage.THIRD_READING not in earlier_stages
    )
    unnamed_label = _SECOND_READING_CONTINUED_LABEL if is_continued else _DEBATE_LABEL
    second_reading_label = (
        _SECOND_READING_CONTINUED_LABEL if is_continued else _SECOND_READING_LABEL
    )
    third_reading_label = (
        _THIRD_READING_CONTINUED_LABEL
        if is_third_reading_continued
        else _THIRD_READING_LABEL
    )
    is_second_reading_order = BillStage.SECOND_READING_ORDER in report.stages
    is_second_reading_agreed = BillStage.SECOND_READING_AGREED in report.stages
    is_third_reading = (
        BillStage.THIRD_READING_ORDER in report.stages
        or BillStage.THIRD_READING in report.stages
    )
    labelled_conditions = [
        (BillStage.FIRST_READING in report.stages, _FIRST_READING_LABEL),
        (is_second_reading_order, _SECOND_READING_LABEL),
        (
            not is_second_reading_order and is_second_reading_agreed,
            second_reading_label,
        ),
        (is_third_reading, third_reading_label),
    ]
    labels = [label for is_present, label in labelled_conditions if is_present]
    if labels == []:
        if is_third_reading_continued:
            return _THIRD_READING_CONTINUED_LABEL
        return unnamed_label
    return ", ".join(labels)


def _get_act_entry_date_text(entries_up_to_entry: list[ActEntryData]) -> str:
    for entry in reversed(entries_up_to_entry):
        if entry.commencement_date is not None:
            return entry.commencement_date.isoformat()
    return _NO_ACT_EVENT_DATE


def _get_act_entry_select_committee_events(entry: ActEntryData) -> list[_ActEvent]:
    if entry.bill is None:
        return []
    return [
        _ActEvent(
            entry=entry,
            report=None,
            select_committee_report=select_committee_report,
            bill_title=entry.bill.title,
            label=_SELECT_COMMITTEE_REPORT_LABEL,
            sort_date=select_committee_report.presentation_date.isoformat(),
            is_newest_reading=False,
        )
        for select_committee_report in entry.bill.select_committee_reports
    ]


def _get_act_entry_events(entry: ActEntryData, entry_date_text: str) -> list[_ActEvent]:
    reports = _get_act_entry_reports_oldest_first(entry)
    reading_events = [
        _ActEvent(
            entry=entry,
            report=report,
            select_committee_report=None,
            bill_title=_NO_BILL_TITLE,
            label=_get_act_reading_label(report, reports[:index]),
            sort_date=report.sitting_date.isoformat(),
            is_newest_reading=index == len(reports) - 1,
        )
        for index, report in enumerate(reports)
    ]
    return [
        *sorted(
            [*_get_act_entry_select_committee_events(entry), *reading_events],
            key=attrgetter("sort_date"),
        ),
        _ActEvent(
            entry=entry,
            report=None,
            select_committee_report=None,
            bill_title=_NO_BILL_TITLE,
            label=_NO_ACT_EVENT_LABEL,
            sort_date=entry_date_text,
            is_newest_reading=False,
        ),
    ]


# NOTE: the order of getActEventsNewestFirst in app/src/lib/actTimeline.ts. Reversing the record order and sorting by date, newest first, keeps a later entry above an earlier one on one date, because the sort is stable
def _get_act_events_newest_first(entries: list[ActEntryData]) -> list[_ActEvent]:
    ordered_entries = sorted(entries, key=lambda entry: entry.ordinal)
    events_in_record_order = [
        event
        for index, entry in enumerate(ordered_entries)
        for event in _get_act_entry_events(
            entry, _get_act_entry_date_text(ordered_entries[: index + 1])
        )
    ]
    return sorted(
        reversed(events_in_record_order), key=attrgetter("sort_date"), reverse=True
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
        if event.report is None
        and event.select_committee_report is None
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


def _get_act_date_html(event_date: date) -> str:
    return (
        f'<time datetime="{escape(event_date.isoformat())}">'
        f"{escape(get_sitting_date_label(event_date))}</time>"
    )


def _get_other_act_count_text(act_count: int) -> str:
    other_act_count = act_count - 1
    noun = _ACT_NOUN if other_act_count == 1 else _ACTS_NOUN
    return f"Also changed {other_act_count:,} other {noun}"


def _get_other_act_count_html(event: _ActEvent) -> str:
    if (
        not event.is_newest_reading
        or event.entry.bill is None
        or event.entry.bill.act_count < _MIN_ACT_COUNT_WITH_OTHERS
    ):
        return ""
    return f" ({escape(_get_other_act_count_text(event.entry.bill.act_count))})"


def _get_act_reading_item_html(event: _ActEvent, report: ActEntryReportData) -> str:
    return (
        f'<li><a href="{REPORT_PATH_PREFIX}{escape(quote(report.report_slug, safe=NO_SAFE_CHARACTERS))}">'
        f"{_get_act_date_html(report.sitting_date)}</a>, "
        f"{escape(event.label)}: {escape(report.title)}"
        f"{_get_other_act_count_html(event)}</li>"
    )


def _get_act_select_committee_item_html(
    event: _ActEvent, select_committee_report: SelectCommitteeReportData
) -> str:
    return (
        f'<li><a href="{escape(select_committee_report.pdf_url)}">'
        f"{_get_act_date_html(select_committee_report.presentation_date)}</a>, "
        f"{escape(event.label)}: {escape(event.bill_title)}</li>"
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
    if event.select_committee_report is not None:
        return _get_act_select_committee_item_html(event, event.select_committee_report)
    if event.report is not None:
        return _get_act_reading_item_html(event, event.report)
    return _get_act_legislation_item_html(
        event.entry, act_title, event.entry.ordinal == original_ordinal
    )


def _is_act_with_reports(entries: list[ActEntryData]) -> bool:
    return any(entry.bill is not None and entry.bill.reports != [] for entry in entries)


def _get_act_event_lines(act: GetActResponse) -> list[str]:
    if act.entries == []:
        return [f"<p>{escape(_NO_ACT_HISTORY_NOTE)}</p>"]
    events = _get_act_events_newest_first(act.entries)
    original_ordinal = _get_original_act_ordinal(act.title, events)
    return [
        "<ol>",
        *[
            _get_act_event_item_html(event, act.title, original_ordinal)
            for event in events
        ],
        "</ol>",
    ]


def _get_act_search_lines(act: GetActResponse) -> list[str]:
    if not _is_act_with_reports(act.entries):
        return []
    search_query = urlencode({_ACT_PARAMETER: act.sso_code})
    return [
        f"<p>{_get_link_html(f'{_SEARCH_PATH}?{search_query}', _ACT_SEARCH_LINK_TEXT)}</p>"
    ]


def _get_act_html(act: GetActResponse) -> str:
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(act.title)}</h1>",
            f"<p>Source: {_get_link_html(act.sso_url, _ACT_SOURCE_NAME)}</p>",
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


def _get_speech_match_item_html(speech_match: SpeechMatchData, query: str) -> str:
    speaker_html = (
        ""
        if speech_match.speaker_label == _NO_SPEAKER_LABEL
        else f"<strong>{escape(speech_match.speaker_label)}</strong>: "
    )
    snippet_html = (
        escape(speech_match.snippet)
        .replace(escape(_SNIPPET_MARK_START), _SNIPPET_MARK_START)
        .replace(escape(_SNIPPET_MARK_END), _SNIPPET_MARK_END)
    )
    return (
        f'<li><a href="{escape(_get_speech_match_url(speech_match, query))}">'
        f"{escape(speech_match.title)}</a>, "
        f'<time datetime="{escape(speech_match.sitting_date.isoformat())}">'
        f"{escape(get_sitting_date_label(speech_match.sitting_date))}</time><br>"
        f"{speaker_html}{snippet_html}</li>"
    )


def _get_report_match_item_html(report_match: ReportMatchData, query: str) -> str:
    report_url = _get_highlighted_report_url(report_match.report_slug, query)
    return (
        f'<li><a href="{escape(report_url)}">{escape(report_match.title)}</a>, '
        f'<time datetime="{escape(report_match.sitting_date.isoformat())}">'
        f"{escape(get_sitting_date_label(report_match.sitting_date))}</time></li>"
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


# NOTE: a report title carries no seat and no Act, so the app offers title matches only without a seat or Act filter, and without words only when no person is chosen
def _is_title_search_offered(parameters: _SearchPageParameters) -> bool:
    return (
        parameters.constituency is None
        and parameters.act_sso_code is None
        and (
            not _is_query_without_search_words(parameters.query)
            or parameters.person_id is None
        )
    )


def _should_search_titles(
    tab: Optional[str], parameters: _SearchPageParameters
) -> bool:
    return tab == _SearchTab.TITLES and _is_title_search_offered(parameters)


def _get_title_search_lines(
    query_parameters: Mapping[str, str],
    parameters: _SearchPageParameters,
    is_query_without_search_words: bool,
) -> list[str]:
    if not _is_title_search_offered(parameters):
        return []
    link_text = (
        _REPORTS_LINK_TEXT
        if is_query_without_search_words
        else _TITLE_MATCHES_LINK_TEXT
    )
    title_search_url = _get_search_url(query_parameters, _SearchTab.TITLES, None)
    return [f'<p><a href="{escape(title_search_url)}">{link_text}</a></p>']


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
    title_search_lines = _get_title_search_lines(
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
            title, [*title_search_lines, f"<p>{escape(no_results_note)}</p>"]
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
            *title_search_lines,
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


def _get_title_search_results_html(
    title: str,
    query_parameters: Mapping[str, str],
    parameters: _SearchPageParameters,
    search_reports_response: SearchReportsResponse,
) -> str:
    is_query_without_search_words = _is_query_without_search_words(parameters.query)
    speech_search_line = _get_speech_search_line(
        query_parameters, is_query_without_search_words
    )
    if search_reports_response.results == []:
        no_results_note = (
            _NO_REPORTS_NOTE
            if is_query_without_search_words
            else (
                _NO_TITLE_MATCHES_OPERATOR_WORDS_NOTE
                if is_operator_word_in_query(parameters.query)
                else _NO_TITLE_MATCHES_NOTE
            )
        )
        return _get_search_html(
            title, [speech_search_line, f"<p>{escape(no_results_note)}</p>"]
        )
    return _get_search_html(
        title,
        [
            _get_match_count_html(
                search_reports_response.total_count,
                search_reports_response.is_total_capped,
                _REPORT_NOUN if is_query_without_search_words else _TITLE_MATCH_NOUN,
                (
                    _REPORTS_NOUN
                    if is_query_without_search_words
                    else _TITLE_MATCHES_NOUN
                ),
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


def _get_report_page_text_html(report_slug: str) -> str:
    try:
        with Session(engine) as session:
            return _get_report_html(
                report_service.get_report(report_slug, None, None, session),
                report_service.get_report_column_range(report_slug, session),
            )
    except ReportNotFoundException:
        return _NO_PAGE_TEXT
    except ReportTakenDownException:
        return _NO_PAGE_TEXT
    except SQLAlchemyError:
        return _NO_PAGE_TEXT


def _get_home_page_text_html(title: str, description: str) -> str:
    try:
        with Session(engine) as session:
            parliaments = parliament_service.get_all_parliaments(session).parliaments
            if not parliaments:
                return _NO_PAGE_TEXT
            latest_parliament_number = max(
                parliament.parliament_number for parliament in parliaments
            )
            sittings = sitting_service.get_all_sittings(
                latest_parliament_number, session
            ).sittings
            recent_sittings = sorted(
                sittings, key=lambda sitting: sitting.sitting_date, reverse=True
            )[:_RECENT_SITTING_COUNT]
            return _get_home_html(
                title,
                description,
                _get_search_example_url(settings.site_url),
                parliaments,
                recent_sittings,
            )
    except SQLAlchemyError:
        return _NO_PAGE_TEXT


def _get_parliament_sittings_page_text_html(
    title: str, parliament_text: Optional[str]
) -> str:
    if parliament_text is None:
        return _NO_PAGE_TEXT
    try:
        parliament_number = int(parliament_text)
        with Session(engine) as session:
            sittings = sitting_service.get_all_sittings(
                parliament_number, session
            ).sittings
            if not sittings:
                return _NO_PAGE_TEXT
            return _get_parliament_sittings_html(title, parliament_number, sittings)
    except ValueError:
        return _NO_PAGE_TEXT
    except SQLAlchemyError:
        return _NO_PAGE_TEXT


def _get_sitting_page_text_html(sitting_date_text: str) -> str:
    try:
        sitting_date = date.fromisoformat(sitting_date_text)
        with Session(engine) as session:
            sitting = sitting_service.get_sitting(sitting_date, session)
            return _get_sitting_html(
                sitting,
                sitting_service.get_sitting_report_people(sitting_date, session),
            )
    except ValueError:
        return _NO_PAGE_TEXT
    except SittingNotFoundException:
        return _NO_PAGE_TEXT
    except SQLAlchemyError:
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
            )
    except PersonNotFoundException:
        return _NO_PAGE_TEXT
    except SQLAlchemyError:
        return _NO_PAGE_TEXT


def _get_act_page_text_html(sso_code: str) -> str:
    try:
        with Session(engine) as session:
            return _get_act_html(act_service.get_act(sso_code, session))
    except ActNotFoundException:
        return _NO_PAGE_TEXT
    except SQLAlchemyError:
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
_MINISTRY_NOTE_MARKER_NAME_TEMPLATE = "Note {number}: earlier names of {name}"
_MINISTRY_NOTE_DATE_IN_PREFIX = "in "
_MINISTRY_NOTE_DATE_ON_PREFIX = "on "
_MINISTRY_SOURCE_SITE_HOST = "openhansard.sg"
_MINISTRY_SOURCE_REPORT_PATH_PREFIX = "/reports/"
_MINISTRY_SOURCE_REPORT_LINK_TEXT = "Hansard"
_MINISTRY_SOURCE_HOST_WWW_PREFIX = "www."
_MINISTRY_PRIME_MINISTERS_OFFICE_NAME = "Prime Minister's Office"
_MINISTRY_ACTING_PREFIX = "Acting "
_MINISTRY_HOLDER_ROLE_SEPARATOR = ", "
_MINISTRY_NAME_LIST_OXFORD_LAST_SEPARATOR = ", and "
_MINISTRY_OXFORD_COMMA_NAME_COUNT = 3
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
_OFFICE_NOTE_PRINTED_SLOT = "{printed}"
_OFFICE_NOTE_READING_SLOT = "{reading}"
_OFFICE_NOTE_COUNT_SLOT = "{n}"
_OFFICE_NOTE_TOTAL_SLOT = "{m}"
_OFFICE_NOTE_MINUTES_SLOT = "{minutes}"
_OFFICE_MISREAD_NOTE_BOTH_SIDES = "Parliament's copy reads '{printed}' here. The sittings before and after read '{reading}'."
_OFFICE_MISREAD_NOTE_BEFORE = (
    "Parliament's copy reads '{printed}' here. The sittings before read '{reading}'."
)
_OFFICE_MISREAD_NOTE_AFTER = (
    "Parliament's copy reads '{printed}' here. The sittings after read '{reading}'."
)
_OFFICE_MINUTES_NOTE_OPENING = "Parliament's copy reads '{printed}' here."
_OFFICE_MINUTES_NOTE_SOME = "Parliament's minutes for {n} of these {m} sittings, the Votes and Proceedings, read '{minutes}'."
_OFFICE_MINUTES_NOTE_ONE = "Parliament's minutes for this sitting, the Votes and Proceedings, read '{minutes}'."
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


def _get_ministry_date_range_text(first_date: date, last_date: date) -> str:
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


def _join_ministry_names(names: list[str]) -> str:
    joined_names = ""
    for index, name in enumerate(names):
        is_oxford_last = (
            len(names) >= _MINISTRY_OXFORD_COMMA_NAME_COUNT and index == len(names) - 1
        )
        separator = (
            _MINISTRY_NAME_LIST_OXFORD_LAST_SEPARATOR
            if is_oxford_last
            else _get_name_list_separator(index, len(names))
        )
        joined_names = f"{joined_names}{separator}{name}"
    return joined_names


def _get_ministry_role_group_line(role: str, names: list[str]) -> str:
    joined_names = _join_ministry_names(names)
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
            f"<p>{escape(_get_ministry_date_range_text(printed_name.first_sitting_date, printed_name.last_sitting_date))}</p>",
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


def _get_office_misread_note(office_printed: str, misread: OfficeMisreadData) -> str:
    return (
        _get_office_misread_note_template(misread.neighbour_side)
        .replace(_OFFICE_NOTE_PRINTED_SLOT, office_printed)
        .replace(_OFFICE_NOTE_READING_SLOT, misread.neighbour_office_printed)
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
        sentences.append(
            _get_office_misread_note(
                printed_range.office_printed, printed_range.misread
            )
        )
    if printed_range.minutes_titles != [] and printed_range.misread is None:
        sentences.append(
            _OFFICE_MINUTES_NOTE_OPENING.replace(
                _OFFICE_NOTE_PRINTED_SLOT, printed_range.office_printed
            )
        )
    for minutes_title in printed_range.minutes_titles:
        sentences.append(
            _get_office_minutes_sentence(minutes_title, printed_range.sitting_count)
        )
    return _OFFICE_NOTE_SEPARATOR.join(sentences)


def _get_ministry_range_item_html(printed_range: PrintedRangeData) -> str:
    note = _get_office_range_note(printed_range)
    note_html = "" if note == "" else f"<p>{escape(note)}</p>"
    period = _get_ministry_date_range_text(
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


def _get_ministry_html(response: GetMinistryResponse) -> str:
    return _LINE_SEPARATOR.join(
        [
            _PAGE_TEXT_START,
            f"<h1>{escape(response.name)}</h1>",
            *_get_ministry_former_lines(response),
            *_get_ministry_printed_as_lines(response),
            *_get_ministry_lane_lines(response),
            *_get_ministry_see_also_lines(response),
            "</main>",
        ]
    )


def _get_ministries_page_text_html() -> str:
    try:
        with Session(engine) as session:
            return _get_ministries_html(office_service.get_all_ministries(session))
    except SQLAlchemyError:
        return _NO_PAGE_TEXT


def _get_ministry_page_text_html(ministry_slug: str) -> str:
    try:
        with Session(engine) as session:
            return _get_ministry_html(
                office_service.get_ministry(ministry_slug, session)
            )
    except OfficeMinistryNotFoundException:
        return _NO_PAGE_TEXT
    except SQLAlchemyError:
        return _NO_PAGE_TEXT


def _get_coverage_page_text_html() -> str:
    try:
        with Session(engine) as session, Session(engine) as refresh_run_session:
            return _get_coverage_html(
                coverage_service.get_coverage(session, refresh_run_session),
                settings.contact_email,
            )
    except SQLAlchemyError:
        return _NO_PAGE_TEXT


def _get_people_page_text_html() -> str:
    try:
        with Session(engine) as session:
            return _get_people_html(
                person_service.get_all_persons(None, None, None, session).persons
            )
    except SQLAlchemyError:
        return _NO_PAGE_TEXT


# NOTE: the app asks only for title matches without text while a person is chosen, so the page text asks for the same
def _get_is_text_available_filter(person_id: Optional[int]) -> Optional[bool]:
    if person_id is None:
        return None
    return False


def _get_title_search_html(
    title: str, query_parameters: Mapping[str, str], parameters: _SearchPageParameters
) -> str:
    is_text_available = _get_is_text_available_filter(parameters.person_id)
    validate_can_search_reports(
        parameters.query,
        parameters.parliament_number,
        parameters.date_from,
        parameters.date_to,
        parameters.report_type,
        is_text_available,
    )
    with Session(search_engine) as session:
        return _get_title_search_results_html(
            title,
            query_parameters,
            parameters,
            search_service.search_reports(
                parameters.query,
                parameters.parliament_number,
                parameters.date_from,
                parameters.date_to,
                parameters.report_type,
                is_text_available,
                _get_search_sort(parameters.query, parameters.sort),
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
        if _should_search_titles(query_parameters.get(_TAB_PARAMETER), parameters):
            return _get_title_search_html(title, query_parameters, parameters)
        validate_can_search_speeches(
            parameters.query,
            parameters.parliament_number,
            parameters.date_from,
            parameters.date_to,
            parameters.report_type,
            parameters.person_id,
            parameters.constituency,
            parameters.act_sso_code,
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
                    _get_search_sort(parameters.query, parameters.sort),
                    parameters.page,
                    _SEARCH_PAGE_SIZE,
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
            title, f"{_SEARCH_ACT_NOT_FOUND_NOTE_PREFIX} {act_sso_code}."
        )
    except SearchBusyException:
        return _get_search_note_html(title, _SEARCH_BUSY_NOTE)
    except SearchTimedOutException:
        return _get_search_note_html(title, _SEARCH_TIMED_OUT_NOTE)
    except SQLAlchemyError:
        return _NO_PAGE_TEXT


# NOTE: a report is the only page whose preview carries a sitting date, so a report that was not found costs no second lookup
def get_page_text_html(
    path: str,
    query_parameters: Mapping[str, str],
    is_document_request: bool,
    preview: PreviewData,
) -> str:
    if path == _HOME_PATH:
        return _get_home_page_text_html(preview.title, preview.description)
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
    if path == _PEOPLE_PATH:
        return _get_people_page_text_html()
    if path == _SITTINGS_PATH:
        return _get_parliament_sittings_page_text_html(
            preview.title, query_parameters.get(_PARLIAMENT_PARAMETER)
        )
    # NOTE: a browser's page load runs the search from React, so writing it here as well would spend a second of the three search slots on every visit
    if path == _SEARCH_PATH and not is_document_request:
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
    act_match = _ACT_PATH.match(path)
    if act_match is not None and preview.is_found:
        return _get_act_page_text_html(act_match.group(1))
    if path == _MINISTRIES_PATH:
        return _get_ministries_page_text_html()
    ministry_match = _MINISTRY_PATH.match(path)
    if ministry_match is not None and preview.is_found:
        return _get_ministry_page_text_html(ministry_match.group(1))
    return _NO_PAGE_TEXT


# NOTE: createRoot in app/src/main.tsx empties #root on its first render, so React replaces this text rather than hydrating it, and the text need not match the React markup
def get_index_html_with_page_text(index_html: str, page_text_html: str) -> str:
    head, root_element, tail = index_html.partition(_ROOT_ELEMENT)
    if root_element == _NO_ROOT_ELEMENT:
        return index_html
    return f'{head}<div id="root">{page_text_html}</div>{tail}'
