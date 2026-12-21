import type { SpeechData } from '@/api/reports/getReport'
import type { ReportLinkData } from '@/api/reports/getReportLinks'
import {
  FOOT_REFERS_TO_LABEL,
  REPORT_LINK_RELATION_LABELS,
} from '@/constants/reports/constants'
import { ReportLinkRelation, ReportType } from '@/constants/reports/enums'
import { formatSittingDate } from '@/lib/format'
import type { TranscriptSegment } from '@/lib/transcript'
import { parseTranscriptInline } from '@/lib/transcript'

export interface TranscriptLinkRange {
  start: number
  end: number
  reportSlug: string
}

export interface ReportLinkPlacement {
  rangesByOrdinal: Map<number, TranscriptLinkRange[]>
  linksBelowReport: ReportLinkData[]
}

export interface TranscriptPart {
  segments: TranscriptSegment[]
  reportSlug: string | null
}

interface MatchKey {
  text: string
  key: string
  textIndexes: number[]
}

interface CitationRange {
  ordinal: number
  range: TranscriptLinkRange
}

const QUESTION_REPORT_TYPES: ReportType[] = [
  ReportType.ORAL_ANSWER,
  ReportType.WRITTEN_ANSWER,
  ReportType.WRITTEN_ANSWER_NA,
]
const HEADER_LINK_RELATION_GROUPS: ReportLinkRelation[][] = [
  [ReportLinkRelation.CORRECTED_BY],
]
// NOTE: a group keeps the links endpoint's order, which puts each correction of a cited report right after that report, because the line "That report corrected by" names no report of its own
const QUESTION_HEADER_LINK_RELATION_GROUPS: ReportLinkRelation[][] = [
  [ReportLinkRelation.REFERS_TO, ReportLinkRelation.REFERS_TO_CORRECTED_BY],
  [ReportLinkRelation.CORRECTED_BY],
]

