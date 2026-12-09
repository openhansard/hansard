SEARCH_SPEECHES_DESCRIPTION = "Searches the paragraphs of the record. Words are matched after stemming. A quoted phrase matches as written, a capital `OR` joins alternatives, a minus sign before a word leaves it out, and `/3` matches words within 3 of each other. At least one word or one filter other than `report` is required. Each result is one paragraph with a snippet, its report, and its speaker label. When `is_total_capped` is true, `total_count` is a lower bound."
SEARCH_REPORTS_DESCRIPTION = "Searches report titles. Words are matched after stemming. A quoted phrase matches as written, a capital `OR` joins alternatives, a minus sign before a word leaves it out, and `/3` matches words within 3 of each other. At least one word or one filter is required. Each result is one report. When `is_total_capped` is true, `total_count` is a lower bound."
GET_REPORT_MATCHED_WORDS_DESCRIPTION = "Returns words to highlight using the speech search syntax. Quoted words are included even if they do not occur in the report."
GET_REPORT_PICTURE_DESCRIPTION = (
    "Returns the picture as an image, with its media type in `Content-Type`."
)
LIST_PERSON_REPORTS_DESCRIPTION = "Lists the reports the person spoke in, newest first."
LIST_PERSON_BILLS_DESCRIPTION = "Lists Bills whose readings or budget debates the person spoke in, with their reports and paragraph counts."
LIST_PERSON_PRINTED_RANGES_DESCRIPTION = "Groups office titles by membership, with the first and last sitting where each title was printed."
LIST_SITTINGS_DESCRIPTION = (
    "Set at least one of `parliament_number`, `assembly_election_year`, or `year`."
)
LIST_OPENING_SITTINGS_DESCRIPTION = "Lists the first sitting of each Parliament and Legislative Assembly term. Member lists include entries from the next sitting where the opening list omits them. Nominated members appear separately with their first sitting dates."
LIST_LATEST_SITTING_LEAVE_PERIODS_DESCRIPTION = "Uses the latest sitting with recorded leave entries and returns the periods covering that sitting."
GET_COVERAGE_DESCRIPTION = "Returns archive counts, sitting dates, and attribution figures by group of Parliaments. `speech_count` counts paragraphs. Attribution shares are fractions from 0 to 1."
GET_REFRESH_DESCRIPTION = "Returns the latest sitting date with text and the date of the last successful check of Parliament's records, in Singapore time. Dates are null when no successful check is available."
