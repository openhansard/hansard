import { SearchSort } from '@/constants/search/enums'

export const SEARCH_SORT_DROPDOWN_OPTIONS = [
  { value: SearchSort.RELEVANCE, label: 'Relevance' },
  { value: SearchSort.DATE, label: 'Newest first' },
  { value: SearchSort.OLDEST, label: 'Oldest first' },
]

export const SEARCH_FORM_ID = 'search-form'

export const SEARCH_WORDS_MAX_LENGTH = 256

export const SEARCH_MAX_ALTERNATIVE_COMBINATIONS = 16

export const SEARCH_MIN_WILDCARD_ROOT_LETTER_COUNT = 3

export const SEARCH_MAX_CHECKED_DISTANCE_WORD_COUNT = 25

export const FIRST_SITTING_DATE = '1955-04-22'

export const SEARCH_DATE_OUT_OF_RANGE_ERROR =
  'Use a date from 22 April 1955 to today.'

export const SEARCH_WORDS_TOO_LONG_ERROR = `Use ${SEARCH_WORDS_MAX_LENGTH} characters or fewer.`

export const SEARCH_WORDS_TOO_LONG_NOTICE = `Search words are limited to ${SEARCH_WORDS_MAX_LENGTH} characters. Shorten them and search again.`

export const SEARCH_HELP_EXAMPLES = [
  { query: 'hawker rent', meaning: 'Both words in the same paragraph' },
  { query: 'hawker AND rent', meaning: 'Both words in the same paragraph' },
  { query: '"carbon tax"', meaning: 'This exact phrase' },
  {
    query: 'hawker rent OR lease',
    meaning: 'Hawker with either rent or lease',
  },
  { query: 'hawker NOT Covid', meaning: 'Leaves out paragraphs with Covid' },
  { query: 'hawker -Covid', meaning: 'Leaves out paragraphs with Covid' },
  {
    query: 'vaping (sale OR import)',
    meaning: 'Vaping with either sale or import',
  },
  { query: 's 33B', meaning: 'Finds "section 33B"' },
  {
    query: 'hawker rent or lease',
    meaning: 'Hawker with both rent and lease',
  },
]

export const SEARCH_HELP_LEGAL_SHORTHAND_LABEL = 'Westlaw and Lexis shorthand'

export const SEARCH_HELP_LEGAL_SHORTHAND_EXAMPLES = [
  {
    queries: ['hawker rent'],
    meaning: 'ASTRA_COPY_PENDING: a space means AND',
  },
  {
    queries: [
      'law /3 order',
      'law w/3 order',
      'law near/3 order',
      'law NEAR/3 order',
    ],
    meaning: 'ASTRA_COPY_PENDING: up to 3 words between, either order',
  },
  {
    queries: ['law +3 order', 'law pre/3 order', 'law onear/3 order'],
    meaning: 'ASTRA_COPY_PENDING: up to 3 words between, law first',
  },
  {
    queries: ['law NEAR order'],
    meaning: 'ASTRA_COPY_PENDING: within 10 words, either order',
  },
  {
    queries: ['hawker /s rent', 'hawker w/s rent'],
    meaning: `ASTRA_COPY_PENDING: within ${SEARCH_MAX_CHECKED_DISTANCE_WORD_COUNT} words, either order`,
  },
  {
    queries: ['hawker +s rent', 'hawker pre/s rent'],
    meaning: `ASTRA_COPY_PENDING: within ${SEARCH_MAX_CHECKED_DISTANCE_WORD_COUNT} words, hawker first`,
  },
  {
    queries: [
      'hawker & rent',
      'hawker /p rent',
      'hawker w/p rent',
      'hawker +p rent',
      'hawker pre/p rent',
    ],
    meaning:
      'ASTRA_COPY_PENDING: same paragraph, and +p and pre/p do not check order',
  },
  {
    queries: ['law /50 order'],
    meaning: `ASTRA_COPY_PENDING: above ${SEARCH_MAX_CHECKED_DISTANCE_WORD_COUNT} words a connector reads as same paragraph`,
  },
  {
    queries: ['trust NOT w/5 charitable'],
    meaning:
      'ASTRA_COPY_PENDING: trust, with no charitable within 5 words of it',
  },
  {
    queries: ['tax % income /3 tax', 'tax NOT income /3 tax'],
    meaning:
      'ASTRA_COPY_PENDING: leaves out paragraphs where income is within 3 words of tax',
  },
  {
    queries: ['hawker AND NOT Covid', 'hawker BUT NOT Covid', 'hawker % Covid'],
    meaning: 'ASTRA_COPY_PENDING: leaves out paragraphs with Covid',
  },
  {
    queries: ['crim!', 'crim*'],
    meaning: `ASTRA_COPY_PENDING: any ending, after at least ${SEARCH_MIN_WILDCARD_ROOT_LETTER_COUNT} letters`,
  },
  {
    queries: ['Moham*d'],
    meaning: 'ASTRA_COPY_PENDING: any letters inside a word',
  },
  {
    queries: ['organi?ation'],
    meaning: 'ASTRA_COPY_PENDING: one letter',
  },
  {
    queries: ['#negligence'],
    meaning: 'ASTRA_COPY_PENDING: the exact form, as quotes give',
  },
  {
    queries: ['"crim!"'],
    meaning: 'ASTRA_COPY_PENDING: marks inside quotes are not expanded',
  },
  {
    queries: ['ss 33A', 'Art 12', 'cl 5'],
    meaning: 'Finds "sections 33A", "article 12" or "clause 5"',
  },
]

export const SEARCH_HELP_FILTERS_TEXT =
  'Search reads the text and titles of reports, not who spoke or when. To search by person or date, use the filters.'

export const SEARCH_WORD_FORMS_NOTE =
  'Words without quotes also match other forms, so housing finds house.'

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

export const SPEECH_MATCHES_HEADING = 'Speech matches'

export const SPEECHES_HEADING = 'Speeches'

export const TITLE_MATCHES_HEADING = 'Title matches'

export const REPORTS_HEADING = 'Reports'

export const EMPTY_SPEECH_WORDS_DESCRIPTION =
  'All search terms must appear in the same paragraph. Try using fewer words. Common words like "the" are ignored.'

export const EMPTY_TITLE_WORDS_DESCRIPTION =
  'All search terms must appear in the title. Try using fewer words. Common words like "the" are ignored.'

export const EMPTY_SPEECH_OPERATOR_WORDS_DESCRIPTION =
  'Try using fewer words. Common words like "the" are ignored.'

export const EMPTY_TITLE_OPERATOR_WORDS_DESCRIPTION =
  'Try using fewer words. Common words like "the" are ignored.'

export const EMPTY_FILTERS_DESCRIPTION =
  'Try a wider date range or another Parliament.'

export const VISIBLE_SPEECH_MATCHES_PER_REPORT = 3

export const SEARCH_WORDS_INPUT_ID = 'search-q'

export const CLEAR_FILTERS_LABEL = 'Clear filters'

export const SEARCH_TIMED_OUT_ERROR_CODE = 'search.timed_out'
export const SEARCH_BUSY_ERROR_CODE = 'search.busy'
export const SEARCH_EXCLUDED_WORDS_ONLY_ERROR_CODE =
  'search.excluded_words_only'
export const SEARCH_TOO_MANY_ALTERNATIVES_ERROR_CODE =
  'search.too_many_alternatives'
export const SEARCH_CONSTITUENCY_NOT_FOUND_ERROR_CODE =
  'search.constituency_not_found'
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
