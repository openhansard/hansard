import type { GetReportResponse, SpeechData } from '@/api/reports/getReport'
import { WHO_SPOKE_MIN_MEMBER_COUNT } from '@/constants/reports/constants'
import { ReportType, SpeechKind } from '@/constants/reports/enums'

export interface WhoSpokeEntry {
  ordinal: number
  anchor: string
  speakerKey: string
  name: string
  isLinked: boolean
}

const PRESIDING_LABEL_PATTERN =
  /^(?:The |Mr |Madam |Mdm )?(?:Deputy )?(?:Speaker|Chairman)(?: \(|$)/
const WRITTEN_ANSWER_TYPES: ReportType[] = [
  ReportType.WRITTEN_ANSWER,
  ReportType.WRITTEN_ANSWER_NA,
]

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

// NOTE: one entry per turn, in order, each at the turn's first paragraph, so a Member who speaks again is listed again. Royce's ruling of 17 Dec 2026, replacing one entry per Member. The presiding officer is left out, and a speaker the archive could not link to a person, such as An hon. Member, appears as printed. Rows carry the name alone, with no constituency or office, because the record prints these on some of a Member's turns and not others, so one Member read as two people. Royce's ruling of 18 Dec 2026, replacing the 5 Dec rulings that offices always show and constituencies show when every Member has one.
export function getWhoSpokeEntries(speeches: SpeechData[]): WhoSpokeEntry[] {
  return getFirstSpeechPerTurn(speeches).map((speech) => {
    const isLinked = speech.person_slug !== ''
    return {
      ordinal: speech.ordinal,
      anchor: speech.anchor,
      speakerKey: getSpeakerKey(speech),
      name: isLinked ? speech.person_name : speech.speaker_label,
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
