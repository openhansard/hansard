import { SearchSort } from '@/constants/search/enums'

export const SEARCH_SORT_DROPDOWN_OPTIONS = [
  { value: SearchSort.RELEVANCE, label: 'Relevance' },
  { value: SearchSort.DATE, label: 'Newest first' },
  { value: SearchSort.OLDEST, label: 'Oldest first' },
]

export const SEARCH_FORM_ID = 'search-form'

export const SEARCH_WORDS_MAX_LENGTH = 256

export const SEARCH_MIN_WILDCARD_ROOT_LETTER_COUNT = 3

export const SEARCH_MAX_CHECKED_DISTANCE_WORD_COUNT = 25

export const FIRST_SITTING_DATE = '1955-04-22'

export const SEARCH_DATE_OUT_OF_RANGE_ERROR =
  'Use a date from 22 April 1955 to today.'

export const SEARCH_WORDS_TOO_LONG_ERROR = `Use ${SEARCH_WORDS_MAX_LENGTH} characters or fewer.`

export const SEARCH_WORDS_TOO_LONG_NOTICE = `Search words are limited to ${SEARCH_WORDS_MAX_LENGTH} characters. Shorten them and search again.`

export const SEARCH_HELP_EXAMPLES = [
  {
    query: 'hawker rent',
    meaning:
      'Finds paragraphs with all the words, and reports with more than half of them',
  },
  {
    query: 'hawker AND rent',
    meaning: 'Requires both words, in one paragraph or in one report',
  },
  {
    query: '"carbon tax"',
    meaning: 'This exact phrase, including Carbon Tax',
  },
  {
    query: '"IPOS"',
    meaning:
      'Finds IPOS only, not ipos or IPOs (works for 2 to 5 capitals alone in quotes)',
  },
  {
    query: 'hawker rent OR lease',
    meaning: 'Hawker with either rent or lease',
  },
  { query: 'hawker NOT Covid', meaning: 'Leaves out results with Covid' },
  { query: 'hawker -Covid', meaning: 'Leaves out results with Covid' },
  {
    query: 'vaping (sale OR import)',
    meaning: 'Vaping with either sale or import',
  },
  { query: 's 33B', meaning: 'Finds "section 33B"' },
  {
    query: 'hawker rent or lease',
    meaning: 'Lowercase "or" is ignored; use capitals for OR',
  },
]

export const SEARCH_HELP_LEGAL_SHORTHAND_LABEL =
  'Westlaw and Lexis legal search shortcuts'

export const SEARCH_HELP_LEGAL_SHORTHAND_EXAMPLES = [
  {
    queries: ['hawker rent'],
    meaning:
      'A space means AND on Paragraph matches; Report matches needs more than half the words',
  },
  {
    queries: [
      'law /3 order',
      'law w/3 order',
      'law near/3 order',
      'law NEAR/3 order',
    ],
    meaning: 'Up to 3 words between them, in either order',
  },
  {
    queries: ['law +3 order', 'law pre/3 order', 'law onear/3 order'],
    meaning: 'Up to 3 words between them, with law first',
  },
  {
    queries: ['law NEAR order'],
    meaning: 'Up to 10 words between them, in either order',
  },
  {
    queries: ['hawker /s rent', 'hawker w/s rent'],
    meaning: `Up to ${SEARCH_MAX_CHECKED_DISTANCE_WORD_COUNT} words between them, in either order, as search cannot find sentence ends`,
  },
  {
    queries: ['hawker +s rent', 'hawker pre/s rent'],
    meaning: `Up to ${SEARCH_MAX_CHECKED_DISTANCE_WORD_COUNT} words between them, with hawker first`,
  },
  {
    queries: [
      'hawker & rent',
      'hawker /p rent',
      'hawker w/p rent',
      'hawker +p rent',
      'hawker pre/p rent',
    ],
    meaning: 'Same as a space; +p and pre/p do not check order',
  },
  {
    queries: ['law /50 order'],
    meaning: `Same as a space when the number exceeds ${SEARCH_MAX_CHECKED_DISTANCE_WORD_COUNT}`,
  },
  {
    queries: ['trust NOT w/5 charitable'],
    meaning:
      'A paragraph with "trust", and no "charitable" within 5 words of any "trust"',
  },
  {
    queries: ['tax % income /3 tax', 'tax NOT income /3 tax'],
    meaning: 'Leaves out results where income is within 3 words of tax',
  },
  {
    queries: ['hawker AND NOT Covid', 'hawker BUT NOT Covid', 'hawker % Covid'],
    meaning: 'Leaves out results with Covid',
  },
  {
    queries: ['crim!', 'crim*'],
    meaning: `Any ending after at least ${SEARCH_MIN_WILDCARD_ROOT_LETTER_COUNT} letters`,
  },
  {
    queries: ['Moham*d'],
    meaning: 'Any number of letters inside a word',
  },
  {
    queries: ['organi?ation'],
    meaning: 'Exactly one letter in place of ?',
  },
  {
    queries: ['#negligence'],
    meaning: 'The exact form, as with quotes',
  },
  {
    queries: ['"crim!"'],
    meaning: 'Finds only "crim"; marks inside quotes are not expanded',
  },
  {
    queries: ['ss 33A', 'Art 12', 'cl 5'],
    meaning: 'Finds "sections 33A", "article 12", or "clause 5"',
  },
]

export const SEARCH_HELP_FILTERS_TEXT =
  'Search reads report text, not who spoke or when. To search by person or date, use the filters.'

