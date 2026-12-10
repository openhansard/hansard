SEARCH_SPEECHES_DESCRIPTION = "Searches paragraphs. Supports stemming, quoted phrases, `OR`, `-word` exclusions, and `/N` proximity. Requires `q` or a filter other than `report`. When `is_total_capped` is true, `total_count` is a lower bound. Results cap at page 50."
SEARCH_REPORTS_DESCRIPTION = "Searches report titles only, using speech search syntax. Requires `q` or a filter. When `is_total_capped` is true, `total_count` is a lower bound. Results cap at page 50."
SEARCH_REPORT_MATCHES_SUMMARY = "Search whole reports"
SEARCH_REPORT_MATCHES_DESCRIPTION = "Searches report text and titles for most query words, which may appear in different paragraphs. Supports speech search syntax plus `AND` and `NOT`. Requires `q` or a filter. With `person_id`, only that person's paragraphs count. `speech_ordinal` is null when no words are given or only the title matches. Results cap at page 50."
ASKER_REPEAT_OF_DESCRIPTION = (
    "Reports where this repeated question is counted. Empty if counted in this report."
)
CONTINUED_REPORTS_DESCRIPTION = (
    "Later reports continuing this report's question exchange."
)
GET_REPORT_MATCHED_WORDS_DESCRIPTION = "Uses speech search syntax. Quoted words are returned even if absent from the report."
LIST_PERSON_REPORTS_DESCRIPTION = "Newest first. Includes reports where the person asked or answered a written question. `total_count` ignores `filter` and `type`."
LIST_PERSON_BILLS_DESCRIPTION = (
    "Bills whose readings or budget debates the person spoke in."
)
LIST_SITTINGS_DESCRIPTION = (
    "Set at least one of `parliament_number`, `assembly_election_year`, or `year`."
)
LIST_OPENING_SITTINGS_DESCRIPTION = "First sitting of each term. Member lists include entries from the next sitting where the opening list omits them."
LIST_LATEST_SITTING_LEAVE_PERIODS_DESCRIPTION = (
    "Uses the latest sitting that has recorded leave entries."
)
GET_COVERAGE_DESCRIPTION = "Attribution shares are fractions from 0 to 1."
GET_REFRESH_DESCRIPTION = (
    "Dates are in Singapore time, or null if no successful check exists."
)
PARAMETER_PERSON_ID_REPORT_MATCHES_DESCRIPTION = (
    "Match only this person's own paragraphs, excluding titles and other speakers."
)
PARAMETER_S_ORDINAL_DESCRIPTION = (
    "Paragraph ordinal; pass with `q` to verify a speech link."
)
PARAMETER_Q_ANCHOR_DESCRIPTION = (
    "First eight words of the paragraph; pass with `s` to verify a speech link."
)
PARAMETER_PARLIAMENT_NUMBER_DESCRIPTION = (
    "Parliament number, or `0` for the Legislative Assembly (1955 to 1965)."
)
PARAMETER_ASSEMBLY_ELECTION_YEAR_DESCRIPTION = (
    "Legislative Assembly election year: `1955`, `1959`, or `1963`."
)
PARAMETER_SEARCH_CONSTITUENCY_DESCRIPTION = "Full seat name (case-insensitive, trailing GRC or SMC ignored). Excludes paragraphs spoken from the chair."
PARAMETER_CONSTITUENCY_DESCRIPTION = (
    "Case-insensitive substring match on constituency name."
)
PARAMETER_REPORT_FILTER_DESCRIPTION = (
    "Use `asked` for reports where the person asked the question."
)
PARAMETER_REPORT_QUERY_DESCRIPTION = (
    "Filter by `report_slug`. Must be paired with `q` or another filter."
)
PARAMETER_ACT_DESCRIPTION = "Act `sso_code` from `GET /acts`."
PARAMETER_MINISTRY_DESCRIPTION = "Ministry `slug` from `GET /offices/ministries`."
PARAMETER_MATCHES_PER_REPORT_DESCRIPTION = (
    "Max matching paragraphs returned per report."
)
GET_DIVISION_DESCRIPTION = "TODO(astra): description. Facts: a division is a counted vote; the latest one stored is 4 February 2025; recorded dissents are not in it."
PARAMETER_DIVISION_NUMBER_DESCRIPTION = "TODO(astra): parameter description. Facts: the division's number within its report, in speech order, from 1; it is `division_number` on `GET /divisions` rows."
LIST_MINUTES_DESCRIPTION = "TODO(astra): description. Facts: the files are the ones Parliament lists online, from 12 January 2005; `printed_label` is as Parliament's index printed it at the time, and a file type or size it names may differ from the file now at `file_url`; no text from the files is returned."
PARAMETER_MINUTES_STATUS_DESCRIPTION = "TODO(astra): parameter description. Facts: `NOT_YET_LISTED` a sitting with no file listed yet; `LISTED` a file is listed and its text is not stored yet; `TEXT_STORED` the text is stored; `FILE_NOT_FOUND` no file was found at the listed address; `NEEDS_REVIEW` the file could not be read, or is a Word file."
MINUTES_HEADING_DESCRIPTION = "TODO(astra): heading description. Facts: a Votes and Proceedings file records what the House did at a sitting, divisions included; this section returns the file addresses, one row a sitting day."
