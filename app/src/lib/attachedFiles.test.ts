import type {
  AttachedFileData,
  AttachedFilePointerData,
} from '@/api/reports/getReportAttachedFiles'
import type { SittingAttachedFileData } from '@/api/sittings/getSittingAttachedFiles'
import {
  buildAttachedFileFailedCheckNote,
  buildReportAttachedFileLines,
  buildSittingAttachedFileLines,
  canListAttachedFiles,
} from '@/lib/attachedFiles'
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

function buildSittingFile(
  printedTitle: string,
  fileName: string,
  url: string | null,
  failedCheckDate: string | null = null
): SittingAttachedFileData {
  return {
    ...buildFile(printedTitle, fileName),
    url,
    failed_check_date: failedCheckDate,
    pointers: [],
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
