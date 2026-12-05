import type { SpeechData } from '@/api/reports/getReport'
import type {
  AttachedFileData,
  AttachedFilePointerData,
} from '@/api/reports/getReportAttachedFiles'
import type {
  SittingAttachedFileData,
  SittingAttachedFilePointerData,
} from '@/api/sittings/getSittingAttachedFiles'
import { TranscriptSegmentKind } from '@/constants/reports/enums'
import type { TranscriptNoteMarker } from '@/lib/attachedFiles'
import {
  buildAttachedFileFailedCheckNote,
  buildReportAttachedFileLines,
  buildReportAttachedFileNotes,
  buildSittingAttachedFileLines,
  buildSittingAttachedFileNotes,
  canListAttachedFiles,
  splitTranscriptByLinksAndNoteMarkers,
} from '@/lib/attachedFiles'
import { buildSpeechText } from '@/lib/reportLinks'
import { parseTranscriptInline } from '@/lib/transcript'
import { describe, expect, it } from 'vitest'

const SIM_ANN_URL =
  'https://sprs.parl.gov.sg/search/search/download?value=20250303/vernacular-Sim%20Ann%20MFA%203Mar2025-Chinese_MFA.pdf'
const MALIKI_PART_1_URL =
  'https://sprs.parl.gov.sg/search/search/download?value=20250303/vernacular-%28Malay%29_3%20Mar%202025%20-%20Reply%20%28MFA%29%20Maliki%20Osman%20-%20Part%201.pdf'
const MALIKI_PART_2_URL =
  'https://sprs.parl.gov.sg/search/search/download?value=20250303/vernacular-%28Malay%29_Maliki%20Osman%2C%20Reply%20%28MFA%29%20-%203%20Mar%202025%20-%20Part%202.pdf'
const ANNEX_URL =
  'https://sprs.parl.gov.sg/search/search/download?value=20250303/annex-Annex%201.pdf'

const MALIKI_TITLE = 'Vernacular Speech by Dr Mohamad Maliki Bin Osman'
const MALIKI_PART_1_FILE_NAME =
  '(Malay)_3 Mar 2025 - Reply (MFA) Maliki Osman - Part 1.pdf'
const MALIKI_PART_2_FILE_NAME =
  '(Malay)_Maliki Osman, Reply (MFA) - 3 Mar 2025 - Part 2.pdf'
const SITTING_DATE = '2025-03-03'
const VERNACULAR_POINTER_TEXT = ' Vernacular Speech'
const VERNACULAR_REFERENCE =
  '(In Malay): [_Please refer to_ _Vernacular Speech_.] Mr Speaker, Sir.'
const SIM_ANN_FILE = buildFile('Vernacular Speech by Ms Sim Ann', 'Sim Ann.pdf')
const ANNEX_FILE = buildFile('Annex 1', 'Annex 1.pdf')
const FAILED_CHECK_DATE = '2026-11-29'
const FAILED_CHECK_NOTE =
  "Parliament's site did not serve this file when checked on 29 November 2026."

function buildFile(printedTitle: string, fileName: string): AttachedFileData {
  return {
    kind: 'VERNACULAR',
    printed_title: printedTitle,
    file_name: fileName,
    section_type: null,
  }
}

function buildPointer(
  ordinal: number,
  url: string | null,
  file: AttachedFileData | null,
  failedCheckDate: string | null = null
): AttachedFilePointerData {
  return {
    ordinal,
    printed_text: ' Vernacular Speech',
    url,
    failed_check_date: failedCheckDate,
    speech_ordinal: null,
    file,
  }
}

function buildTiedPointer(
  ordinal: number,
  url: string | null,
  file: AttachedFileData | null,
  speechOrdinal: number | null,
  printedText: string = VERNACULAR_POINTER_TEXT
): AttachedFilePointerData {
  return {
    ...buildPointer(ordinal, url, file),
    printed_text: printedText,
    speech_ordinal: speechOrdinal,
  }
}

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

function getTextBeforeMarkers(
  speech: SpeechData,
  markers: TranscriptNoteMarker[] | undefined
): string[] {
  const speechText = buildSpeechText(speech)
  return (markers ?? []).map((marker) => speechText.slice(0, marker.position))
}

