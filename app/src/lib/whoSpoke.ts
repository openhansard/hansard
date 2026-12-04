import type { GetReportResponse, SpeechData } from '@/api/reports/getReport'
import { WHO_SPOKE_MIN_MEMBER_COUNT } from '@/constants/reports/constants'
import { ReportType, SpeechKind } from '@/constants/reports/enums'

export interface WhoSpokeEntry {
  ordinal: number
  anchor: string
  name: string
  printedBesideName: string
  isLinked: boolean
}

const OFFICE_LABEL_PREFIX = 'The '
const PRESIDING_LABEL_PATTERN =
  /^(?:The |Mr |Madam |Mdm )?(?:Deputy )?(?:Speaker|Chairman)(?: \(|$)/
const WRITTEN_ANSWER_TYPES: ReportType[] = [
  ReportType.WRITTEN_ANSWER,
  ReportType.WRITTEN_ANSWER_NA,
]

// NOTE: what the record printed beside the name: the constituency or seat in a name label's last bracket, such as Aljunied or Nominated Member, or the office that opens an office label, such as The Minister for Home Affairs. A bare name, such as Dr Goh Keng Swee, gets nothing.
export function getPrintedBesideName(speakerLabel: string): string {
  if (speakerLabel.startsWith(OFFICE_LABEL_PREFIX)) {
    const nameStart = speakerLabel.indexOf(' (')
    return nameStart === -1 ? speakerLabel : speakerLabel.slice(0, nameStart)
  }
  const bracketStart = speakerLabel.lastIndexOf(' (')
  if (bracketStart === -1 || !speakerLabel.endsWith(')')) return ''
  return speakerLabel.slice(bracketStart + 2, -1)
}

// NOTE: one entry per Member in the order they first spoke, each at that first paragraph. The presiding officer is left out, and a speaker the archive could not link to a person, such as An hon. Member, appears as printed.
export function getWhoSpokeEntries(speeches: SpeechData[]): WhoSpokeEntry[] {
  const entries: WhoSpokeEntry[] = []
  const seenKeys = new Set<string>()
  for (const speech of speeches) {
    if (speech.kind !== SpeechKind.SPEECH) continue
    const isLinked = speech.person_slug !== ''
    if (!isLinked && speech.speaker_label === '') continue
    if (PRESIDING_LABEL_PATTERN.test(speech.speaker_label)) continue
    const key = isLinked ? speech.person_slug : speech.speaker_label
    if (seenKeys.has(key)) continue
    seenKeys.add(key)
    entries.push({
      ordinal: speech.ordinal,
      anchor: speech.anchor,
      name: isLinked ? speech.person_name : speech.speaker_label,
      printedBesideName: getPrintedBesideName(speech.speaker_label),
      isLinked,
    })
  }
  return entries
}

// NOTE: three Members at any length, since two are most often an oral answer's asker and Minister, both on the first screen and the asker already in the header. Royce's ruling of 4 Dec 2026.
export function isWhoSpokeShown(
  report: GetReportResponse,
  entries: WhoSpokeEntry[]
): boolean {
  return (
    entries.length >= WHO_SPOKE_MIN_MEMBER_COUNT &&
    !WRITTEN_ANSWER_TYPES.includes(report.report_type)
  )
}
