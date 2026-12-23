import { countHighlightableWords } from '@/lib/highlight'

const MIN_REPORT_MATCH_WORD_COUNT = 2

// NOTE: with one word, report search finds no more than paragraph search, apart from title-only reports
export function canOfferReportMatchesLink(
  words: string,
  hasConstituency: boolean
): boolean {
  return (
    !hasConstituency &&
    countHighlightableWords(words) >= MIN_REPORT_MATCH_WORD_COUNT
  )
}

interface EmptySpeechListSearch {
  words: string
  hasConstituency: boolean
  hasTab: boolean
  hasSort: boolean
  canSearchReports: boolean
  isSpeechListEmpty: boolean
  hasReportMatchRows: boolean
}

// NOTE: the same words rule as the link, so the page opens the list the link would have opened
export function canOpenReportMatchesForEmptySpeechList({
  words,
  hasConstituency,
  hasTab,
  hasSort,
  canSearchReports,
  isSpeechListEmpty,
  hasReportMatchRows,
}: EmptySpeechListSearch): boolean {
  return (
    !hasTab &&
    !hasSort &&
    canSearchReports &&
    canOfferReportMatchesLink(words, hasConstituency) &&
    isSpeechListEmpty &&
    hasReportMatchRows
  )
}
