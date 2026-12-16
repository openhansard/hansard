import { HIGHLIGHT_STOP_WORDS } from '@/constants/reports/constants'
import { getSearchQueryTerms } from '@/lib/searchQuery'
import { QUOTE } from '@/lib/utils'

const MIN_HIGHLIGHT_TERM_LENGTH = 2
const REGEX_SPECIAL_CHARACTERS = /[.*+?^${}()|[\]\\]/g
const WORD_CHARACTER = '[\\p{L}\\p{N}_]'
// The word edges of get_exact_form_pattern in api/utils/search_query.py: a hyphen joined to a letter is no edge, so "employment" is not marked in Re-employment.
const QUOTED_TEXT_START = '(?<![\\p{L}\\p{Nd}])(?<![\\p{L}\\p{Nd}]-)'
const QUOTED_TEXT_END = '(?![\\p{L}\\p{Nd}])(?!-[\\p{L}\\p{Nd}])'
const TRANSCRIPT_MARKUP = /(\*\*|_)/
const LETTER = /\p{L}/u

export interface HighlightSegment {
  text: string
  isMarked: boolean
}

function isHighlightableWord(word: string): boolean {
  return (
    word.length >= MIN_HIGHLIGHT_TERM_LENGTH &&
    !HIGHLIGHT_STOP_WORDS.has(word.toLowerCase())
  )
}

export function parseHighlightTerms(query: string): string[] {
  const terms = getSearchQueryTerms(query)
    .filter((term) => !term.isExcluded)
    .flatMap((term) => {
      return term.isQuoted
        ? [`${QUOTE}${term.words.join(' ')}${QUOTE}`]
        : term.words.filter(isHighlightableWord)
    })
  const seenTerms = new Set<string>()
  return terms.filter((term) => {
    // Quoted terms keep their capitals, because "IPOS" and "ipos" find different text.
    const comparedTerm = term.startsWith(QUOTE) ? term : term.toLowerCase()
    if (seenTerms.has(comparedTerm)) return false
    seenTerms.add(comparedTerm)
    return true
  })
}

export function countHighlightableWords(query: string): number {
  return new Set(
    getSearchQueryTerms(query)
      .filter((term) => !term.isExcluded)
      .flatMap((term) => term.words)
      .filter(isHighlightableWord)
      .map((word) => word.toLowerCase())
  ).size
}

function escapeText(text: string): string {
  return text.replace(REGEX_SPECIAL_CHARACTERS, '\\$&')
}

function joinEscapedAlternatives(words: string[]): string {
  return words.map(escapeText).join('|')
}

function buildEitherCaseCharacterPattern(character: string): string {
  const smallLetter = character.toLowerCase()
  const capitalLetter = character.toUpperCase()
  if (
    !LETTER.test(character) ||
    smallLetter === capitalLetter ||
    smallLetter.length !== character.length ||
    capitalLetter.length !== character.length
  ) {
    return escapeText(character)
  }
  return `[${smallLetter}${capitalLetter}]`
}

function buildEitherCasePattern(word: string): string {
  return [...word].map(buildEitherCaseCharacterPattern).join('')
}

// A quoted text comes from the stored transcript, and the page shows that transcript without its bold and italic markers.
function buildQuotedTextPattern(quotedText: string): string {
  return quotedText
    .split(TRANSCRIPT_MARKUP)
    .map((part, index) =>
      index % 2 === 1 ? `(?:${escapeText(part)})?` : escapeText(part)
    )
    .join('')
}

function sortLongestFirst(texts: string[]): string[] {
  return [...texts].sort((a, b) => b.length - a.length)
}

// Quoted texts are marked as printed, capitals included, and words in any case. A regular expression ignores case as a whole or not at all, so each letter of a word is spelled in both cases.
export function buildHighlightPattern(
  words: string[],
  quotedTexts: string[] = []
): RegExp | undefined {
  const alternatives: string[] = []
  if (quotedTexts.length > 0) {
    const texts = sortLongestFirst(quotedTexts).map(buildQuotedTextPattern)
    alternatives.push(
      `${QUOTED_TEXT_START}(?:${texts.join('|')})${QUOTED_TEXT_END}`
    )
  }
  if (words.length > 0) {
    alternatives.push(
      `(?<!${WORD_CHARACTER})(?:${words.map(buildEitherCasePattern).join('|')})(?!${WORD_CHARACTER})`
    )
  }
  if (alternatives.length === 0) return undefined
  return new RegExp(`(${alternatives.join('|')})`, 'u')
}

export function buildWordStartPattern(words: string[]): RegExp | undefined {
  if (words.length === 0) return undefined
  const alternatives = joinEscapedAlternatives(words)
  return new RegExp(
    `((?<!${WORD_CHARACTER})(?:${alternatives})${WORD_CHARACTER}*)`,
    'iu'
  )
}

export function splitByHighlight(
  text: string,
  pattern: RegExp | undefined
): HighlightSegment[] {
  if (pattern === undefined) return [{ text, isMarked: false }]
  return text
    .split(pattern)
    .map((part, index) => ({ text: part, isMarked: index % 2 === 1 }))
    .filter((segment) => segment.text !== '')
}

// Consecutive pieces of one transcript, split where its bold, italics and links begin and end, so a phrase that runs across two pieces is marked in both.
export function splitPiecesByHighlight(
  pieces: string[],
  pattern: RegExp | undefined
): HighlightSegment[][] {
  const segments = splitByHighlight(pieces.join(''), pattern)
  let pieceStart = 0
  return pieces.map((piece) => {
    const pieceEnd = pieceStart + piece.length
    const pieceSegments: HighlightSegment[] = []
    let segmentStart = 0
    for (const segment of segments) {
      const segmentEnd = segmentStart + segment.text.length
      const text = segment.text.slice(
        Math.max(pieceStart - segmentStart, 0),
        Math.max(pieceEnd - segmentStart, 0)
      )
      if (text !== '') pieceSegments.push({ text, isMarked: segment.isMarked })
      segmentStart = segmentEnd
    }
    pieceStart = pieceEnd
    return pieceSegments
  })
}