function buildSittingPointer(
  reportSlug: string
): SittingAttachedFilePointerData {
  return {
    report_slug: reportSlug,
    report_title: '',
    ordinal: 1,
    printed_text: VERNACULAR_POINTER_TEXT,
    url: null,
    failed_check_date: null,
    speech_ordinal: null,
  }
}

function buildSittingFile(
  printedTitle: string,
  fileName: string,
  url: string | null,
  failedCheckDate: string | null = null,
  pointerReportSlugs: string[] = []
): SittingAttachedFileData {
  return {
    ...buildFile(printedTitle, fileName),
    url,
    failed_check_date: failedCheckDate,
    pointers: pointerReportSlugs.map(buildSittingPointer),
  }
}

describe('canListAttachedFiles', () => {
  it('lists files from the sitting of 10 September 2012 on', () => {
    expect(canListAttachedFiles('2012-09-10')).toBe(true)
    expect(canListAttachedFiles('2025-03-03')).toBe(true)
  })

  it('lists nothing before 10 September 2012', () => {
    expect(canListAttachedFiles('2012-09-09')).toBe(false)
    expect(canListAttachedFiles('1965-12-08')).toBe(false)
  })
})

describe('buildAttachedFileFailedCheckNote', () => {
  it('dates the failed check in the site date format', () => {
    expect(buildAttachedFileFailedCheckNote(FAILED_CHECK_DATE)).toBe(
      FAILED_CHECK_NOTE
    )
  })
})

describe('buildReportAttachedFileLines', () => {
  it('lists each file once, in the order the text first points to it', () => {
    const lines = buildReportAttachedFileLines(
      [
        buildPointer(
          1,
          SIM_ANN_URL,
          buildFile('Vernacular Speech by Ms Sim Ann', 'Sim Ann.pdf')
        ),
        buildPointer(2, ANNEX_URL, buildFile('Annex 1', 'Annex 1.pdf')),
        buildPointer(
          3,
          SIM_ANN_URL,
          buildFile('Vernacular Speech by Ms Sim Ann', 'Sim Ann.pdf')
        ),
      ],
      SITTING_DATE
    )

    expect(lines.map((line) => line.url)).toEqual([SIM_ANN_URL, ANNEX_URL])
  })

  it('leaves out a pointer tied to no file or with no address', () => {
    const lines = buildReportAttachedFileLines(
      [
        buildPointer(1, SIM_ANN_URL, null),
        buildPointer(2, null, buildFile('Annex 1', 'Annex 1.pdf')),
        buildPointer(3, ANNEX_URL, buildFile('Annex 1', 'Annex 1.pdf')),
      ],
      SITTING_DATE
    )

    expect(lines.map((line) => line.url)).toEqual([ANNEX_URL])
  })

  it('names the file only when two files share a printed title', () => {
    const lines = buildReportAttachedFileLines(
      [
        buildPointer(
          1,
          SIM_ANN_URL,
          buildFile('Vernacular Speech by Ms Sim Ann', 'Sim Ann.pdf')
        ),
        buildPointer(
          2,
          MALIKI_PART_1_URL,
          buildFile(MALIKI_TITLE, MALIKI_PART_1_FILE_NAME)
        ),
        buildPointer(
          3,
          MALIKI_PART_2_URL,
          buildFile(MALIKI_TITLE, MALIKI_PART_2_FILE_NAME)
        ),
      ],
      SITTING_DATE
    )

    expect(lines.map((line) => line.fileName)).toEqual([
      null,
      MALIKI_PART_1_FILE_NAME,
      MALIKI_PART_2_FILE_NAME,
    ])
  })

  it('counts a file pointed to twice as one when checking for shared titles', () => {
    const lines = buildReportAttachedFileLines(
      [
        buildPointer(
          1,
          MALIKI_PART_1_URL,
          buildFile(MALIKI_TITLE, MALIKI_PART_1_FILE_NAME)
        ),
        buildPointer(
          2,
          MALIKI_PART_1_URL,
          buildFile(MALIKI_TITLE, MALIKI_PART_1_FILE_NAME)
        ),
      ],
      SITTING_DATE
    )

    expect(lines).toEqual([
      {
        url: MALIKI_PART_1_URL,
        printedTitle: MALIKI_TITLE,
        fileName: null,
        failedCheckNoteText: null,
      },
    ])
  })

  it('notes a file whose address failed its latest check', () => {
    const lines = buildReportAttachedFileLines(
      [
        buildPointer(
          1,
          MALIKI_PART_1_URL,
          buildFile(MALIKI_TITLE, MALIKI_PART_1_FILE_NAME),
          FAILED_CHECK_DATE
        ),
        buildPointer(2, ANNEX_URL, buildFile('Annex 1', 'Annex 1.pdf')),
      ],
      SITTING_DATE
    )

    expect(lines.map((line) => line.failedCheckNoteText)).toEqual([
      FAILED_CHECK_NOTE,
      null,
    ])
  })

  it('lists nothing for a report before 10 September 2012', () => {
    const lines = buildReportAttachedFileLines(
      [buildPointer(1, ANNEX_URL, buildFile('Annex 1', 'Annex 1.pdf'))],
      '2012-09-09'
    )

    expect(lines).toEqual([])
  })
})

