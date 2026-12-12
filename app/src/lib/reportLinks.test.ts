import type { SpeechData } from '@/api/reports/getReport'
import type { ReportLinkData } from '@/api/reports/getReportLinks'
import {
  ReportLinkRelation,
  ReportType,
  TranscriptSegmentKind,
} from '@/constants/reports/enums'
import {
  formatQuestionLinkLabel,
  formatReportLinkLabel,
  getReportHeaderLinks,
  placeReportLinks,
  splitTranscriptByLinks,
} from '@/lib/reportLinks'
import { parseTranscriptInline } from '@/lib/transcript'
import { describe, expect, it } from 'vitest'

function buildSpeech(ordinal: number, transcript: string): SpeechData {
  return {
    ordinal,
    speaker_label: '',
    language_note: null,
    transcript,
    kind: null,
    person_id: null,
    person_slug: '',
    person_name: '',
    is_shared_role_credit: false,
    anchor: '',
    column_start: null,
    column_note: null,
    column_suggested: null,
  }
}

function buildLink(
  reportSlug: string,
  title: string,
  printedCitation: string,
  relation: ReportLinkRelation = ReportLinkRelation.REFERS_TO
): ReportLinkData {
  return {
    relation,
    report_slug: reportSlug,
    title,
    subtitle: '',
    report_type: ReportType.WRITTEN_ANSWER,
    sitting_date: '2026-11-03',
    printed_citation: printedCitation,
  }
}

function getLinkedText(speech: SpeechData, reportSlug: string): string[] {
  const text = parseTranscriptInline(speech.transcript)
    .map((segment) => segment.text)
    .join('')
  const placement = placeReportLinks(
    [buildLink(reportSlug, UNNATURAL_DEATHS_TITLE, UNNATURAL_DEATHS_CITATION)],
    [speech],
    []
  )
  return (placement.rangesByOrdinal.get(speech.ordinal) ?? []).map((range) =>
    text.slice(range.start, range.end)
  )
}

const UNNATURAL_DEATHS_TITLE =
  'Causes of Unnatural Deaths among Full-time National Servicemen in Uniformed Services and Measures Taken'
const UNNATURAL_DEATHS_CITATION =
  '"Causes of Unnatural Deaths among Full-time National Servicemen in Uniformed Services and Measures Taken", Official Report, 3 November 2026, Vol 96, Issue 40, Written Answers to Questions section'
const UNNATURAL_DEATHS_PARAGRAPH =
  'Mr Fadli Fawzi filed a related question on national servicemen deaths, and the Ministry has responded to the queries of both Members in the Written response. [_Please refer to "__Causes of Unnatural Deaths among Full-time National Servicemen in Uniformed Services and Measures Taken_ _", Official Report, 3 November 2026, Vol 96, Issue 40, Written Answers to Questions section._]'

