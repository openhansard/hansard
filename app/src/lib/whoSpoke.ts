import type { GetReportResponse, SpeechData } from '@/api/reports/getReport'
import { WHO_SPOKE_MIN_MEMBER_COUNT } from '@/constants/reports/constants'
import { ReportType, SpeechKind } from '@/constants/reports/enums'

export interface WhoSpokeEntry {
  ordinal: number
  anchor: string
  speakerKey: string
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

function getSpeakerKey(speech: SpeechData): string {
  return speech.person_slug === '' ? speech.speaker_label : speech.person_slug
}

// A turn runs until another Member speaks, whatever the presiding officer says in between
function getFirstSpeechPerTurn(speeches: SpeechData[]): SpeechData[] {
  const firstSpeeches: SpeechData[] = []
  let previousKey = ''
  for (const speech of speeches) {
    if (speech.kind !== SpeechKind.SPEECH) continue
    const key = getSpeakerKey(speech)
    if (key === '' || PRESIDING_LABEL_PATTERN.test(speech.speaker_label))
      continue
    if (key === previousKey) continue
    previousKey = key
    firstSpeeches.push(speech)
  }
  return firstSpeeches
}

// NOTE: one entry per turn, in order, each at the turn's first paragraph, so a Member who speaks again is listed again, under the constituency or office the record printed at their first turn, since it prints it only once. Royce's ruling of 18 Dec 2026. Royce's ruling of 17 Dec 2026, replacing one entry per Member. The presiding officer is left out, and a speaker the archive could not link to a person, such as An hon. Member, appears as printed. Offices always show, but constituencies show only when every linked Member has one when first speaking, because the record prints an asker's question under a bare name and a list with one constituency reads as a fault. Royce's ruling of 5 Dec 2026.
export function getWhoSpokeEntries(speeches: SpeechData[]): WhoSpokeEntry[] {
  const turnSpeeches = getFirstSpeechPerTurn(speeches)
  const firstSpeechByKey = new Map<string, SpeechData>()
  for (const speech of turnSpeeches) {
    const key = getSpeakerKey(speech)
    if (!firstSpeechByKey.has(key)) firstSpeechByKey.set(key, speech)
  }
  const isConstituencyShown = [...firstSpeechByKey.values()].every(
    (speech) =>
      speech.person_slug === '' ||
      getPrintedBesideName(speech.speaker_label) !== ''
  )
  return turnSpeeches.map((speech) => {
    const isLinked = speech.person_slug !== ''
    const isOfficeLabel = speech.speaker_label.startsWith(OFFICE_LABEL_PREFIX)
    return {
      ordinal: speech.ordinal,
      anchor: speech.anchor,
      speakerKey: getSpeakerKey(speech),
      name: isLinked ? speech.person_name : speech.speaker_label,
      printedBesideName:
        isOfficeLabel || isConstituencyShown
          ? getPrintedBesideName(speech.speaker_label) ||
            getPrintedBesideName(
              firstSpeechByKey.get(getSpeakerKey(speech))!.speaker_label
            )
          : '',
      isLinked,
    }
  })
}

// NOTE: three Members at any length, since two are most often an oral answer's asker and Minister, both on the first screen and the asker already in the header. Royce's ruling of 4 Dec 2026.
export function isWhoSpokeShown(
  report: GetReportResponse,
  entries: WhoSpokeEntry[]
): boolean {
  return (
    new Set(entries.map((entry) => entry.speakerKey)).size >=
      WHO_SPOKE_MIN_MEMBER_COUNT &&
    !WRITTEN_ANSWER_TYPES.includes(report.report_type)
  )
}
