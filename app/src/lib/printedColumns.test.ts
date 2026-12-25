import type { SpeechData } from '@/api/reports/getReport'
import { hasPrintedColumns } from '@/lib/printedColumns'
import { describe, expect, it } from 'vitest'

function buildSpeech(columnStart: number | null): SpeechData {
  return {
    ordinal: 1,
    speaker_label: '',
    language_note: null,
    transcript: '',
    kind: null,
    person_id: null,
    person_slug: '',
    person_name: '',
    is_shared_role_credit: false,
    anchor: '',
    column_start: columnStart,
    column_note: null,
    column_suggested: null,
  }
}

describe('hasPrintedColumns', () => {
  it('is true when any paragraph has a column', () => {
    expect(hasPrintedColumns([buildSpeech(null), buildSpeech(12)])).toBe(true)
  })

  it('is false when no paragraph has a column', () => {
    expect(hasPrintedColumns([buildSpeech(null), buildSpeech(null)])).toBe(
      false
    )
  })

  it('is false for a report with no paragraphs', () => {
    expect(hasPrintedColumns([])).toBe(false)
  })

  it('is false before the report has loaded', () => {
    expect(hasPrintedColumns(undefined)).toBe(false)
  })
})
