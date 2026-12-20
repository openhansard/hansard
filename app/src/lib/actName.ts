import type { ActSummaryData } from '@/api/acts/getAllActs'
import { splitQueryIntoWords } from '@/lib/utils'

const QUOTE_PATTERN = /["“”]/g
const PUNCTUATION_PATTERN = /[^\p{L}\p{N}]/gu
const TRAILING_YEAR_PATTERN = /\s+\d{4}$/
const WORD_SEPARATOR = ' '

function getMatchWord(word: string): string {
  return word.replace(PUNCTUATION_PATTERN, '').toLowerCase()
}

function getTitleMatchWords(title: string): string[] {
  return title
    .split(/\s+/)
    .map(getMatchWord)
    .filter((word) => word !== '')
}

function findWordRun(words: string[], run: string[]): number {
  for (let start = 0; start + run.length <= words.length; start++) {
    if (run.every((word, offset) => words[start + offset] === word)) {
      return start
    }
  }
  return -1
}

function getOtherWords(words: string[]): string {
  const otherWords = words.join(WORD_SEPARATOR)
  const quoteCount = otherWords.match(QUOTE_PATTERN)?.length ?? 0
  return quoteCount % 2 === 0
    ? otherWords
    : otherWords.replace(QUOTE_PATTERN, '').trim()
}

const BILL_WORD = 'bill'
const AMENDMENT_WORD = 'amendment'
const NUMBER_WORD = 'no'
const DIGITS_PATTERN = /^\d+$/
const TRAILING_ACT_PATTERN = /\s+Act$/
const TRAILING_YEAR_CAPTURE = /\s+(\d{4})$/

interface TitleRun {
  start: number
  length: number
}
interface ActTitleRun extends TitleRun {
  isBill: boolean
}
interface ReducedWords {
  words: string[]
  originalIndexes: number[]
}

// "(Amendment)" and "(Amendment No. 2)" before "Bill" name the Bill of a
// change to an Act, so a Bill's name is matched with them left out
function getAmendmentLength(words: string[], start: number): number {
  if (words[start] !== AMENDMENT_WORD) return 0
  let end = start + 1
  if (words[end] === NUMBER_WORD && DIGITS_PATTERN.test(words[end + 1] ?? '')) {
    end += 2
  }
  return words[end] === BILL_WORD ? end - start : 0
}

function dropAmendmentWords(words: string[]): ReducedWords {
  const reduced: ReducedWords = { words: [], originalIndexes: [] }
  for (let index = 0; index < words.length; index++) {
    const amendmentLength = getAmendmentLength(words, index)
    if (amendmentLength > 0) {
      index += amendmentLength - 1
      continue
    }
    reduced.words.push(words[index])
    reduced.originalIndexes.push(index)
  }
  return reduced
}

function findBillTitleRun(
  reduced: ReducedWords,
  act: ActSummaryData
): TitleRun | undefined {
  const withoutYear = act.title.replace(TRAILING_YEAR_PATTERN, '')
  const year = act.title.match(TRAILING_YEAR_CAPTURE)?.[1]
  const billName = `${withoutYear.replace(TRAILING_ACT_PATTERN, '')} Bill`
  const titles =
    year === undefined ? [billName] : [`${billName} ${year}`, billName]
  for (const title of titles) {
    const run = getTitleMatchWords(title)
    const start = findWordRun(reduced.words, run)
    if (start !== -1) {
      const originalStart = reduced.originalIndexes[start]
      const originalEnd = reduced.originalIndexes[start + run.length - 1] + 1
      return { start: originalStart, length: originalEnd - originalStart }
    }
  }
  return undefined
}

function findActTitleRun(
  words: string[],
  reduced: ReducedWords,
  act: ActSummaryData
): ActTitleRun | undefined {
  const runs: ActTitleRun[] = []
  const titles = [act.title, act.title.replace(TRAILING_YEAR_PATTERN, '')]
  for (const title of titles) {
    const run = getTitleMatchWords(title)
    const start = findWordRun(words, run)
    if (start !== -1) {
      runs.push({ start, length: run.length, isBill: false })
      break
    }
  }
  const billRun = findBillTitleRun(reduced, act)
  if (billRun !== undefined) runs.push({ ...billRun, isBill: true })
  return runs.sort((first, second) => second.length - first.length)[0]
}

export function getNamedAct(
  query: string,
  acts: ActSummaryData[]
):
  | {
      act: ActSummaryData
      typedName: string
      otherWords: string
      isBill: boolean
    }
  | undefined {
  const typedWords = splitQueryIntoWords(query)
  const matchWords = typedWords.map(getMatchWord)
  const reduced = dropAmendmentWords(matchWords)
  // Only an Act in force is named. An old Act often shares its name, year
  // aside, with the Act that replaced it, as the Criminal Procedure Code does,
  // and the tie would leave the Act in force unnamed
  const matches = acts
    .filter((act) => act.repeal_status === null)
    .flatMap((act) => {
      const run = findActTitleRun(matchWords, reduced, act)
      return run === undefined ? [] : [{ act, ...run }]
    })
    .sort((first, second) => second.length - first.length)
  const [longestMatch] = matches
  if (longestMatch === undefined) return undefined
  // Two Acts that share the matched name, such as Supply Act 2025 and 2026,
  // are not told apart unless a typed year makes one title longer
  const isTied = matches.some(
    (match) =>
      match.act !== longestMatch.act &&
      match.start === longestMatch.start &&
      match.length === longestMatch.length
  )
  if (isTied) return undefined
  const { act, start, length, isBill } = longestMatch
  return {
    act,
    isBill,
    typedName: typedWords
      .slice(start, start + length)
      .join(WORD_SEPARATOR)
      .replace(QUOTE_PATTERN, ''),
    otherWords: getOtherWords([
      ...typedWords.slice(0, start),
      ...typedWords.slice(start + length),
    ]),
  }
}
