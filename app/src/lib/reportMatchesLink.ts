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