export const SEARCH_WORD_FORMS_NOTE =
  'Words without quotes also match other forms and spellings, so housing finds house and labour finds labor.'

export const ADDED_SPELLINGS_NOTE_START = 'This search also looked for'

export const EXACT_WORD_LINK_LABEL = 'Search for the exact word'

export const EXACT_WORDS_LINK_LABEL = 'Search for the exact words'

export const ABSENT_WORDS_TITLE_START = 'No paragraph contains'

export const ABSENT_WORDS_OPENED_NOTE_START =
  'Showing reports instead because no paragraph contains'

export const SUGGESTED_SEARCH_LINK_LABEL = 'Search'

export const SUGGESTED_SEARCH_WITH_LINK_LABEL = 'Search with'

export const CONSTITUENCY_HINT_TEXT = 'Boundaries change between elections.'

export const NON_PLACE_CONSTITUENCIES = new Set([
  'Acting',
  'Nominated',
  'Nominated Member',
  'Non-Constituency Member',
  'ex-officio',
])

export const SEAT_TYPE_NAMES = new Set([
  'Nominated Member',
  'Non-Constituency Member',
])

export const FIELD_HINT_CLOSE_DELAY_MS = 150

export const SNIPPET_MARK_START = '<mark>'

export const SNIPPET_MARK_END = '</mark>'

export const SPEECH_MATCHES_HEADING = 'Paragraph matches'

export const SPEECHES_HEADING = 'Paragraphs'

export const REPORT_MATCHES_HEADING = 'Report matches'

export const REPORTS_HEADING = 'Reports'

export const REPORT_SINGULAR_NOUN = 'report'

export const REPORTS_PLURAL_NOUN = 'reports'

export const REPORTS_EMPTY_TITLE = 'No reports'

export const REPORT_MATCHES_EMPTY_SENTENCE =
  "Report matches checks each report's full text."

export const REPORT_MATCHES_LINK_LABEL = 'Search whole reports'

export const REPORT_MATCHES_SINGULAR_NOUN = 'report match'

export const REPORT_MATCHES_PLURAL_NOUN = 'report matches'

export const REPORT_MATCHES_OPENED_NOTE =
  'Showing reports instead because no single paragraph matched all your words.'

export const REPORT_MATCHES_EMPTY_TITLE = 'No report matches'

export const REPORT_MATCHES_EMPTY_WORDS_DESCRIPTION =
  'Try using fewer words. Common words like "the" are ignored.'

export const EMPTY_SPEECH_WORDS_DESCRIPTION =
  'Every word must appear in the same paragraph. Try using fewer words. Common words like "the" are ignored.'

export const EMPTY_SPEECH_OPERATOR_WORDS_DESCRIPTION =
  'Try using fewer words. Common words like "the" are ignored.'

export const EMPTY_OR_WORDS_DESCRIPTION = 'Common words like "the" are ignored.'

export const EMPTY_FILTERS_DESCRIPTION =
  'Try a wider date range or another Parliament.'

export const SPACED_WORDS_FIRST_SITTING = '2012-09-10'

export const JOINED_WORDS_NOTE =
  'In 149 reports from before 10 September 2012, some words are joined with no space, so a search can miss them.'

export const VISIBLE_SPEECH_MATCHES_PER_REPORT = 3

export const SPEECH_MATCHES_LIST_CLASS_NAME =
  'border-separator ml-1 space-y-4 border-l-2 pl-4'

export const NEXT_PAGE_SKELETON_ROW_COUNT = 3

export const SEARCH_WORDS_INPUT_ID = 'search-q'

export const CLEAR_FILTERS_LABEL = 'Clear filters'

export const SEARCH_TIMED_OUT_ERROR_CODE = 'search.timed_out'
export const SEARCH_BUSY_ERROR_CODE = 'search.busy'
export const SEARCH_RATE_LIMITED_ERROR_CODE = 'search.rate_limited'
export const SEARCH_RATE_LIMITED_TITLE = 'Search limit reached'
export const SEARCH_RATE_LIMITED_DESCRIPTION =
  'Devices on the same home or office network share this limit. Try again in a minute.'
export const SEARCH_EXCLUDED_WORDS_ONLY_ERROR_CODE =
  'search.excluded_words_only'
export const SEARCH_TOO_MANY_ALTERNATIVES_ERROR_CODE =
  'search.too_many_alternatives'
export const SEARCH_CONSTITUENCY_NOT_FOUND_ERROR_CODE =
  'search.constituency_not_found'
export const SEARCH_MINISTRY_NOT_FOUND_ERROR_CODE = 'search.ministry_not_found'

export const PERSON_NOT_FOUND_ERROR_CODE = 'person.not_found'

export const MINISTRY_NAME_FALLBACK = 'this ministry'

export const SEARCH_CONNECTOR_WITHOUT_OPERAND_ERROR_CODE =
  'search.connector_without_operand'
export const SEARCH_WILDCARD_ROOT_TOO_SHORT_ERROR_CODE =
  'search.wildcard_root_too_short'
export const SEARCH_TOO_MANY_DISTANCE_CHECKS_ERROR_CODE =
  'search.too_many_distance_checks'
export const SEARCH_WILDCARD_IN_NEGATED_PROXIMITY_ERROR_CODE =
  'search.wildcard_in_negated_proximity'

export const PROXY_ORIGINAL_STATUS_HEADER = 'x-do-orig-status'

export const NO_PERSON_ID = 0
