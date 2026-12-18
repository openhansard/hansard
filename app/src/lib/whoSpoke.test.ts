import type { GetReportResponse, SpeechData } from '@/api/reports/getReport'
import { ReportType, SpeechKind } from '@/constants/reports/enums'
import {
  getPrintedBesideName,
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
  reportType = ReportType.MOTION
): GetReportResponse {
  return { speeches, report_type: reportType } as GetReportResponse
}

describe('getPrintedBesideName', () => {
  it('takes the constituency or seat from the last bracket of a name label', () => {
    expect(getPrintedBesideName('Mr Pritam Singh (Aljunied)')).toBe('Aljunied')
    expect(getPrintedBesideName('Mr Mark Lee (Nominated Member)')).toBe(
      'Nominated Member'
    )
  })

  it('takes the office that opens an office label', () => {
    expect(
      getPrintedBesideName('The Minister for Home Affairs (Mr Ong Pang Boon)')
    ).toBe('The Minister for Home Affairs')
    expect(getPrintedBesideName('The Prime Minister')).toBe(
      'The Prime Minister'
    )
  })

  it('gives nothing for a bare name', () => {
    expect(getPrintedBesideName('Dr Goh Keng Swee')).toBe('')
    expect(getPrintedBesideName('An hon. Member')).toBe('')
  })
})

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
        anchor: 'anchor 2',
        speakerKey: 'pritam-singh',
        name: 'Pritam Singh',
        printedBesideName: 'Aljunied',
        isLinked: true,
      },
      {
        ordinal: 4,
        anchor: 'anchor 4',
        speakerKey: 'he-ting-ru',
        name: 'He Ting Ru',
        printedBesideName: 'Sengkang',
        isLinked: true,
      },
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

  it('drops every constituency when one Member first appears under a bare name, and keeps offices', () => {
    const entries = getWhoSpokeEntries([
      buildSpeech(1, 'Mr Christopher de Souza', 'de-souza', 'de Souza'),
      buildSpeech(
        2,
        'The Minister for Sustainability and the Environment (Ms Grace Fu Hai Yien)',
        'grace-fu',
        'Grace Fu'
      ),
      buildSpeech(
        3,
        'Mr Pritam Singh (Aljunied)',
        'pritam-singh',
        'Pritam Singh'
      ),
    ])
    expect(entries.map((entry) => entry.printedBesideName)).toEqual([
      '',
      'The Minister for Sustainability and the Environment',
      '',
    ])
  })

  it("repeats the constituency or office printed at a Member's first turn on their later turns", () => {
    const entries = getWhoSpokeEntries([
      buildSpeech(1, 'Mr Alex Yam (Marsiling-Yew Tee)', 'alex-yam', 'Alex Yam'),
      buildSpeech(2, 'Ms He Ting Ru (Sengkang)', 'he-ting-ru', 'He Ting Ru'),
      buildSpeech(3, 'Mr Alex Yam', 'alex-yam', 'Alex Yam'),
      buildSpeech(
        4,
        'The Minister for Finance (Mr Lawrence Wong)',
        'lawrence-wong',
        'Lawrence Wong'
      ),
      buildSpeech(5, 'Ms He Ting Ru', 'he-ting-ru', 'He Ting Ru'),
      buildSpeech(6, 'Mr Lawrence Wong', 'lawrence-wong', 'Lawrence Wong'),
    ])
    expect(entries.map((entry) => entry.printedBesideName)).toEqual([
      'Marsiling-Yew Tee',
      'Sengkang',
      'Marsiling-Yew Tee',
      'The Minister for Finance',
      'Sengkang',
      'The Minister for Finance',
    ])
  })

  it('keeps constituencies beside an unlinked speaker printed without one', () => {
    const entries = getWhoSpokeEntries([
      buildSpeech(1, 'Ms He Ting Ru (Sengkang)', 'he-ting-ru', 'He Ting Ru'),
      buildSpeech(2, 'An hon. Member'),
    ])
    expect(entries.map((entry) => entry.printedBesideName)).toEqual([
      'Sengkang',
      '',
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
        anchor: 'anchor 1',
        speakerKey: 'An hon. Member',
        name: 'An hon. Member',
        printedBesideName: '',
        isLinked: false,
      },
    ])
  })
})

describe('isWhoSpokeShown', () => {
  const twoMembers = [
    buildSpeech(1, 'Mr A (Aljunied)', 'a', 'A'),
    buildSpeech(2, 'Mr B (Sengkang)', 'b', 'B'),
  ]
  const threeMembers = [
    ...twoMembers,
    buildSpeech(3, 'Mr C (Hougang)', 'c', 'C'),
  ]

  it('shows the control on a short report with three Members', () => {
    const report = buildReport(threeMembers)
    expect(isWhoSpokeShown(report, getWhoSpokeEntries(report.speeches))).toBe(
      true
    )
  })

  it('shows nothing with two Members, however long the report', () => {
    const report = buildReport([
      ...twoMembers,
      ...Array.from({ length: 200 }, (_, index) =>
        buildSpeech(index + 3, 'Mr A (Aljunied)', 'a', 'A')
      ),
    ])
    expect(isWhoSpokeShown(report, getWhoSpokeEntries(report.speeches))).toBe(
      false
    )
  })

  it('leaves the presiding officer out of the count', () => {
    const report = buildReport([
      buildSpeech(1, 'Mr Speaker', 'speaker', 'Speaker'),
      ...twoMembers,
    ])
    expect(isWhoSpokeShown(report, getWhoSpokeEntries(report.speeches))).toBe(
      false
    )
  })

  it('shows nothing on a written answer', () => {
    const written = buildReport(threeMembers, ReportType.WRITTEN_ANSWER)
    expect(isWhoSpokeShown(written, getWhoSpokeEntries(written.speeches))).toBe(
      false
    )
  })
})