describe('buildSittingAttachedFileLines', () => {
  it("keeps the API's order and leaves out a file with no address", () => {
    const lines = buildSittingAttachedFileLines([
      buildSittingFile('Annex 1', 'Annex 1.pdf', ANNEX_URL),
      buildSittingFile('Vernacular Speech', 'vernacular-null', null),
      buildSittingFile(
        'Vernacular Speech by Ms Sim Ann',
        'Sim Ann.pdf',
        SIM_ANN_URL
      ),
    ])

    expect(lines.map((line) => line.url)).toEqual([ANNEX_URL, SIM_ANN_URL])
  })

  it('names the file and notes a failed check on each of two files sharing a title', () => {
    const lines = buildSittingAttachedFileLines([
      buildSittingFile(
        MALIKI_TITLE,
        MALIKI_PART_1_FILE_NAME,
        MALIKI_PART_1_URL,
        FAILED_CHECK_DATE
      ),
      buildSittingFile(
        MALIKI_TITLE,
        MALIKI_PART_2_FILE_NAME,
        MALIKI_PART_2_URL,
        FAILED_CHECK_DATE
      ),
    ])

    expect(lines).toEqual([
      {
        url: MALIKI_PART_1_URL,
        printedTitle: MALIKI_TITLE,
        fileName: MALIKI_PART_1_FILE_NAME,
        failedCheckNoteText: FAILED_CHECK_NOTE,
      },
      {
        url: MALIKI_PART_2_URL,
        printedTitle: MALIKI_TITLE,
        fileName: MALIKI_PART_2_FILE_NAME,
        failedCheckNoteText: FAILED_CHECK_NOTE,
      },
    ])
  })
})

