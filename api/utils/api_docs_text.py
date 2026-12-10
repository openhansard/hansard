SEARCH_SPEECHES_DESCRIPTION = "Searches the paragraphs of the record. Words are matched after stemming. A quoted phrase matches as written, a capital `OR` joins alternatives, a minus sign before a word leaves it out, and `/3` matches words within 3 of each other. At least one word or one filter other than `report` is required. Each result is one paragraph with a snippet, its report, and its speaker label. When `is_total_capped` is true, `total_count` is a lower bound. On page 50, the last page, `has_next_page` is false even when more paragraphs match."
SEARCH_REPORTS_DESCRIPTION = "Searches report titles. Words are matched after stemming. A quoted phrase matches as written, a capital `OR` joins alternatives, a minus sign before a word leaves it out, and `/3` matches words within 3 of each other. At least one word or one filter is required. Each result is one report. Only titles are searched, so a title with no match does not mean no report holds the words. When `is_total_capped` is true, `total_count` is a lower bound. On page 50, the last page, `has_next_page` is false even when more reports match."
SEARCH_REPORT_MATCHES_SUMMARY = "Search whole reports"
SEARCH_REPORT_MATCHES_DESCRIPTION = "Searches report text and titles for most of the search words. Words can occur in different paragraphs. Words are matched after stemming, as in speech search. Quoted phrases, hyphenated words, wildcards, and conditions joined by connectors are checked within one paragraph or the title. Words joined by a typed `AND` must all be found. A minus sign or `NOT` before a word leaves out every report that holds it. At least one word or one filter is required. With no words, it lists every report the filters keep. By default, results are ordered by the number of words found, then by a score that gives titles more weight and accounts for length. With `person_id`, only that person's own paragraphs count towards a match. Each result is one report with its slug, title, type, sitting date, Parliament, text availability, title snippet, and division count. `speech_ordinal` identifies the paragraph holding the most of the found words. It is null when no words were given or when only the title holds the found words. When `is_total_capped` is true, `total_count` is a lower bound. On page 50, the last page, `has_next_page` is false even when more reports match."
ASKER_REPEAT_OF_DESCRIPTION = "ASTRA: what the list holds: the reports where this member's question counts, when the record prints it again here, and that an empty list means the question counts in this report"
CONTINUED_REPORTS_DESCRIPTION = "ASTRA: what the list holds: the reports that continue this one's exchange, where the question counted here was carried on, and that it is empty for any other report"
GET_REPORT_MATCHED_WORDS_DESCRIPTION = "Returns words to highlight using the speech search syntax. Quoted words are included even if they do not occur in the report."
GET_REPORT_PICTURE_DESCRIPTION = (
    "Returns the picture as an image, with its media type in `Content-Type`."
)
LIST_PERSON_REPORTS_DESCRIPTION = "Lists the person's reports, newest first. They include reports where the person asked a written question or gave a written answer. Each row's `speech_count` counts the person's own paragraphs in that report. `total_count` counts all the person's reports whatever `filter` or `type` is set."
LIST_PERSON_BILLS_DESCRIPTION = "Lists Bills whose readings or budget debates the person spoke in, with their reports and paragraph counts."
LIST_PERSON_PRINTED_RANGES_DESCRIPTION = "Groups office titles by membership, with the first and last sitting where each title was printed."
LIST_SITTINGS_DESCRIPTION = (
    "Set at least one of `parliament_number`, `assembly_election_year`, or `year`."
)
LIST_OPENING_SITTINGS_DESCRIPTION = "Lists the first sitting of each Parliament and Legislative Assembly term. Member lists include entries from the next sitting where the opening list omits them. Nominated members appear separately with their first sitting dates."
LIST_LATEST_SITTING_LEAVE_PERIODS_DESCRIPTION = "Uses the latest sitting with recorded leave entries and returns the periods covering that sitting."
GET_COVERAGE_DESCRIPTION = "Returns archive counts, sitting dates, and attribution figures by group of Parliaments. `speech_count` counts paragraphs. Attribution shares are fractions from 0 to 1."
GET_REFRESH_DESCRIPTION = "Returns the latest sitting date with text and the date of the last successful check of Parliament's records, in Singapore time. Dates are null when no successful check is available."
PARAMETER_Q_SPEECHES_DESCRIPTION = "Search words, up to 256 characters, or leave empty when a filter other than `report` is set."
PARAMETER_Q_REPORTS_DESCRIPTION = "Words to find in report titles, up to 256 characters, or leave empty when a filter is set."
PARAMETER_Q_REPORT_MATCHES_DESCRIPTION = "Words to find across a report's text and title, up to 256 characters, or leave empty when a filter is set."
PARAMETER_PERSON_ID_REPORT_MATCHES_DESCRIPTION = "The `person_id` from `GET /people`. Search only this person's own paragraphs, taken together within each report. Report titles and other people's paragraphs do not count towards a match."
PARAMETER_Q_MATCHED_DESCRIPTION = "Search words to highlight, up to 512 characters."
PARAMETER_S_ORDINAL_DESCRIPTION = "The paragraph's `ordinal` from a speech search result, supplied with `q` to check its link."
PARAMETER_Q_ANCHOR_DESCRIPTION = "The paragraph's `anchor` from a speech search result, its first eight words, supplied with `s` to check its link."
PARAMETER_REPORT_SLUG_PATH_DESCRIPTION = (
    "The `report_slug` from a search result or sitting's reports."
)
PARAMETER_SHA256_DESCRIPTION = "The picture's hash from the report's `pictures` list."
PARAMETER_PERSON_ID_DESCRIPTION = "The `person_id` from `GET /people`."
PARAMETER_PARLIAMENT_NUMBER_DESCRIPTION = (
    "The Parliament number, or `0` for the Legislative Assembly from 1955 to 1965."
)
PARAMETER_ASSEMBLY_ELECTION_YEAR_DESCRIPTION = (
    "The Legislative Assembly term's election year: `1955`, `1959`, or `1963`."
)
PARAMETER_YEAR_DESCRIPTION = "The calendar year of the sitting."
PARAMETER_SITTING_DATE_DESCRIPTION = "The sitting date in `YYYY-MM-DD` form."
PARAMETER_PARTY_DESCRIPTION = "The party name as recorded in a person's membership."
PARAMETER_SEARCH_CONSTITUENCY_DESCRIPTION = "The whole name of a seat, ignoring case and a trailing GRC or SMC. Hyphens and runs of spaces count as one space. A name that matches no seat returns 404 (`search.constituency_not_found`). The filter keeps the paragraphs of the seat's members dated within the sittings they sat for it. It leaves out paragraphs spoken from the chair (labels such as Mr Speaker, Deputy Speaker, or The Chairman), which `person_id` keeps."
PARAMETER_CONSTITUENCY_DESCRIPTION = "Part of a constituency name, ignoring case. `tampines` returns the members for Tampines, Tampines Changkat, and Punggol-Tampines."
PARAMETER_REPORT_FILTER_DESCRIPTION = (
    "Set to `asked` for only the reports where the person asked the question."
)
PARAMETER_PERSON_REPORT_TYPE_DESCRIPTION = (
    "A report type code, such as `oral-answer`, `written-answer`, or `bill`."
)
PARAMETER_REPORT_TYPE_DESCRIPTION = (
    "A report type code, such as `oral-answer`, `written-answer`, or `bill`."
)
PARAMETER_DATE_FROM_DESCRIPTION = (
    "Include sittings on or after this date, in `YYYY-MM-DD` form."
)
PARAMETER_DATE_TO_DESCRIPTION = (
    "Include sittings on or before this date, in `YYYY-MM-DD` form."
)
PARAMETER_REPORT_QUERY_DESCRIPTION = (
    "A report's `report_slug`, supplied with search words or another filter."
)
PARAMETER_ACT_DESCRIPTION = (
    "An Act's `sso_code` from `GET /acts`, to search the reports linked to its Bills."
)
PARAMETER_MINISTRY_DESCRIPTION = "A ministry's `slug` from `GET /offices/ministries`, to search questions put to that ministry."
PARAMETER_IS_TEXT_AVAILABLE_DESCRIPTION = (
    "Set to `true` for reports with typed text or `false` for reports without it."
)
PARAMETER_SORT_DESCRIPTION = "Order by `relevance` by default, `date` for newest first, or `oldest` for oldest first."
PARAMETER_SEARCH_PAGE_DESCRIPTION = "Page number from 1 to 50, default 1."
PARAMETER_PAGE_DESCRIPTION = "Page number starting at 1, default 1."
PARAMETER_PAGE_SIZE_DESCRIPTION = "Results per page from 1 to 100, default 20."
PARAMETER_MATCHES_PER_REPORT_DESCRIPTION = (
    "Limit the matching paragraphs returned from each report to a number from 1 to 100."
)
PARAMETER_SSO_CODE_DESCRIPTION = (
    "The Singapore Statutes Online code from `GET /acts`, such as `AA2004`."
)
PARAMETER_MINISTRY_SLUG_DESCRIPTION = "The `slug` from `GET /offices/ministries`."
PARAMETER_DIVISION_REPORT_SLUG_DESCRIPTION = (
    "A report's `report_slug`, to return only its recorded votes."
)
TAG_SEARCH_DESCRIPTION = "Words in paragraphs, or in report titles"
TAG_REPORTS_DESCRIPTION = (
    "One report with its paragraphs, pictures, related reports, and files"
)
TAG_PEOPLE_DESCRIPTION = (
    "Each person, with memberships, reports, leave, Bills, and offices"
)
TAG_SITTINGS_DESCRIPTION = "Days the House sat, their reports, members, and files"
TAG_PARLIAMENTS_DESCRIPTION = (
    "Each Parliament and Legislative Assembly term, with counts and dates"
)
TAG_ACTS_DESCRIPTION = "Acts, each with its Bills and debates"
TAG_DIVISIONS_DESCRIPTION = "Recorded votes, by Parliament, date, or report"
TAG_OFFICES_DESCRIPTION = "Ministries, portfolios, and offices with their holders"
TAG_ARCHIVE_DESCRIPTION = (
    "Counts, sitting dates, and attribution figures for the whole record"
)
TAG_UPDATES_DESCRIPTION = (
    "Latest sitting with text, and when Parliament's records were last checked"
)
