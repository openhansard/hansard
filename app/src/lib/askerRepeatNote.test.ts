import type { AskerData, AskerRepeatData } from '@/api/reports/getReport'
import { RepeatKind } from '@/constants/reports/enums'
import { getAskerNote } from '@/lib/askerRepeatNote'
import { describe, expect, it } from 'vitest'

function buildAsker(repeatOf: AskerRepeatData[]): AskerData {
  return {
    person_id: 1,
    person_slug: 'a-member',
    person_name: 'A Member',
    printed_name: 'A Member',
    reader_person_name: '',
    repeat_of: repeatOf,
  }
}

function buildRepeat(kind: RepeatKind, slug: string): AskerRepeatData {
  return {
    kind,
    report_slug: slug,
    title: `Title of ${slug}`,
    sitting_date: '1974-03-18',
  }
}

describe('getAskerNote', () => {
  it('gives no note to an asker whose question counts here', () => {
    expect(getAskerNote(buildAsker([]), [])).toBeNull()
  })

  it('names the one report a question counts in', () => {
    const note = getAskerNote(
      buildAsker([buildRepeat(RepeatKind.DEFERRED, 'a')]),
      []
    )
    expect(note?.label).toBe('(counted in another report)')
    expect(note?.text).toBe(
      "This question was put off. This member's page counts it only in the report where it was answered."
    )
    expect(note?.links).toEqual([
      { reportSlug: 'a', label: 'Title of a, 18 March 1974' },
    ])
  })

  it('labels the link to the start of a continued exchange', () => {
    const note = getAskerNote(
      buildAsker([buildRepeat(RepeatKind.CONTINUED, 'a')]),
      []
    )
    expect(note?.links[0].label).toBe('Start of the exchange, 18 March 1974')
  })

  it('shows one lead and a link per report for several reports', () => {
    const note = getAskerNote(
      buildAsker([
        buildRepeat(RepeatKind.DEFERRED, 'a'),
        buildRepeat(RepeatKind.DEFERRED, 'b'),
      ]),
      []
    )
    expect(note?.label).toBe('(counted in other reports)')
    expect(note?.text).toBe(
      "These questions were put off. This member's page counts them only in the reports where they were answered."
    )
    expect(note?.links.map((link) => link.reportSlug)).toEqual(['a', 'b'])
  })

  it('uses a general note when several reports mix repeat kinds', () => {
    const note = getAskerNote(
      buildAsker([
        buildRepeat(RepeatKind.DEFERRED, 'a'),
        buildRepeat(RepeatKind.CONTINUED, 'b'),
      ]),
      []
    )
    expect(note?.label).toBe('(counted in other reports)')
    expect(note?.text).toBe(
      "These questions also appear in other reports. This member's page counts them only in those reports."
    )
    expect(note?.links.map((link) => link.reportSlug)).toEqual(['a', 'b'])
  })

  it('notes the rest of the exchange on the counted first half', () => {
    const note = getAskerNote(buildAsker([]), [
      { report_slug: 'b', title: 'Second half', sitting_date: '2020-01-06' },
    ])
    expect(note?.label).toBe('(continued in another report)')
    expect(note?.links).toEqual([
      { reportSlug: 'b', label: 'Rest of the exchange, 6 January 2020' },
    ])
  })
})