describe('placeReportLinks', () => {
  it('links the quoted title in the paragraph that prints the citation, through its markup', () => {
    const speeches = [
      buildSpeech(1, 'asked the Minister about deaths in service.'),
      buildSpeech(2, UNNATURAL_DEATHS_PARAGRAPH),
    ]

    expect(getLinkedText(speeches[1], 'written-answer-25480')).toEqual([
      UNNATURAL_DEATHS_TITLE,
    ])
    expect(getLinkedText(speeches[0], 'written-answer-25480')).toEqual([])
  })

  it('matches across curly quotes and a zero-width space', () => {
    const speech = buildSpeech(
      23,
      'Mr Tiong asked about mediations. [_Please refer to clarification under_ _​_ _“Criteria that Qualify for Intervention”, Official Report, 14 October 2025, Vol 96, Issue 7, Oral Answers to Questions section._]'
    )
    const placement = placeReportLinks(
      [
        buildLink(
          'oral-answer-3906',
          'Criteria that Qualify for Intervention',
          'clarification under "Criteria that Qualify for Intervention", Official Report, 14 October 2025, Vol 96, Issue 7, Oral Answers to Questions section'
        ),
      ],
      [speech],
      []
    )

    const [range] = placement.rangesByOrdinal.get(23) ?? []
    const text = parseTranscriptInline(speech.transcript)
      .map((segment) => segment.text)
      .join('')
    expect(text.slice(range.start, range.end)).toBe(
      'Criteria that Qualify for Intervention'
    )
    expect(placement.linksBelowReport).toEqual([])
  })

  it('links each title of a two-title citation to its own report', () => {
    const citation =
      '"Measures to Mitigate Effects of Extreme Weather Conditions" and "Measures to Mitigate Rising Temperatures", Official Report, 2 August 2022, Vol 95, Issue 66, Oral Answers to Questions section'
    const speech = buildSpeech(2, `[Please refer to ${citation}.]`)
    const placement = placeReportLinks(
      [
        buildLink(
          'oral-answer-2',
          'Measures to Mitigate Rising Temperatures',
          citation
        ),
        buildLink(
          'oral-answer-1',
          'Measures to Mitigate Effects of Extreme Weather Conditions',
          citation
        ),
      ],
      [speech],
      []
    )

    expect(
      (placement.rangesByOrdinal.get(2) ?? []).map((range) => [
        speech.transcript.slice(range.start, range.end),
        range.reportSlug,
      ])
    ).toEqual([
      [
        'Measures to Mitigate Effects of Extreme Weather Conditions',
        'oral-answer-1',
      ],
      ['Measures to Mitigate Rising Temperatures', 'oral-answer-2'],
    ])
  })

  it('links a title with quote marks inside it, up to its closing bracket', () => {
    const citation =
      '"Collection Rate of "Bloobox" for Recycling Campaign (Phase 2)", Official Report, 9 May 2023, Vol 95, Issue 103, Oral Answers to Questions section'
    const speech = buildSpeech(1, `[Please refer to ${citation}.]`)
    const placement = placeReportLinks(
      [
        buildLink(
          'oral-answer-3227',
          'Collection Rate of Bloobox for Recycling Campaign (Phase 2)',
          citation
        ),
      ],
      [speech],
      []
    )

    const [range] = placement.rangesByOrdinal.get(1) ?? []
    expect(speech.transcript.slice(range.start, range.end)).toBe(
      'Collection Rate of "Bloobox" for Recycling Campaign (Phase 2)'
    )
  })

  it('leaves the title alone where the question repeats it before the citation', () => {
    const title = 'Rental Trends'
    const citation = `"${title}", Official Report, 2 August 2022`
    const speech = buildSpeech(
      1,
      `asked about Rental Trends this year. [Please refer to ${citation}.]`
    )
    const placement = placeReportLinks(
      [buildLink('written-answer-1', title, citation)],
      [speech],
      []
    )

    const [range] = placement.rangesByOrdinal.get(1) ?? []
    expect(range.start).toBe(speech.transcript.indexOf(`"${title}"`) + 1)
  })

  it('puts a continuation and a link the report does not print under the report', () => {
    const continuation = buildLink(
      'motion-93',
      'Debate on Annual Budget Statement',
      'Resumption of Debate on Question [25th February, 1975]',
      ReportLinkRelation.CONTINUES
    )
    const correction = buildLink(
      'clarification-1',
      'Clarification by Minister for Health',
      '"Clarification by Minister for Health", Official Report, 10 January 2022',
      ReportLinkRelation.CORRECTED_BY
    )
    const placement = placeReportLinks(
      [continuation, correction],
      [
        buildSpeech(
          1,
          'Order read for Resumption of Debate on Question [25th February, 1975].'
        ),
      ],
      []
    )

    expect(placement.rangesByOrdinal.size).toBe(0)
    expect(placement.linksBelowReport).toEqual([continuation, correction])
  })

  it('links a report once per page, and not at all when the page already links it', () => {
    const speech = buildSpeech(2, UNNATURAL_DEATHS_PARAGRAPH)
    const link = buildLink(
      'written-answer-25480',
      UNNATURAL_DEATHS_TITLE,
      UNNATURAL_DEATHS_CITATION
    )
    const continuation = { ...link, relation: ReportLinkRelation.CONTINUES }

    const placement = placeReportLinks([link, continuation], [speech], [])
    const relatedPlacement = placeReportLinks(
      [link],
      [speech],
      ['written-answer-25480']
    )

    expect(placement.rangesByOrdinal.get(2)).toHaveLength(1)
    expect(placement.linksBelowReport).toEqual([])
    expect(relatedPlacement.rangesByOrdinal.size).toBe(0)
    expect(relatedPlacement.linksBelowReport).toEqual([])
  })
})

