import type { GetReportResponse, SpeechData } from '@/api/reports/getReport'
import { WHO_SPOKE_MIN_MEMBER_COUNT } from '@/constants/reports/constants'
import { ReportType, SpeechKind } from '@/constants/reports/enums'
import { formatCount } from '@/lib/utils'

export interface WhoSpokeEntry {
  ordinal: number
  startOrdinal: number
  anchor: string
  speakerKey: string
  name: string
  isLinked: boolean
  isOfficeHolder: boolean
}

const OFFICE_LABEL_PATTERN = /^The |\(for /
const PRESIDING_LABEL_PATTERN =
  /^(?:The |Mr |Madam |Mdm )?(?:Deputy )?(?:Speaker|Chairman)(?: \(|$)/
// An hon. Member and Some hon. Members name nobody, as _NAMELESS_LABEL reads them for the Budget subjects in the API
const NAMELESS_LABEL_PATTERN = /\bMembers?$/i
const WRITTEN_ANSWER_TYPES: ReportType[] = [
  ReportType.WRITTEN_ANSWER,
  ReportType.WRITTEN_ANSWER_NA,
]

function getSpeakerKey(speech: SpeechData): string {
  return speech.person_slug === '' ? speech.speaker_label : speech.person_slug
}

interface SpeakingTurn {
  firstSpeech: SpeechData
  startOrdinal: number
}

// A turn runs until another Member speaks, whatever the presiding officer says in between. It starts at the subject headings right above its first paragraph, so a link to a heading opens on the Member who raised that subject. A line the archive could not classify may be a subject heading too, so it does not end the run of headings
function getTurns(speeches: SpeechData[]): SpeakingTurn[] {
  const turns: SpeakingTurn[] = []
  let previousKey = ''
  let headingOrdinal: number | null = null
  for (const speech of speeches) {
    if (speech.kind === SpeechKind.HEADING) {
      headingOrdinal ??= speech.ordinal
      continue
    }
    if (speech.kind === SpeechKind.UNCLASSIFIED) continue
    const isSpeech = speech.kind === SpeechKind.SPEECH
    if (isSpeech && PRESIDING_LABEL_PATTERN.test(speech.speaker_label)) continue
    const key = isSpeech ? getSpeakerKey(speech) : ''
    if (key !== '' && key !== previousKey) {
      previousKey = key
      turns.push({
        firstSpeech: speech,
        startOrdinal: headingOrdinal ?? speech.ordinal,
      })
    }
    headingOrdinal = null
  }
  return turns
}

// An office label opens with the office, such as The Minister for Education (Mr Desmond Lee), or names the office the Member answers for, such as Mr Chan Chun Sing (for the Prime Minister). The presiding officer's labels don't count, so a Deputy Speaker who also speaks from their seat stays plain.
function getOfficeHolderKeys(speeches: SpeechData[]): Set<string> {
  const keys = new Set<string>()
  for (const speech of speeches) {
    if (speech.kind !== SpeechKind.SPEECH || speech.person_slug === '') continue
    if (PRESIDING_LABEL_PATTERN.test(speech.speaker_label)) continue
    if (OFFICE_LABEL_PATTERN.test(speech.speaker_label))
      keys.add(speech.person_slug)
  }
  return keys
}

// NOTE: one entry per turn, in order, each at the turn's first paragraph, so a Member who speaks again is listed again. Royce's ruling of 17 Dec 2026, replacing one entry per Member. The presiding officer is left out, and a speaker the archive could not link to a person, such as An hon. Member, appears as printed. Rows carry the name alone, with no constituency or office, because the record prints these on some of a Member's turns and not others, so one Member read as two people. Royce's ruling of 18 Dec 2026, replacing the 5 Dec rulings that offices always show and constituencies show when every Member has one. A Member the report prints under an office label on any turn is an office holder on every row, so the list can set their name in bold. Royce's ruling of 18 Dec 2026, inbox round 174 draft 6.
export function getWhoSpokeEntries(speeches: SpeechData[]): WhoSpokeEntry[] {
  const officeHolderKeys = getOfficeHolderKeys(speeches)
  return getTurns(speeches).map(({ firstSpeech: speech, startOrdinal }) => {
    const isLinked = speech.person_slug !== ''
    return {
      ordinal: speech.ordinal,
      startOrdinal,
      anchor: speech.anchor,
      speakerKey: getSpeakerKey(speech),
      name: isLinked ? speech.person_name : speech.speaker_label,
      isLinked,
      isOfficeHolder: officeHolderKeys.has(speech.person_slug),
    }
  })
}

// Each person once, however many turns they take. A voice the record doesn't name may be someone already counted, so it stays in the list and out of the number.
export function countWhoSpoke(entries: WhoSpokeEntry[]): number {
  return new Set(
    entries
      .filter(
        (entry) => entry.isLinked || !NAMELESS_LABEL_PATTERN.test(entry.name)
      )
      .map((entry) => entry.speakerKey)
  ).size
}

// The number of speakers in words, or null on a written answer, which nobody spoke aloud, and on a report whose text the archive lacks
export function formatSpeakerCount(report: GetReportResponse): string | null {
  if (
    WRITTEN_ANSWER_TYPES.includes(report.report_type) ||
    !report.is_text_available
  ) {
    return null
  }
  const entries = getWhoSpokeEntries(report.speeches)
  if (entries.length === 0) return 'No speakers listed'
  const count = countWhoSpoke(entries)
  return count === 0 ? null : formatCount(count, 'speaker', 'speakers')
}

// NOTE: two or more people at any length, since the number in the header already answers for one. Royce's ruling of 31 Dec 2026, replacing three or more Members of 4 Dec 2026.
export function isWhoSpokeShown(
  report: GetReportResponse,
  entries: WhoSpokeEntry[]
): boolean {
  return (
    countWhoSpoke(entries) >= WHO_SPOKE_MIN_MEMBER_COUNT &&
    !WRITTEN_ANSWER_TYPES.includes(report.report_type)
  )
}
