import type { SpeechData } from '@/api/reports/getReport'
import type { ReportLinkData } from '@/api/reports/getReportLinks'
import { REPORT_LINK_RELATION_LABELS } from '@/constants/reports/constants'
import { ReportLinkRelation } from '@/constants/reports/enums'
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
  key: string
  textIndexes: number[]
}

interface CitationRange {
  ordinal: number
  range: TranscriptLinkRange
}

const MATCH_KEY_CHARACTER = /[\p{L}\p{N}]/u
const QUOTE_MARK = /["“”]/

// NOTE: the stored citation and the paragraph differ in markup, spacing, quote style and zero-width spaces, so both are compared on their letters and digits alone.
function buildMatchKey(text: string): MatchKey {
  const textIndexes: number[] = []
  let key = ''
  for (let index = 0; index < text.length; index++) {
    if (MATCH_KEY_CHARACTER.test(text[index])) {
      key += text[index]
      textIndexes.push(index)
    }
  }
  return { key, textIndexes }
}

function buildFoldedKey(text: string): string {
  return buildMatchKey(text).key.toLowerCase()
}

function getQuotedTitles(printedCitation: string): string[] {
  return printedCitation
    .split(QUOTE_MARK)
    .filter((part, index) => index % 2 === 1 && buildFoldedKey(part) !== '')
}

function pickCitedTitle(
  printedCitation: string,
  reportTitle: string
): string | null {
  const quotedTitles = getQuotedTitles(printedCitation)
  const reportTitleKey = buildFoldedKey(reportTitle)
  const matchingTitle = quotedTitles.find(
    (quotedTitle) => buildFoldedKey(quotedTitle) === reportTitleKey
  )
  if (matchingTitle !== undefined) return matchingTitle
  return quotedTitles.length === 1 ? quotedTitles[0] : null
}

function buildSpeechText(speech: SpeechData): string {
  return parseTranscriptInline(speech.transcript)
    .map((segment) => segment.text)
    .join('')
}

function findCitationRange(
  link: ReportLinkData,
  speeches: SpeechData[],
  getSpeechKey: (speech: SpeechData) => MatchKey
): CitationRange | null {
  const citedTitle = pickCitedTitle(link.printed_citation, link.title)
  if (citedTitle === null) return null
  const citationKey = buildMatchKey(link.printed_citation).key
  const titleKey = buildMatchKey(citedTitle).key
  for (const speech of speeches) {
    const speechKey = getSpeechKey(speech)
    const citationStart = speechKey.key.indexOf(citationKey)
    if (citationStart === -1) continue
    const titleStart = speechKey.key.indexOf(titleKey, citationStart)
    return {
      ordinal: speech.ordinal,
      range: {
        start: speechKey.textIndexes[titleStart],
        end: speechKey.textIndexes[titleStart + titleKey.length - 1] + 1,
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

  for (const link of links) {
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
  for (const link of links) {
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

export function formatReportLinkLabel(link: ReportLinkData): string {
  const label = REPORT_LINK_RELATION_LABELS[link.relation]
  if (link.relation !== ReportLinkRelation.CONTINUES) return label
  return `${label} ${formatSittingDate(link.sitting_date)}`
}