describe('buildReportAttachedFileNotes', () => {
  it('marks the end of the printed words the paragraph points from', () => {
    const speech = buildSpeech(1, VERNACULAR_REFERENCE)
    const { notes, markersByOrdinal } = buildReportAttachedFileNotes(
      [buildTiedPointer(1, SIM_ANN_URL, SIM_ANN_FILE, 1)],
      [speech],
      SITTING_DATE
    )

    expect(getTextBeforeMarkers(speech, markersByOrdinal.get(1))).toEqual([
      '(In Malay): [Please refer to Vernacular Speech',
    ])
    expect(markersByOrdinal.get(1)?.[0]).toMatchObject({
      number: 1,
      refLetter: '',
    })
    expect(notes[0]).toMatchObject({
      number: 1,
      url: SIM_ANN_URL,
      hasMarker: true,
      refLetters: [],
    })
  })

  it('matches the words across markup, spacing and zero-width spaces', () => {
    const speech = buildSpeech(
      1,
      '[_Please refer to_ **Vernacular**\u200b \u00a0Speech.]'
    )
    const { markersByOrdinal } = buildReportAttachedFileNotes(
      [buildTiedPointer(1, SIM_ANN_URL, SIM_ANN_FILE, 1)],
      [speech],
      SITTING_DATE
    )

    expect(getTextBeforeMarkers(speech, markersByOrdinal.get(1))).toEqual([
      '[Please refer to Vernacular\u200b \u00a0Speech',
    ])
  })

  it('gives pointers with the same words the occurrences in order', () => {
    const speech = buildSpeech(
      1,
      'First [Please refer to Vernacular Speech.] then [Please refer to Vernacular Speech.]'
    )
    const { markersByOrdinal } = buildReportAttachedFileNotes(
      [
        buildTiedPointer(1, MALIKI_PART_1_URL, SIM_ANN_FILE, 1),
        buildTiedPointer(2, MALIKI_PART_2_URL, SIM_ANN_FILE, 1),
      ],
      [speech],
      SITTING_DATE
    )

    expect(getTextBeforeMarkers(speech, markersByOrdinal.get(1))).toEqual([
      'First [Please refer to Vernacular Speech',
      'First [Please refer to Vernacular Speech.] then [Please refer to Vernacular Speech',
    ])
    expect(markersByOrdinal.get(1)?.map((marker) => marker.number)).toEqual([
      1, 2,
    ])
  })

  it('counts a pointer with no file when it shares out the occurrences', () => {
    const speech = buildSpeech(
      1,
      'First [Please refer to Vernacular Speech.] then [Please refer to Vernacular Speech.]'
    )
    const { notes, markersByOrdinal } = buildReportAttachedFileNotes(
      [
        buildTiedPointer(1, null, null, 1),
        buildTiedPointer(2, SIM_ANN_URL, SIM_ANN_FILE, 1),
      ],
      [speech],
      SITTING_DATE
    )

    expect(notes.map((note) => note.url)).toEqual([SIM_ANN_URL])
    expect(getTextBeforeMarkers(speech, markersByOrdinal.get(1))).toEqual([
      'First [Please refer to Vernacular Speech.] then [Please refer to Vernacular Speech',
    ])
  })

  it('marks the end of the paragraph when it holds more occurrences than pointers', () => {
    const speech = buildSpeech(
      1,
      'I have in Annex 1, set out the background. [_Please refer to_ _Annex 1_.] Prior to 1533.'
    )
    const { markersByOrdinal } = buildReportAttachedFileNotes(
      [buildTiedPointer(1, ANNEX_URL, ANNEX_FILE, 1, 'Annex 1')],
      [speech],
      SITTING_DATE
    )

    expect(getTextBeforeMarkers(speech, markersByOrdinal.get(1))).toEqual([
      buildSpeechText(speech),
    ])
  })

  it('numbers the files by their first marker in the text', () => {
    const { notes, markersByOrdinal } = buildReportAttachedFileNotes(
      [
        buildTiedPointer(1, ANNEX_URL, ANNEX_FILE, 2, 'Annex 1'),
        buildTiedPointer(2, SIM_ANN_URL, SIM_ANN_FILE, 1),
      ],
      [
        buildSpeech(1, VERNACULAR_REFERENCE),
        buildSpeech(2, '[Please refer to Annex 1.]'),
      ],
      SITTING_DATE
    )

    expect(notes.map((note) => note.url)).toEqual([SIM_ANN_URL, ANNEX_URL])
    expect(markersByOrdinal.get(1)?.map((marker) => marker.number)).toEqual([1])
    expect(markersByOrdinal.get(2)?.map((marker) => marker.number)).toEqual([2])
  })

  it('letters each marker of a file pointed to more than once', () => {
    const { notes, markersByOrdinal } = buildReportAttachedFileNotes(
      [
        buildTiedPointer(1, SIM_ANN_URL, SIM_ANN_FILE, 1),
        buildTiedPointer(2, ANNEX_URL, ANNEX_FILE, 2, 'Annex 1'),
        buildTiedPointer(3, SIM_ANN_URL, SIM_ANN_FILE, 3),
      ],
      [
        buildSpeech(1, VERNACULAR_REFERENCE),
        buildSpeech(2, '[Please refer to Annex 1.]'),
        buildSpeech(3, VERNACULAR_REFERENCE),
      ],
      SITTING_DATE
    )

    expect(
      notes.map((note) => [note.number, note.hasMarker, note.refLetters])
    ).toEqual([
      [1, true, ['a', 'b']],
      [2, true, []],
    ])
    expect(
      [1, 2, 3].map((ordinal) =>
        markersByOrdinal
          .get(ordinal)
          ?.map((marker) => `${marker.number}${marker.refLetter}`)
      )
    ).toEqual([['1a'], ['2'], ['1b']])
  })

  it('lists a file with no marker after the marked ones, with no back link', () => {
    const { notes } = buildReportAttachedFileNotes(
      [
        buildTiedPointer(1, ANNEX_URL, ANNEX_FILE, null, 'Annex 1'),
        buildTiedPointer(2, SIM_ANN_URL, SIM_ANN_FILE, 1),
        buildTiedPointer(3, MALIKI_PART_1_URL, SIM_ANN_FILE, 9),
      ],
      [buildSpeech(1, VERNACULAR_REFERENCE)],
      SITTING_DATE
    )

    expect(
      notes.map((note) => [note.number, note.url, note.hasMarker])
    ).toEqual([
      [1, SIM_ANN_URL, true],
      [2, ANNEX_URL, false],
      [3, MALIKI_PART_1_URL, false],
    ])
  })

  it('leaves out a pointer tied to no file or with no address', () => {
    const { notes, markersByOrdinal } = buildReportAttachedFileNotes(
      [
        buildTiedPointer(1, SIM_ANN_URL, null, 1),
        buildTiedPointer(2, null, ANNEX_FILE, null),
        buildTiedPointer(3, ANNEX_URL, ANNEX_FILE, null),
      ],
      [buildSpeech(1, VERNACULAR_REFERENCE)],
      SITTING_DATE
    )

    expect(notes.map((note) => note.url)).toEqual([ANNEX_URL])
    expect(markersByOrdinal.size).toBe(0)
  })

  it('names the file when two files share a printed title and notes a failed check', () => {
    const { notes } = buildReportAttachedFileNotes(
      [
        buildPointer(
          1,
          MALIKI_PART_1_URL,
          buildFile(MALIKI_TITLE, MALIKI_PART_1_FILE_NAME),
          FAILED_CHECK_DATE
        ),
        buildPointer(
          2,
          MALIKI_PART_2_URL,
          buildFile(MALIKI_TITLE, MALIKI_PART_2_FILE_NAME)
        ),
        buildPointer(3, SIM_ANN_URL, SIM_ANN_FILE),
        buildPointer(4, SIM_ANN_URL, SIM_ANN_FILE),
      ],
      [],
      SITTING_DATE
    )

    expect(
      notes.map((note) => [note.fileName, note.failedCheckNoteText])
    ).toEqual([
      [MALIKI_PART_1_FILE_NAME, FAILED_CHECK_NOTE],
      [MALIKI_PART_2_FILE_NAME, null],
      [null, null],
    ])
  })

  it('lists nothing for a report before 10 September 2012', () => {
    const { notes, markersByOrdinal } = buildReportAttachedFileNotes(
      [buildTiedPointer(1, SIM_ANN_URL, SIM_ANN_FILE, 1)],
      [buildSpeech(1, VERNACULAR_REFERENCE)],
      '2012-09-09'
    )

    expect(notes).toEqual([])
    expect(markersByOrdinal.size).toBe(0)
  })
})

