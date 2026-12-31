import type { GetReportResponse, SpeechData } from '@/api/reports/getReport'
import { ReportType, SpeechKind } from '@/constants/reports/enums'
import {
  countWhoSpoke,
  formatSpeakerCount,
  getWhoSpokeEntries,
  isWhoSpokeShown,
} from '@/lib/whoSpoke'
import { describe, expect, it } from 'vitest'

function buildSpeech(
  ordinal: number,
  speakerLabel: string,
  personSlug = '',
  personName = '',
  kind: SpeechKind | null = SpeechKind.SPEECH
): SpeechData {
  return {
    ordinal,
    speaker_label: speakerLabel,
    language_note: null,
    transcript: '',
    kind,
    person_id: personSlug === '' ? null : ordinal,
    person_slug: personSlug,
    person_name: personName,
    is_shared_role_credit: false,
    anchor: `anchor ${ordinal}`,
    column_start: null,
    column_note: null,
    column_suggested: null,
  }
}

function buildReport(
  speeches: SpeechData[],
  reportType = ReportType.MOTION,
  isTextAvailable = true
): GetReportResponse {
  return {
    speeches,
    report_type: reportType,
    is_text_available: isTextAvailable,
  } as GetReportResponse
}

describe('getWhoSpokeEntries', () => {
  it('lists each turn in order, at its first paragraph', () => {
    const entries = getWhoSpokeEntries([
      buildSpeech(1, 'Mr Speaker', 'seah-kian-peng', 'Seah Kian Peng'),
      buildSpeech(
        2,
        'Mr Pritam Singh (Aljunied)',
        'pritam-singh',
        'Pritam Singh'
      ),
      buildSpeech(3, 'Order read.', '', '', SpeechKind.PROCEDURAL),
      buildSpeech(4, 'Ms He Ting Ru (Sengkang)', 'he-ting-ru', 'He Ting Ru'),
      buildSpeech(
        5,
        'Mr Pritam Singh (Aljunied)',
        'pritam-singh',
        'Pritam Singh'
      ),
      buildSpeech(6, 'Mr Speaker', 'seah-kian-peng', 'Seah Kian Peng'),
      buildSpeech(
        7,
        'Mr Pritam Singh (Aljunied)',
        'pritam-singh',
        'Pritam Singh'
      ),
    ])
    expect(entries).toMatchObject([
      { ordinal: 2 },
      { ordinal: 4 },
      { ordinal: 5 },
    ])
    expect(entries.slice(0, 2)).toEqual([
      {
        ordinal: 2,
        startOrdinal: 2,
        anchor: 'anchor 2',
        speakerKey: 'pritam-singh',
        name: 'Pritam Singh',
        isLinked: true,
        isOfficeHolder: false,
      },
      {
        ordinal: 4,
        startOrdinal: 4,
        anchor: 'anchor 4',
        speakerKey: 'he-ting-ru',
        name: 'He Ting Ru',
        isLinked: true,
        isOfficeHolder: false,
      },
    ])
  })

  it('starts a turn at the subject headings above it, past the presiding officer', () => {
    const entries = getWhoSpokeEntries([
      buildSpeech(1, 'Ms He Ting Ru (Sengkang)', 'he-ting-ru', 'He Ting Ru'),
      buildSpeech(2, '', '', '', SpeechKind.HEADING),
      buildSpeech(3, 'The Chairman'),
      buildSpeech(4, '', '', '', SpeechKind.HEADING),
      buildSpeech(5, 'Mr Louis Ng (Nee Soon)', 'louis-ng', 'Louis Ng'),
      buildSpeech(6, '', '', '', SpeechKind.HEADING),
      buildSpeech(7, 'Mr Louis Ng (Nee Soon)', 'louis-ng', 'Louis Ng'),
      buildSpeech(8, 'Ms He Ting Ru (Sengkang)', 'he-ting-ru', 'He Ting Ru'),
      buildSpeech(9, '', '', '', SpeechKind.HEADING),
      buildSpeech(10, '', '', '', SpeechKind.UNCLASSIFIED),
      buildSpeech(11, 'Mr Louis Ng (Nee Soon)', 'louis-ng', 'Louis Ng'),
    ])
    expect(
      entries.map(({ ordinal, startOrdinal }) => [ordinal, startOrdinal])
    ).toEqual([
      [1, 1],
      [5, 2],
      [8, 8],
      [11, 9],
    ])
  })

  it('leaves out the presiding officer under each of the labels the record prints', () => {
    const entries = getWhoSpokeEntries([
      buildSpeech(1, 'The Chairman'),
      buildSpeech(2, 'The Chairman (Mr Mammen)', 'john-mammen', 'John Mammen'),
      buildSpeech(3, 'Mr Deputy Speaker', 'de-souza', 'Christopher de Souza'),
      buildSpeech(4, 'Madam Speaker', 'halimah', 'Halimah Yacob'),
      buildSpeech(
        5,
        'The Prime Minister (Mr Lee Kuan Yew)',
        'lky',
        'Lee Kuan Yew'
      ),
    ])
    expect(entries.map((entry) => entry.name)).toEqual(['Lee Kuan Yew'])
  })

  it('lists a Member by name alone, whether the record printed an office, a constituency or neither', () => {
    const entries = getWhoSpokeEntries([
      buildSpeech(
        1,
        'The Minister for Education (Mr Desmond Lee)',
        'desmond-lee',
        'Desmond Lee'
      ),
      buildSpeech(2, 'Mr Kenneth Tiong (Aljunied)', 'tiong', 'Kenneth Tiong'),
      buildSpeech(3, 'Mr Desmond Lee', 'desmond-lee', 'Desmond Lee'),
    ])
    expect(entries.map((entry) => entry.name)).toEqual([
      'Desmond Lee',
      'Kenneth Tiong',
      'Desmond Lee',
    ])
    expect(Object.keys(entries[0])).toEqual([
      'ordinal',
      'startOrdinal',
      'anchor',
      'speakerKey',
      'name',
      'isLinked',
      'isOfficeHolder',
    ])
  })

  it('marks a Member printed under an office on any turn as an office holder on every row', () => {
    const entries = getWhoSpokeEntries([
      buildSpeech(1, 'Mr Kenneth Tiong (Aljunied)', 'tiong', 'Kenneth Tiong'),
      buildSpeech(2, 'Mr Desmond Lee', 'desmond-lee', 'Desmond Lee'),
      buildSpeech(3, 'Mr Kenneth Tiong (Aljunied)', 'tiong', 'Kenneth Tiong'),
      buildSpeech(
        4,
        'The Minister for Education (Mr Desmond Lee)',
        'desmond-lee',
        'Desmond Lee'
      ),
      buildSpeech(
        5,
        'Mr Chan Chun Sing (for the Prime Minister)',
        'chan-chun-sing',
        'Chan Chun Sing'
      ),
    ])
    expect(entries.map((entry) => [entry.name, entry.isOfficeHolder])).toEqual([
      ['Kenneth Tiong', false],
      ['Desmond Lee', true],
      ['Kenneth Tiong', false],
      ['Desmond Lee', true],
      ['Chan Chun Sing', true],
    ])
  })

  it("doesn't count the presiding officer's label as an office", () => {
    const entries = getWhoSpokeEntries([
      buildSpeech(
        1,
        'The Deputy Speaker (Mr Christopher de Souza)',
        'de-souza',
        'Christopher de Souza'
      ),
      buildSpeech(
        2,
        'Mr Christopher de Souza (Holland-Bukit Timah)',
        'de-souza',
        'Christopher de Souza'
      ),
    ])
    expect(entries).toMatchObject([
      { name: 'Christopher de Souza', isOfficeHolder: false },
    ])
  })

  it('keeps an unlinked speaker as printed, once, and skips a row with no speaker', () => {
    const entries = getWhoSpokeEntries([
      buildSpeech(1, 'An hon. Member'),
      buildSpeech(2, ''),
      buildSpeech(3, 'An hon. Member'),
    ])
    expect(entries).toEqual([
      {
        ordinal: 1,
        startOrdinal: 1,
        anchor: 'anchor 1',
        speakerKey: 'An hon. Member',
        name: 'An hon. Member',
        isLinked: false,
        isOfficeHolder: false,
      },
    ])
  })
})