describe('splitTranscriptByLinks', () => {
  it('keeps every segment in one plain part when nothing is linked', () => {
    const segments = parseTranscriptInline('A **bold** word.')

    expect(splitTranscriptByLinks(segments, [])).toEqual([
      { segments, reportSlug: null },
    ])
  })

  it('cuts segments at a range and keeps their kind inside the link', () => {
    const segments = parseTranscriptInline('See _Rental_ Trends now.')

    expect(
      splitTranscriptByLinks(segments, [
        { start: 4, end: 17, reportSlug: 'written-answer-1' },
      ])
    ).toEqual([
      {
        segments: [{ kind: TranscriptSegmentKind.TEXT, text: 'See ' }],
        reportSlug: null,
      },
      {
        segments: [
          { kind: TranscriptSegmentKind.ITALIC, text: 'Rental' },
          { kind: TranscriptSegmentKind.TEXT, text: ' Trends' },
        ],
        reportSlug: 'written-answer-1',
      },
      {
        segments: [{ kind: TranscriptSegmentKind.TEXT, text: ' now.' }],
        reportSlug: null,
      },
    ])
  })
})

describe('formatReportLinkLabel', () => {
  it('names the day a continued debate resumed from, and the relation alone otherwise', () => {
    const continuation = {
      ...buildLink('motion-93', 'Population White Paper', ''),
      relation: ReportLinkRelation.CONTINUES,
      sitting_date: '2013-02-05',
    }
    const correction = buildLink(
      'clarification-1',
      'Clarification by Minister for Health',
      '',
      ReportLinkRelation.CORRECTED_BY
    )

    expect(formatReportLinkLabel(continuation)).toBe(
      'Debate resumed from 5 February 2013'
    )
    expect(formatReportLinkLabel(correction)).toBe('Corrected by')
  })
})

describe('getReportHeaderLinks', () => {
  const reply = buildLink('oral-4224', 'Oral reply', '')
  const answerCorrection = buildLink(
    'statement-3051',
    'Correction of the reply',
    '',
    ReportLinkRelation.ANSWER_CORRECTED_BY
  )
  const ownCorrection = buildLink(
    'clarification-9',
    'Clarification',
    '',
    ReportLinkRelation.CORRECTED_BY
  )
  const continuation = buildLink(
    'motion-93',
    'Earlier debate',
    '',
    ReportLinkRelation.CONTINUES
  )
  const links = [ownCorrection, answerCorrection, continuation, reply]

  it('puts the reply, the answer correction and the own correction in that order on a question', () => {
    expect(
      getReportHeaderLinks(links, ReportType.WRITTEN_ANSWER).map(
        (link) => link.report_slug
      )
    ).toEqual(['oral-4224', 'statement-3051', 'clarification-9'])
  })

  it('leaves out a continuation, which keeps its place below the report', () => {
    expect(
      getReportHeaderLinks(links, ReportType.ORAL_ANSWER).map(
        (link) => link.report_slug
      )
    ).not.toContain('motion-93')
  })

  it('moves only the own correction into the header of a report that is not a question', () => {
    expect(
      getReportHeaderLinks(links, ReportType.MOTION).map(
        (link) => link.report_slug
      )
    ).toEqual(['clarification-9'])
  })

  it('leaves the header of an uncorrected report empty', () => {
    expect(
      getReportHeaderLinks([reply, continuation], ReportType.MOTION)
    ).toEqual([])
  })
})

describe('formatQuestionLinkLabel', () => {
  it('words a reply link as Answered in and keeps the other labels', () => {
    expect(formatQuestionLinkLabel(ReportLinkRelation.REFERS_TO)).toBe(
      'Answered in'
    )
    expect(
      formatQuestionLinkLabel(ReportLinkRelation.ANSWER_CORRECTED_BY)
    ).toBe('Answer corrected by')
    expect(formatQuestionLinkLabel(ReportLinkRelation.CORRECTED_BY)).toBe(
      'Corrected by'
    )
    expect(formatQuestionLinkLabel(ReportLinkRelation.CORRECTS)).toBe(
      'Corrects'
    )
  })
})

describe('placeReportLinks and an answer correction', () => {
  it('neither places an answer correction in the text nor lists it below the report', () => {
    const answerCorrection = buildLink(
      'statement-3051',
      'Correction of the reply',
      'Correction of the reply',
      ReportLinkRelation.ANSWER_CORRECTED_BY
    )

    const placement = placeReportLinks(
      [answerCorrection],
      [buildSpeech(1, 'See Correction of the reply.')],
      []
    )

    expect(placement.rangesByOrdinal.size).toBe(0)
    expect(placement.linksBelowReport).toEqual([])
  })
})