describe('buildSittingAttachedFileNotes', () => {
  it("numbers the files in the API's order and leaves out a file with no address", () => {
    const { notes } = buildSittingAttachedFileNotes(
      [
        buildSittingFile('Annex 1', 'Annex 1.pdf', ANNEX_URL),
        buildSittingFile('Vernacular Speech', 'vernacular-null', null),
        buildSittingFile(
          'Vernacular Speech by Ms Sim Ann',
          'Sim Ann.pdf',
          SIM_ANN_URL
        ),
      ],
      []
    )

    expect(notes.map((note) => [note.number, note.url])).toEqual([
      [1, ANNEX_URL],
      [2, SIM_ANN_URL],
    ])
  })

  it('marks each report once per file it points to, in note order', () => {
    const { notes, markersByReportSlug } = buildSittingAttachedFileNotes(
      [
        buildSittingFile('Annex 1', 'Annex 1.pdf', ANNEX_URL, null, [
          'budget-2',
          'budget-1',
          'budget-2',
        ]),
        buildSittingFile(
          'Vernacular Speech by Ms Sim Ann',
          'Sim Ann.pdf',
          SIM_ANN_URL,
          null,
          ['budget-2']
        ),
      ],
      ['budget-1', 'budget-2']
    )

    expect(notes.map((note) => note.refLetters)).toEqual([['a', 'b'], []])
    expect(
      ['budget-1', 'budget-2'].map((reportSlug) =>
        markersByReportSlug
          .get(reportSlug)
          ?.map((marker) => `${marker.number}${marker.refLetter}`)
      )
    ).toEqual([['1a'], ['1b', '2']])
  })

  it('gives a file that no listed report points to no back link', () => {
    const { notes, markersByReportSlug } = buildSittingAttachedFileNotes(
      [
        buildSittingFile('Annex 1', 'Annex 1.pdf', ANNEX_URL, null, [
          'budget-9',
        ]),
      ],
      ['budget-1']
    )

    expect(notes[0]).toMatchObject({ hasMarker: false, refLetters: [] })
    expect(markersByReportSlug.size).toBe(0)
  })

  it('names the file and notes a failed check on each of two files sharing a title', () => {
    const { notes } = buildSittingAttachedFileNotes(
      [
        buildSittingFile(
          MALIKI_TITLE,
          MALIKI_PART_1_FILE_NAME,
          MALIKI_PART_1_URL,
          FAILED_CHECK_DATE
        ),
        buildSittingFile(
          MALIKI_TITLE,
          MALIKI_PART_2_FILE_NAME,
          MALIKI_PART_2_URL,
          FAILED_CHECK_DATE
        ),
      ],
      []
    )

    expect(
      notes.map((note) => [note.fileName, note.failedCheckNoteText])
    ).toEqual([
      [MALIKI_PART_1_FILE_NAME, FAILED_CHECK_NOTE],
      [MALIKI_PART_2_FILE_NAME, FAILED_CHECK_NOTE],
    ])
  })
})

