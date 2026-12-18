import { LOST_CHARACTER_CONTEXT_LENGTH } from '@/constants/lostCharacterNotes/constants'
import { LostCharacterNoteSource } from '@/constants/lostCharacterNotes/enums'
import readings from '@/constants/lostCharacterNotes/readings.json'
import {
  buildLostCharacterNotes,
  splitLostCharacterNotesBySegment,
} from '@/lib/lostCharacterNotes'
import type { LostCharacterReading } from '@/types/reports/interfaces'
import { describe, expect, it } from 'vitest'

const REVERTED_NOTE_START =
  "Parliament's copy of this report lost a character here. Before 18 December 2026, this site showed"
const REVERTED_NOTE_END =
  "as a likely reading, but the true character isn't known."
const SITTING_NOTE_START =
  "Parliament's copy of this report lost a character here. Parliament's copy of the whole sitting shows"
const SITTING_NOTE_END = 'in the same passage.'

const TRANSCRIPT = 'works are "piecemeal�? in nature, and do not enjoy a lot'
const QUOTE_READING: LostCharacterReading = {
  before: 'works are "piecemeal',
  after: '? in nature, and do ',
  reading: '”',
  source: LostCharacterNoteSource.REVERTED_READING,
}

describe('buildLostCharacterNotes', () => {
  it('says which reading the site showed before 18 December 2026, case A', () => {
    expect(buildLostCharacterNotes(TRANSCRIPT, [QUOTE_READING])).toEqual([
      `${REVERTED_NOTE_START} ” ${REVERTED_NOTE_END}`,
    ])
  })

  it('shows a pound sign as itself and quotes a letter, case A', () => {
    const poundReading: LostCharacterReading = {
      before: 'a fine of ',
      after: '500 was paid',
      reading: '£',
      source: LostCharacterNoteSource.REVERTED_READING,
    }
    const letterReading: LostCharacterReading = {
      before: 'entrep',
      after: 't economy',
      reading: 'ô',
      source: LostCharacterNoteSource.REVERTED_READING,
    }
    expect(
      buildLostCharacterNotes('a fine of �500 was paid', [poundReading])
    ).toEqual([`${REVERTED_NOTE_START} £ ${REVERTED_NOTE_END}`])
    expect(
      buildLostCharacterNotes('entrep�t economy', [letterReading])
    ).toEqual([`${REVERTED_NOTE_START} "ô" ${REVERTED_NOTE_END}`])
  })

  it('names the fraction the sitting copy shows, case B', () => {
    const fractionReading: LostCharacterReading = {
      before: ' that makes 39',
      after: ' hours. Out of that',
      reading: '½',
      source: LostCharacterNoteSource.SITTING_COPY,
    }
    expect(
      buildLostCharacterNotes(' that makes 39� hours. Out of that', [
        fractionReading,
      ])
    ).toEqual([`${SITTING_NOTE_START} ½ ${SITTING_NOTE_END}`])
  })

  it('gives a mark with no reading no note of its own, so it keeps the current note, case C', () => {
    expect(buildLostCharacterNotes('from 4� to 5�%', [])).toEqual([
      undefined,
      undefined,
    ])
  })

  it('gives no note of its own while the report has no readings', () => {
    expect(buildLostCharacterNotes(TRANSCRIPT, undefined)).toEqual([undefined])
  })

  it('falls back to the current note when Parliament has revised the text beside the mark, the fallback', () => {
    expect(
      buildLostCharacterNotes(
        'works are "piecemeal�? in nature, and do not enjoy',
        [{ ...QUOTE_READING, after: '? in nature, and does ' }]
      )
    ).toEqual([undefined])
    expect(
      buildLostCharacterNotes(
        'works were "piecemeal�? in nature, and do not enjoy',
        [QUOTE_READING]
      )
    ).toEqual([undefined])
  })

  it('gives each mark of one paragraph its own note, in order', () => {
    const fractionReading: LostCharacterReading = {
      before: 'Primary II, 1',
      after: '; Primary V, 1�; Pri',
      reading: '½',
      source: LostCharacterNoteSource.SITTING_COPY,
    }
    expect(
      buildLostCharacterNotes('Primary II, 1�; Primary V, 1�; Primary VI', [
        fractionReading,
      ])
    ).toEqual([`${SITTING_NOTE_START} ½ ${SITTING_NOTE_END}`, undefined])
  })

  it('finds a mark that sits at the start of the text', () => {
    const reading: LostCharacterReading = {
      before: '',
      after: ' hour a day',
      reading: '½',
      source: LostCharacterNoteSource.SITTING_COPY,
    }
    expect(buildLostCharacterNotes('� hour a day', [reading])).toEqual([
      `${SITTING_NOTE_START} ½ ${SITTING_NOTE_END}`,
    ])
  })

  it('returns no notes for text with no mark', () => {
    expect(
      buildLostCharacterNotes('a plain paragraph', [QUOTE_READING])
    ).toEqual([])
  })
})

describe('splitLostCharacterNotesBySegment', () => {
  it('hands each segment the notes of the marks it holds', () => {
    expect(
      splitLostCharacterNotesBySegment(['a�b', 'plain', '�c�'], ['x', 'y', 'z'])
    ).toEqual([['x'], [], ['y', 'z']])
  })

  it('hands out no notes when the segments hold a different number of marks', () => {
    expect(splitLostCharacterNotesBySegment(['a�b', 'c'], ['x', 'y'])).toEqual([
      [],
      [],
    ])
  })
})

describe('the stored readings', () => {
  it('each name one character, a known source and contexts no longer than the window', () => {
    const entries = Object.values(readings).flat()
    expect(entries.length).toBeGreaterThan(0)
    for (const entry of entries) {
      expect(entry.reading).toHaveLength(1)
      expect(Object.values(LostCharacterNoteSource)).toContain(entry.source)
      expect(entry.before.length).toBeLessThanOrEqual(
        LOST_CHARACTER_CONTEXT_LENGTH
      )
      expect(entry.after.length).toBeLessThanOrEqual(
        LOST_CHARACTER_CONTEXT_LENGTH
      )
    }
  })
})