describe('countWhoSpoke', () => {
  it('counts a person once, however many turns they take', () => {
    const entries = getWhoSpokeEntries([
      buildSpeech(1, 'Mr A (Aljunied)', 'a', 'A'),
      buildSpeech(2, 'Mr B (Sengkang)', 'b', 'B'),
      buildSpeech(3, 'Mr A (Aljunied)', 'a', 'A'),
    ])
    expect(entries).toHaveLength(3)
    expect(countWhoSpoke(entries)).toBe(2)
  })

  it('leaves out a voice the record does not name and keeps an unlinked name', () => {
    const entries = getWhoSpokeEntries([
      buildSpeech(1, 'Mr A (Aljunied)', 'a', 'A'),
      buildSpeech(2, 'An hon. Member'),
      buildSpeech(3, 'Some hon. Members'),
      buildSpeech(4, 'Mr Tan Ah Kow'),
    ])
    expect(entries).toHaveLength(4)
    expect(countWhoSpoke(entries)).toBe(2)
  })
})

describe('formatSpeakerCount', () => {
  const oneMember = [buildSpeech(1, 'Mr A (Aljunied)', 'a', 'A')]
  const chairOnly = [buildSpeech(1, 'Mr Speaker', 'speaker', 'Speaker')]

  it('gives the number of speakers', () => {
    expect(formatSpeakerCount(buildReport(oneMember))).toBe('1 speaker')
    expect(
      formatSpeakerCount(
        buildReport([...oneMember, buildSpeech(2, 'Mr B (Sengkang)', 'b', 'B')])
      )
    ).toBe('2 speakers')
  })

  it('says so when nobody but the chair is listed', () => {
    expect(formatSpeakerCount(buildReport([]))).toBe('No speakers listed')
    expect(formatSpeakerCount(buildReport(chairOnly))).toBe(
      'No speakers listed'
    )
  })

  it('gives nothing when only unnamed voices spoke', () => {
    expect(
      formatSpeakerCount(buildReport([buildSpeech(1, 'An hon. Member')]))
    ).toBeNull()
  })

  it('gives nothing on a written answer or a report with no text', () => {
    expect(
      formatSpeakerCount(buildReport(oneMember, ReportType.WRITTEN_ANSWER))
    ).toBeNull()
    expect(
      formatSpeakerCount(buildReport([], ReportType.MOTION, false))
    ).toBeNull()
  })
})