const MATCH_KEY_CHARACTER = /[\p{L}\p{N}]/u
const QUOTE_MARK = /["“”]/
const PRINTED_TITLE_EDGE = /[\s"“”,]/

// NOTE: the stored citation and the paragraph differ in markup, spacing, quote style, case and zero-width spaces, so both are compared on their letters and digits alone, folded to lower case where that keeps one character.
function buildMatchKey(text: string): MatchKey {
  const textIndexes: number[] = []
  let key = ''
  for (let index = 0; index < text.length; index++) {
    const character = text[index]
    if (MATCH_KEY_CHARACTER.test(character)) {
      const foldedCharacter = character.toLowerCase()
      key += foldedCharacter.length === 1 ? foldedCharacter : character
      textIndexes.push(index)
    }
  }
  return { text, key, textIndexes }
}

function getQuotedTitleKeys(printedCitation: string): string[] {
  return printedCitation
    .split(QUOTE_MARK)
    .filter((_, index) => index % 2 === 1)
    .map((quotedTitle) => buildMatchKey(quotedTitle).key)
    .filter((quotedTitleKey) => quotedTitleKey !== '')
}

function pickCitedTitleKey(
  printedCitation: string,
  citationKey: string,
  reportTitle: string
): string | null {
  const reportTitleKey = buildMatchKey(reportTitle).key
  if (reportTitleKey !== '' && citationKey.includes(reportTitleKey)) {
    return reportTitleKey
  }
  const quotedTitleKeys = getQuotedTitleKeys(printedCitation)
  return quotedTitleKeys.length === 1 ? quotedTitleKeys[0] : null
}

export function buildSpeechText(speech: SpeechData): string {
  return parseTranscriptInline(speech.transcript)
    .map((segment) => segment.text)
    .join('')
}

// NOTE: the key leaves out a title's opening or closing bracket and a closing question mark, so the link grows to the quote mark, comma or space that ends the printed title.
function extendToPrintedTitleEdges(
  text: string,
  start: number,
  end: number
): { start: number; end: number } {
  let extendedStart = start
  while (
    extendedStart > 0 &&
    !PRINTED_TITLE_EDGE.test(text[extendedStart - 1])
  ) {
    extendedStart--
  }
  let extendedEnd = end
  while (
    extendedEnd < text.length &&
    !PRINTED_TITLE_EDGE.test(text[extendedEnd])
  ) {
    extendedEnd++
  }
  return { start: extendedStart, end: extendedEnd }
}

function findCitationRange(
  link: ReportLinkData,
  speeches: SpeechData[],
  getSpeechKey: (speech: SpeechData) => MatchKey
): CitationRange | null {
  const citationKey = buildMatchKey(link.printed_citation).key
  const titleKey = pickCitedTitleKey(
    link.printed_citation,
    citationKey,
    link.title
  )
  if (titleKey === null) return null
  for (const speech of speeches) {
    const speechKey = getSpeechKey(speech)
    const citationStart = speechKey.key.indexOf(citationKey)
    if (citationStart === -1) continue
    const titleStart = speechKey.key.indexOf(titleKey, citationStart)
    return {
      ordinal: speech.ordinal,
      range: {
        ...extendToPrintedTitleEdges(
          speechKey.text,
          speechKey.textIndexes[titleStart],
          speechKey.textIndexes[titleStart + titleKey.length - 1] + 1
        ),
        reportSlug: link.report_slug,
      },
    }
  }
  return null
}

function isOverlappingRange(
  range: TranscriptLinkRange,
  otherRanges: TranscriptLinkRange[]
): boolean {
  return otherRanges.some(
    (otherRange) => range.start < otherRange.end && otherRange.start < range.end
  )
}

export function placeReportLinks(
  links: ReportLinkData[],
  speeches: SpeechData[],
  pageLinkedReportSlugs: string[]
): ReportLinkPlacement {
  const linkedReportSlugs = new Set<string>(pageLinkedReportSlugs)
  const rangesByOrdinal = new Map<number, TranscriptLinkRange[]>()
  const ordinalToSpeechKey = new Map<number, MatchKey>()

  function getSpeechKey(speech: SpeechData): MatchKey {
    const cachedKey = ordinalToSpeechKey.get(speech.ordinal)
    if (cachedKey !== undefined) return cachedKey
    const speechKey = buildMatchKey(buildSpeechText(speech))
    ordinalToSpeechKey.set(speech.ordinal, speechKey)
    return speechKey
  }

  const placeableLinks = links.filter(
    (link) => link.relation !== ReportLinkRelation.REFERS_TO_CORRECTED_BY
  )
  for (const link of placeableLinks) {
    if (linkedReportSlugs.has(link.report_slug)) continue
    if (link.relation === ReportLinkRelation.CONTINUES) continue
    const citationRange = findCitationRange(link, speeches, getSpeechKey)
    if (citationRange === null) continue
    const ordinalRanges = rangesByOrdinal.get(citationRange.ordinal) ?? []
    if (isOverlappingRange(citationRange.range, ordinalRanges)) continue
    rangesByOrdinal.set(
      citationRange.ordinal,
      [...ordinalRanges, citationRange.range].sort((a, b) => a.start - b.start)
    )
    linkedReportSlugs.add(link.report_slug)
  }

  const linksBelowReport: ReportLinkData[] = []
  for (const link of placeableLinks) {
    if (linkedReportSlugs.has(link.report_slug)) continue
    linksBelowReport.push(link)
    linkedReportSlugs.add(link.report_slug)
  }
  return { rangesByOrdinal, linksBelowReport }
}

function addTranscriptPiece(
  parts: TranscriptPart[],
  segment: TranscriptSegment,
  reportSlug: string | null
) {
  const lastPart = parts[parts.length - 1]
  if (lastPart !== undefined && lastPart.reportSlug === reportSlug) {
    lastPart.segments.push(segment)
    return
  }
  parts.push({ segments: [segment], reportSlug })
}

export function splitTranscriptByLinks(
  segments: TranscriptSegment[],
  ranges: TranscriptLinkRange[]
): TranscriptPart[] {
  const parts: TranscriptPart[] = []
  let segmentStart = 0
  for (const segment of segments) {
    const segmentEnd = segmentStart + segment.text.length
    let pieceStart = segmentStart
    for (const range of ranges) {
      if (range.end <= pieceStart || range.start >= segmentEnd) continue
      if (range.start > pieceStart) {
        addTranscriptPiece(
          parts,
          {
            kind: segment.kind,
            text: segment.text.slice(
              pieceStart - segmentStart,
              range.start - segmentStart
            ),
          },
          null
        )
        pieceStart = range.start
      }
      const pieceEnd = Math.min(range.end, segmentEnd)
      addTranscriptPiece(
        parts,
        {
          kind: segment.kind,
          text: segment.text.slice(
            pieceStart - segmentStart,
            pieceEnd - segmentStart
          ),
        },
        range.reportSlug
      )
      pieceStart = pieceEnd
    }
    if (pieceStart < segmentEnd) {
      addTranscriptPiece(
        parts,
        {
          kind: segment.kind,
          text: segment.text.slice(pieceStart - segmentStart),
        },
        null
      )
    }
    segmentStart = segmentEnd
  }
  return parts
}

// NOTE: a question lists what it refers to in its header, so at the foot of the page that relation is some other report's
export function formatReportLinkLabel(link: ReportLinkData): string {
  if (link.relation === ReportLinkRelation.REFERS_TO)
    return FOOT_REFERS_TO_LABEL
  const label = REPORT_LINK_RELATION_LABELS[link.relation]
  if (link.relation !== ReportLinkRelation.CONTINUES) return label
  return `${label} ${formatSittingDate(link.sitting_date)}`
}

function isQuestionReportType(reportType: ReportType): boolean {
  return QUESTION_REPORT_TYPES.includes(reportType)
}

export function getReportHeaderLinks(
  links: ReportLinkData[],
  reportType: ReportType
): ReportLinkData[] {
  const headerRelationGroups = isQuestionReportType(reportType)
    ? QUESTION_HEADER_LINK_RELATION_GROUPS
    : HEADER_LINK_RELATION_GROUPS
  return headerRelationGroups.flatMap((relationGroup) =>
    links.filter((link) => relationGroup.includes(link.relation))
  )
}
