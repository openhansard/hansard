SEARCH_SPEECHES_DESCRIPTION = "Searches paragraphs. Supports stemming, quoted phrases, `OR`, `-word` exclusions, and `/N` proximity. Requires `q` or a filter other than `report`. When `is_total_capped` is true, `total_count` is a lower bound. Results cap at page 50."
SEARCH_REPORTS_DESCRIPTION = "Searches report titles only, using speech search syntax. Requires `q` or a filter. When `is_total_capped` is true, `total_count` is a lower bound. Results cap at page 50."
SEARCH_REPORT_MATCHES_SUMMARY = "Search whole reports"
SEARCH_REPORT_MATCHES_DESCRIPTION = "Searches report text and titles for most query words, which may appear in different paragraphs. Supports speech search syntax plus `AND` and `NOT`. Requires `q` or a filter. With `person_id`, only that person's paragraphs count. `speech_ordinal` is the paragraph that holds the most of the found words, null when no words are given or only the title matches. When `is_total_capped` is true, `total_count` is a lower bound; a quoted phrase alone found in many paragraphs, or a search that excludes a quoted phrase holding a common word such as `the`, stops at the first hundred at or above the page's last result. Results cap at page 50."
ASKER_REPEAT_OF_DESCRIPTION = (
    "Reports where this repeated question is counted. Empty if counted in this report."
)
CONTINUED_REPORTS_DESCRIPTION = (
    "Later reports continuing this report's question exchange."
)
DEBATE_REPORTS_DESCRIPTION = 'The reports of the debate this report belongs to, oldest first, when it ran over more than one report: a motion, a ministerial statement, the President\'s Address, the speech of the Governor or the Yang di-Pertuan Negara, or the Budget statement. A later day\'s report links to the first day\'s, and a report of a day those links prove joins when its title matches exactly after case, punctuation, "the", "of" and a leading APPENDIX are set aside. Null for any other report.'
FIRST_SPEAKER_NAME_DESCRIPTION = "The first person to speak in the report, leaving out whoever is in the chair. Null when nobody outside the chair speaks, or when the record's label for that speaker is not matched to a person."
TEXT_CHANGE_FOUND_DATE_DESCRIPTION = "The Singapore date this site first found Parliament's copy changed to the text shown. Null when the text shown is the one first copied."
SPEECH_SNIPPET_DESCRIPTION = "Paragraph excerpt: the matching sentence, and the next one when it adds a search word, up to 60 words; the first 35 words with filters only. Full paragraph in `transcript` at the same `ordinal` in `GET /reports/{report_slug}`."
REPORT_MATCH_SPEAKER_LABEL_DESCRIPTION = "Printed speaker label of the paragraph at `speech_ordinal`. Empty if it has none or `speech_ordinal` is null."
REPORT_MATCH_SPEECH_SNIPPET_DESCRIPTION = "Excerpt of the paragraph at `speech_ordinal`, as `GET /search/speeches` cuts one: a matching sentence, and the next one when it adds a search word, up to 60 words, marked. Empty if `speech_ordinal` is null."
READING_LABEL_DESCRIPTION = "The reading of a Bill that this report holds, as the Act page labels it, such as `Second reading continued, Third reading`. Empty unless the report is of type `bill` and linked to a Bill."
ADDED_FORMS_DESCRIPTION = "The other spellings this search also read, each beside the word of the query it was added for. `is_added_form_more_common` is true when more of the record holds the added spelling than the typed one. Empty when none was added. A quoted word, a wildcard word, a left-out word, a word whose other spelling the search already holds, a search with a distance connector such as `/3`, one of more than four alternatives and one with more than four two-word, hyphenated or checked spellings keep their spelling."
ABSENT_WORDS_DESCRIPTION = "The words of the query that no report holds, in the order typed. A word counts as held when the record has it, another form of it, or another spelling the search reads with it. Quoted words, wildcard words, left-out words, operator words and words with a full stop in them are not checked."
SUGGESTED_WORD_DESCRIPTION = "A word of the record one letter away with the same consonants, held by 20 reports or more. `null` when there is none, or the typed word has fewer than 5 letters or anything but letters."
SPEECH_KIND_DESCRIPTION = "`SPEECH`: a member's spoken or written words, including written answers. `PROCEDURAL`: a step in the House's business. `CHAMBER_EVENT`: something that happened in the room. `EDITORIAL_NOTE`: a reporter's or editor's note. `DOCUMENT_TEXT`: a document quoted into the record. `HEADING`: a title or caption. `UNCLASSIFIED`: no speaker and no rule matched. `null`: not classified; may still be speech."
IS_SHARED_ROLE_CREDIT_DESCRIPTION = "True when the printed label names an office held by several people at once, such as Deputy Speaker or Chairman, without a person's name. Rules infer `person_id` from who was in the chair; an unrecorded change of chair can make it wrong."
LINKED_ROW_COUNT_DESCRIPTION = "Paragraphs linked to a person in this group. Excludes those with no printed speaker label, so the groups sum to less than `linked_speech_count`. `all_linked_share` and `text_share` include those paragraphs."
GET_REPORT_MATCHED_WORDS_DESCRIPTION = "Uses speech search syntax. `words` holds the report's forms of words typed without quotes, in small letters. `quoted_texts` holds each quoted term as the report prints it, capitals included."
LIST_PERSON_REPORTS_DESCRIPTION = "Newest first. Includes reports where the person asked or answered a written question. `total_count` ignores `filter` and `type`."
LIST_MINISTRY_REPORTS_DESCRIPTION = "Newest first. Includes written answers and questions put to the ministry under its former names."
LIST_PERSON_BILLS_DESCRIPTION = (
    "Bills whose readings or budget debates the person spoke in."
)
LIST_PERSON_PUT_FORWARD_DESCRIPTION = 'Bills, motions, amendments, adjournment matters and petitions the person put before the House, newest first. Includes motions and amendments the person was only named on. Amendments make one row for each Bill or motion. A row\'s `results` hold its outcome as the record prints it. An amendment with no printed decision counts as agreed where a later line says "as amended".'
LIST_PERSON_DIVISIONS_DESCRIPTION = "Counted votes naming the person, newest first. `vote_choice` shows how the record lists them, including absent or paired on older lists. This list excludes votes where names are missing or do not add up to the printed counts. It uses Hansard's list when the Votes and Proceedings also names members."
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
PARAMETER_MINISTRY_DESCRIPTION = "Ministry `slug` from `GET /offices/ministries`. Matches questions put to that ministry, or its Budget debates when `report_type` is `budget` or `bills-and-budget`. Any other `report_type` that is not a question matches nothing."
PARAMETER_REPORT_TYPE_DESCRIPTION = "A stored report type such as `bill`, or a group of types: `question` for oral answers, written answers and written answers to oral questions, `bills-and-budget` for Bills, Bill introductions, assents to Bills passed and the Budget, `statement` for every kind of statement, clarification and personal explanation, or `proceeding` for the rest."
PARAMETER_ASKED_BY_DESCRIPTION = "Person `person_id` from `GET /people`. Keeps the question reports this person asked, the ones `GET /people/{person_id}/reports?filter=asked` lists. Every paragraph in them matches, the answer included; add `person_id` to keep one person's own."
PARAMETER_MATCHES_PER_REPORT_DESCRIPTION = (
    "Max matching paragraphs returned per report."
)
GET_DIVISION_DESCRIPTION = "A recorded vote, which Parliament calls a division, is a counted vote. The latest stored is 4 February 2025. Recorded dissents, where a member asks for their dissent to be noted on a voice vote, are on `GET /dissents`. Returns the question decided, report type, and counts as printed. Each vote carries the printed name, side, party, and person's `person_id`, `person_slug`, and `person_name`. Includes party counts and the paired Votes and Proceedings entry where there is one. Use the report's slug and the recorded vote's number within it."
DIVISION_LABEL_DESCRIPTION = "Short name of what was voted on, such as `Second reading`, `Amendment` or `Clause 4`, read from the question and, where the record prints only that a question was put, from the line that prints its result. `Vote` where neither names it."
DIVISION_IS_NAMES_LISTED_DESCRIPTION = "Whether `GET /divisions/{report_slug}/{division_number}` lists the members who voted. False where the record prints no names, or names that do not add up to the printed counts."
DIVISION_IS_SAME_VOTES_AS_SECOND_READING_DESCRIPTION = "True on a third reading where every member voted as they did on the Bill's second reading in the same report."
GET_ALL_DISSENTS_DESCRIPTION = "Votes the House decided without a count, where the record names the members who had a dissent or an abstention recorded. Returns every one stored, newest first, with every name printed. The record does not name the other members or say how they voted. The earliest stored is 23 October 2007."
DISSENT_LABEL_DESCRIPTION = "Short name of what was voted on, such as `Second reading` or `Clause 5`. A row that holds several votes names them all."
DISSENT_QUESTION_COUNT_DESCRIPTION = "How many votes the row holds. Votes in a row on one report share a row when the same members gave the same answers and the House decided them the same way."
DISSENT_DECISION_DESCRIPTION = (
    "What the House decided. Null where the record does not print it."
)
DISSENT_MINUTES_DESCRIPTION = "The minutes that name members the report leaves out. Null where the report prints every name."
DISSENT_TOTAL_COUNT_DESCRIPTION = (
    "How many votes the rows hold, which is more than the number of rows."
)
SEARCH_DIVISIONS_DESCRIPTION = "Searches the text and titles of the reports that hold a recorded vote or a recorded dissent, with the same word rules as `GET /search/report-matches`, and returns every report found. Match `report_slugs` with `report_slug` on `GET /divisions` and `GET /dissents`."
SEARCH_ABSENT_WORDS_DESCRIPTION = "Names the words of a search that appear nowhere in the record, with a suggested spelling where there is one. Ask it when a search finds no paragraph. It reads words as `GET /search/speeches` does and ignores every filter."
PARAMETER_DIVISION_NUMBER_DESCRIPTION = "Number of the recorded vote within the report, from 1 in printed order. The `division_number` on `GET /divisions` rows."
LIST_MINUTES_DESCRIPTION = "Files Parliament lists online, from 12 January 2005. `printed_label` keeps Parliament's index label as printed at the time. Any file type or size it names may differ from the file now at `file_url`. No file text is returned."
PARAMETER_MINUTES_STATUS_DESCRIPTION = "`NOT_YET_LISTED`: no file listed yet for the sitting. `LISTED`: file listed, text not yet stored. `TEXT_STORED`: text stored. `FILE_NOT_FOUND`: no file found at the listed address. `NEEDS_REVIEW`: file could not be read, or is a Word file."
LIST_BUDGETS_DESCRIPTION = "Newest first. Each `financial_year` is the year the financial year starts in, and `GET /budgets/{financial_year}` returns that year's Budget."
GET_BUDGET_DESCRIPTION = "`financial_year` is the year the financial year starts in. Head numbers, sums and Command paper numbers are as the record prints them, and no sums are added up."
GET_BUDGET_HEAD_DESCRIPTION = "Returns one Budget head's debate reports, MPs who raised subjects (`subject_raisers`), labelled office holders who spoke (`office_holders`, excluding presiding officers and the Leader of the Opposition), other speakers where there are no subjects (`members`), and sums voted (`votes`) as printed, with no sums added up. `subject_raisers` is empty before 2004 or where no subject heading is stored, and only then does `members` list speakers, leaving out office holders, the Speaker and any Chairman. `office_holders` can be empty, and `votes` is empty where no sum is stored, with `is_figure_misprinted` marking figures with a slip in Parliament's copy. Where part of this head's debate appears in another head's report, those speakers and subjects are included in this head's `subject_raisers`, `office_holders` and `members` lists and not the other head's."
MINUTES_HEADING_DESCRIPTION = "File addresses for Parliament's record of what the House did at each sitting, including recorded votes, with one row per sitting day."