describe('isWhoSpokeShown', () => {
  const oneMember = [buildSpeech(1, 'Mr A (Aljunied)', 'a', 'A')]
  const twoMembers = [...oneMember, buildSpeech(2, 'Mr B (Sengkang)', 'b', 'B')]

  it('shows the control on a short report with two Members', () => {
    const report = buildReport(twoMembers)
    expect(isWhoSpokeShown(report, getWhoSpokeEntries(report.speeches))).toBe(
      true
    )
  })

  it('shows nothing with one Member, however long the report', () => {
    const report = buildReport(
      Array.from({ length: 200 }, (_, index) =>
        buildSpeech(index + 1, 'Mr A (Aljunied)', 'a', 'A')
      )
    )
    expect(isWhoSpokeShown(report, getWhoSpokeEntries(report.speeches))).toBe(
      false
    )
  })

  it('leaves the presiding officer and unnamed voices out of the count', () => {
    const report = buildReport([
      buildSpeech(1, 'Mr Speaker', 'speaker', 'Speaker'),
      buildSpeech(2, 'Mr A (Aljunied)', 'a', 'A'),
      buildSpeech(3, 'An hon. Member'),
    ])
    expect(isWhoSpokeShown(report, getWhoSpokeEntries(report.speeches))).toBe(
      false
    )
  })

  it('shows nothing on a written answer', () => {
    const written = buildReport(twoMembers, ReportType.WRITTEN_ANSWER)
    expect(isWhoSpokeShown(written, getWhoSpokeEntries(written.speeches))).toBe(
      false
    )
  })
})
