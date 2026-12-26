import {
  FIRST_SITTING_DATE,
  SEARCH_DATE_OUT_OF_RANGE_ERROR,
  SEARCH_MAX_CHECKED_DISTANCE_WORD_COUNT,
  SEARCH_MIN_WILDCARD_ROOT_LETTER_COUNT,
  SPACED_WORDS_FIRST_SITTING,
} from '@/constants/search/constants'
import { QUOTE, splitQueryIntoWords, YEAR_PATTERN } from '@/lib/utils'

const SEARCH_TOKEN_PATTERN = /(-?)"([^"]*)"?|[^\s"]+/g
const CURLY_QUOTES = /[“”]/g
const WORD_CHARACTER = /[\p{L}\p{N}]/u
const WORD_EDGE = /^[^\p{L}\p{N}]+|[^\p{L}\p{N}]+$/gu
const LETTER = /\p{L}/gu
const LOWERCASE_LETTER = /\p{Ll}/u
const WHITESPACE = /\s/
const QUOTE_CHARACTERS = /["“”]/
const EXCLUDED_PREFIX = '-'
const OR_OPERATOR = 'OR'
const NOT_OPERATOR = 'NOT'
const AND_OPERATOR = 'AND'
const BUT_OPERATOR = 'BUT'
const NEAR_OPERATOR = 'NEAR'
const OPERATOR_WORDS = new Set([
  OR_OPERATOR,
  AND_OPERATOR,
  NOT_OPERATOR,
  BUT_OPERATOR,
  NEAR_OPERATOR,
])
const EXCLUDING_SYMBOL = '%'
const SAME_PARAGRAPH_SCOPE = 'p'
const SENTENCE_SCOPE = 's'
// Port of _CONNECTOR in api/utils/search_query.py, with the scope captured. Keep the two in step.
const CONNECTOR = /^(?:(?:w|near)?\/|(?:pre|onear)\/|\+)(\d+|[ps])$|^&$/i
const WILDCARD_WORD = /^([\p{L}\p{N}]+)([!*?](?:[\p{L}\p{N}]|[-'’!*?])*)$/u
const LEADING_WORD_EDGE = /^[^\p{L}\p{N}]+/u
const PUNCTUATION_AFTER_WORD = /[^\p{L}\p{N}!*]+$/u
const EXACT_WORD_MARK = /(?<![^\s(-])#([^\s"()]+)/g
// Port of _A_STAR_NAME in api/utils/search_query.py. Keep the two in step.
const A_STAR_NAME =
  /(?<![^\s(-])([^\p{L}\p{N}\s"()#/-]*[aA]\*\p{L}[^\s"()/]*?)(?:['’]s)?(?=[\s"()]|$)/gu
const EXACT_WORD_MARK_AT_START = /^#[^\s"()]+/
const OR_WORD = 'or'
const EXACT_WORD_MARK_PREFIX = '#'
const OPENING_BRACKET = '('
const CLOSING_BRACKET = ')'
const MIN_TITLE_WORD_LETTER_COUNT = 7
const PROVISION_CITATION =
  /(?<![^\s"(])(ss?|art|cl)\.?\s+(\d{1,3}\p{L}{0,3})(?![\p{L}\p{N}])/giu
const PLURAL_SECTION_ABBREVIATION = 'ss'
const ARTICLE_ABBREVIATION = 'art'
const CLAUSE_ABBREVIATION = 'cl'
const SECTION_WORD = 'section'
const PLURAL_SECTION_WORD = 'sections'
const ARTICLE_WORD = 'article'
const CLAUSE_WORD = 'clause'
const BUDGET_WORD = 'budget'
const FIRST_SITTING_YEAR = Number(FIRST_SITTING_DATE.slice(0, 4))
const MONTH_NAMES = new Set([
  'january',
  'february',
  'march',
  'april',
  'may',
  'june',
  'july',
  'august',
  'september',
  'october',
  'november',
  'december',
])

export interface SearchQueryTerm {
  words: string[]
  isQuoted: boolean
  isExcluded: boolean
  isWildcard: boolean
}

function getWords(text: string): string[] {
  return text
    .split(/\s+/)
    .map((word) => word.replace(WORD_EDGE, ''))
    .filter((word) => word !== '')
}

function getProvisionWord(abbreviation: string): string {
  switch (abbreviation.toLowerCase()) {
    case PLURAL_SECTION_ABBREVIATION:
      return PLURAL_SECTION_WORD
    case ARTICLE_ABBREVIATION:
      return ARTICLE_WORD
    case CLAUSE_ABBREVIATION:
      return CLAUSE_WORD
    default:
      return SECTION_WORD
  }
}

function isInsideQuotes(text: string, position: number): boolean {
  return (text.slice(0, position).split(QUOTE).length - 1) % 2 === 1
}

function getQueryToParse(query: string): string {
  const straightQuotedQuery = query.replace(CURLY_QUOTES, QUOTE)
  const exactWordQuery = straightQuotedQuery.replace(
    EXACT_WORD_MARK,
    (exactWordMark: string, word: string, position: number) =>
      isInsideQuotes(straightQuotedQuery, position)
        ? exactWordMark
        : `${QUOTE}${word}${QUOTE}`
  )
  const exactNameQuery = exactWordQuery.replace(
    A_STAR_NAME,
    (typedName: string, name: string, position: number) =>
      isInsideQuotes(exactWordQuery, position)
        ? typedName
        : `${QUOTE}${name}${QUOTE}`
  )
  return exactNameQuery.replace(
    PROVISION_CITATION,
    (_citation, abbreviation: string, number: string, position: number) => {
      const spelledOutCitation = `${getProvisionWord(abbreviation)} ${number}`
      return isInsideQuotes(exactNameQuery, position)
        ? spelledOutCitation
        : `${QUOTE}${spelledOutCitation}${QUOTE}`
    }
  )
}

function isQueryATitleInCapitals(query: string): boolean {
  return (
    !LOWERCASE_LETTER.test(query) &&
    getWords(query).some(
      (word) => (word.match(LETTER) ?? []).length >= MIN_TITLE_WORD_LETTER_COUNT
    )
  )
}

function isClosingBracket(token: string): boolean {
  return (
    token.endsWith(CLOSING_BRACKET) &&
    token.split(OPENING_BRACKET).length < token.split(CLOSING_BRACKET).length
  )
}

function isAtWordStart(text: string, position: number): boolean {
  return position === 0 || WHITESPACE.test(text[position - 1])
}

// Port of _get_wildcard_word_match in api/utils/search_query.py. Keep the two in step.
function getWildcardWordMatch(bareToken: string): RegExpMatchArray | null {
  return bareToken
    .replace(LEADING_WORD_EDGE, '')
    .replace(PUNCTUATION_AFTER_WORD, '')
    .match(WILDCARD_WORD)
}

// Port of _get_connector in api/utils/search_query.py, for whether the connector checks distance. Keep the two in step.
function isDistanceCheckedConnector(token: string): boolean {
  const scope = token.match(CONNECTOR)?.[1]
  if (scope === undefined) return false
  if (scope.toLowerCase() === SAME_PARAGRAPH_SCOPE) return false
  if (scope.toLowerCase() === SENTENCE_SCOPE) return true
  return Number(scope) <= SEARCH_MAX_CHECKED_DISTANCE_WORD_COUNT
}

// Port of the term reading in api/utils/search_query.py (_SearchQueryParser and _get_operand_terms). Keep the two in step.
export function getSearchQueryTerms(query: string): SearchQueryTerm[] {
  const isOperatorWordRead = !isQueryATitleInCapitals(query)
  const queryToParse = getQueryToParse(query)
  const terms: SearchQueryTerm[] = []
  let isBracketOpen = false
  let isBracketExcluded = false
  let isExclusionPending = false
  let isConnectorPending = false
  let isOrPending = false
  let isLastTermAfterConnector = false
  let isNegatedChainOpen = false
  let isBracketInNegatedChain = false
  let isNegatedChainOpenOutsideBracket = false

  function addTerm(
    words: string[],
    isQuoted: boolean,
    isExcluded: boolean,
    isWildcard: boolean
  ) {
    if (words.length === 0) return
    const isJoinedToChain = isConnectorPending || isOrPending
    isNegatedChainOpen = isNegatedChainOpen && isJoinedToChain
    const isInNegatedChain =
      isNegatedChainOpen || (isBracketOpen && isBracketInNegatedChain)
    const isTermExcluded = isExcluded !== isExclusionPending
    terms.push({
      words,
      isQuoted,
      isExcluded:
        isInNegatedChain ||
        (isBracketOpen && isBracketExcluded ? !isTermExcluded : isTermExcluded),
      isWildcard,
    })
    isExclusionPending = false
    isLastTermAfterConnector = isConnectorPending
    isConnectorPending = false
    isOrPending = false
  }

  function readConnector(isDistanceChecked: boolean) {
    if (isExclusionPending && !isDistanceChecked) return
    const isLastTermLeftOut = terms[terms.length - 1]?.isExcluded === true
    if (!isExclusionPending && isLastTermLeftOut && !isLastTermAfterConnector) {
      isNegatedChainOpen = true
    }
    isConnectorPending = true
  }

  function readBareToken(bareToken: string, isExcluded: boolean) {
    if (isOperatorWordRead && OPERATOR_WORDS.has(bareToken)) {
      if (isExcluded) return
      if (bareToken === NOT_OPERATOR) isExclusionPending = !isExclusionPending
      if (bareToken === OR_OPERATOR) isOrPending = true
      if (bareToken === NEAR_OPERATOR) readConnector(true)
      return
    }
    if (bareToken === EXCLUDING_SYMBOL) {
      isExclusionPending = !isExclusionPending
      return
    }
    if (CONNECTOR.test(bareToken)) {
      readConnector(isDistanceCheckedConnector(bareToken))
      return
    }
    const wildcardWord = getWildcardWordMatch(bareToken)
    if (
      wildcardWord !== null &&
      wildcardWord[1].length >= SEARCH_MIN_WILDCARD_ROOT_LETTER_COUNT
    ) {
      addTerm([wildcardWord[0]], false, isExcluded, true)
      return
    }
    const words = getWords(bareToken)
    if (words[0]?.toLowerCase() === OR_WORD) {
      isOrPending = true
      return
    }
    addTerm(words, false, isExcluded, false)
  }

  function readUnquotedToken(token: string, isTokenAtWordStart: boolean) {
    // A hyphen alone is punctuation; only a hyphen attached to the next word excludes it
    const isExcluded =
      token.startsWith(EXCLUDED_PREFIX) && token !== EXCLUDED_PREFIX
    const bareToken = token.startsWith(EXCLUDED_PREFIX) ? token.slice(1) : token
    if (
      isTokenAtWordStart &&
      !isBracketOpen &&
      bareToken.startsWith(OPENING_BRACKET)
    ) {
      isBracketOpen = true
      isBracketExcluded = isExcluded !== isExclusionPending
      isExclusionPending = false
      isBracketInNegatedChain = isNegatedChainOpen && isConnectorPending
      isNegatedChainOpenOutsideBracket = isNegatedChainOpen
      isNegatedChainOpen = false
      readUnquotedToken(bareToken.slice(OPENING_BRACKET.length), false)
      return
    }
    if (!isBracketOpen || !isClosingBracket(bareToken)) {
      readBareToken(bareToken, isExcluded)
      return
    }
    readBareToken(bareToken.slice(0, -CLOSING_BRACKET.length), isExcluded)
    isBracketOpen = false
    isNegatedChainOpen = isNegatedChainOpenOutsideBracket
    isBracketInNegatedChain = false
  }

  for (const match of queryToParse.matchAll(SEARCH_TOKEN_PATTERN)) {
    const [token, excludedPrefix, quotedText] = match
    if (quotedText !== undefined) {
      addTerm(
        getWords(quotedText),
        true,
        excludedPrefix === EXCLUDED_PREFIX,
        false
      )
    } else {
      readUnquotedToken(token, isAtWordStart(queryToParse, match.index))
    }
  }
  return terms
}

// Replaces whole words that are searched as typed, so a quoted, wildcard, left-out or # word stays
export function replaceUnquotedWords(
  query: string,
  lowercaseWordToReplacement: Map<string, string>
): string {
  return query
    .replace(CURLY_QUOTES, QUOTE)
    .replace(
      SEARCH_TOKEN_PATTERN,
      (token: string, _excludedPrefix, quotedText: string | undefined) => {
        if (
          quotedText !== undefined ||
          token.startsWith(EXCLUDED_PREFIX) ||
          token.startsWith(EXACT_WORD_MARK_PREFIX) ||
          getWildcardWordMatch(token) !== null
        ) {
          return token
        }
        const word = token.replace(WORD_EDGE, '')
        const replacement = lowercaseWordToReplacement.get(word.toLowerCase())
        return replacement === undefined
          ? token
          : token.replace(word, replacement)
      }
    )
}

// Port of is_query_only_excluded_words in api/utils/search_query.py. Keep the two in step.
export function isQueryOnlyExcludedWords(query: string): boolean {
  const terms = getSearchQueryTerms(query)
  return terms.length > 0 && terms.every((term) => term.isExcluded)
}

export function getSingleUnquotedWord(query: string): string | undefined {
  if (
    WHITESPACE.test(query) ||
    QUOTE_CHARACTERS.test(query) ||
    query.startsWith(EXCLUDED_PREFIX) ||
    query.startsWith(EXACT_WORD_MARK_PREFIX) ||
    query.toLowerCase() === OR_WORD ||
    !WORD_CHARACTER.test(query) ||
    getWildcardWordMatch(query) !== null
  ) {
    return undefined
  }
  return query
}

function isSittingYear(word: string, currentYear: number): boolean {
  if (!YEAR_PATTERN.test(word)) return false
  const year = Number(word)
  return year >= FIRST_SITTING_YEAR && year <= currentYear
}

export function hasSearchOperatorWord(query: string): boolean {
  const isOperatorWordRead = !isQueryATitleInCapitals(query)
  return query
    .split(/\s+/)
    .some(
      (word) =>
        word.startsWith(EXCLUDED_PREFIX) ||
        word === EXCLUDING_SYMBOL ||
        CONNECTOR.test(word) ||
        getWildcardWordMatch(word) !== null ||
        EXACT_WORD_MARK_AT_START.test(word) ||
        (isOperatorWordRead &&
          (word === OR_OPERATOR ||
            word === NOT_OPERATOR ||
            word === NEAR_OPERATOR))
    )
}

export function hasSearchOperator(query: string): boolean {
  return QUOTE_CHARACTERS.test(query) || hasSearchOperatorWord(query)
}

// NOTE: true only when OR joins every word, because a word outside the OR is still required
export function hasOnlyOrOperator(query: string): boolean {
  const words = query.trim().split(/\s+/)
  const alternatives = words.filter((_, index) => index % 2 === 0)
  const joiners = words.filter((_, index) => index % 2 === 1)
  return (
    joiners.length > 0 &&
    joiners.length === alternatives.length - 1 &&
    joiners.every((word) => word === OR_OPERATOR) &&
    !isQueryATitleInCapitals(query) &&
    !hasSearchOperator(alternatives.join(' '))
  )
}

export function hasPlainWordOutsideQuotes(query: string): boolean {
  return getSearchQueryTerms(query).some(
    (term) => !term.isQuoted && !term.isExcluded && !term.isWildcard
  )
}

// NOTE: a report needs more than half of the plain words, but every word in quotes, joined by AND or beside an operator
export function hasRequiredWord(query: string): boolean {
  return (
    hasSearchOperator(query) ||
    (!isQueryATitleInCapitals(query) &&
      query.split(/\s+/).includes(AND_OPERATOR))
  )
}

export function getTrailingYear(
  query: string,
  currentYear: number
): { otherWords: string; year: string } | undefined {
  const words = splitQueryIntoWords(query)
  if (words.length < 2 || hasSearchOperator(query)) return undefined
  const otherWords = words.slice(0, -1)
  const year = words[words.length - 1]
  const wordBeforeYear = otherWords[otherWords.length - 1]
  if (
    !isSittingYear(year, currentYear) ||
    MONTH_NAMES.has(wordBeforeYear.toLowerCase()) ||
    otherWords.some((word) => isSittingYear(word, currentYear))
  ) {
    return undefined
  }
  return { otherWords: otherWords.join(' '), year }
}

export function getNamedBudgetYear(query: string): number | undefined {
  const words = splitQueryIntoWords(query)
  if (words.length !== 2 || hasSearchOperator(query)) return undefined
  const year = words.find((word) => YEAR_PATTERN.test(word))
  const otherWord = words.find((word) => word !== year)
  if (year === undefined || otherWord?.toLowerCase() !== BUDGET_WORD) {
    return undefined
  }
  return Number(year)
}

// NOTE: the chosen dates and the chosen Parliament narrow the search together, so either one ending before the cutoff keeps the whole search before it
export function isSearchBeforeSpacedWords(
  dateTo: string | undefined,
  parliamentLastSittingDate: string | undefined
): boolean {
  return [dateTo, parliamentLastSittingDate].some(
    (date) => date !== undefined && date < SPACED_WORDS_FIRST_SITTING
  )
}

export function getSearchDateError(
  date: string,
  today: string
): string | undefined {
  if (date === '') return undefined
  return date < FIRST_SITTING_DATE || date > today
    ? SEARCH_DATE_OUT_OF_RANGE_ERROR
    : undefined
}