describe('splitTranscriptByLinksAndNoteMarkers', () => {
  const segments = parseTranscriptInline(
    'See _Vernacular Speech_ and the Report on Unnatural Deaths.'
  )
  const linkRange = { start: 30, end: 56, reportSlug: 'written-answer-1' }

  function buildMarker(position: number, number: number): TranscriptNoteMarker {
    return { position, number, refLetter: '' }
  }

  function describeParts(
    parts: ReturnType<typeof splitTranscriptByLinksAndNoteMarkers>
  ): string[] {
    return parts.map(
      (part) =>
        `${part.segments.map((segment) => segment.text).join('|')}${part.reportSlug === null ? '' : ' (link)'}${part.noteMarkers.map((marker) => ` [${marker.number}]`).join('')}`
    )
  }

  it('cuts the text at a marker and puts the marker after the words before it', () => {
    const parts = splitTranscriptByLinksAndNoteMarkers(
      parseTranscriptInline('Please refer to _Vernacular Speech_.'),
      [],
      [buildMarker(33, 1)]
    )

    expect(describeParts(parts)).toEqual([
      'Please refer to |Vernacular Speech [1]',
      '.',
    ])
    expect(parts[0].segments[1].kind).toBe(TranscriptSegmentKind.ITALIC)
  })

  it('puts a marker inside or at the end of a citation link after the link', () => {
    const parts = splitTranscriptByLinksAndNoteMarkers(
      segments,
      [linkRange],
      [buildMarker(21, 1), buildMarker(40, 2), buildMarker(56, 3)]
    )

    expect(describeParts(parts)).toEqual([
      'See |Vernacular Speech [1]',
      ' and the ',
      'Report on |Unnatural Deaths (link) [2] [3]',
      '.',
    ])
  })

  it('splits as the links alone do when there are no markers', () => {
    expect(
      describeParts(
        splitTranscriptByLinksAndNoteMarkers(segments, [linkRange], [])
      )
    ).toEqual([
      'See |Vernacular Speech| and the ',
      'Report on Unnatural Deaths (link)',
      '.',
    ])
  })
})
