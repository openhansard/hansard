import { buildTextChangeNoticeText } from '@/lib/textChangeNotice'
import { describe, expect, it } from 'vitest'

describe('buildTextChangeNoticeText', () => {
  it('dates the note in the sitting date format', () => {
    expect(buildTextChangeNoticeText('2026-12-10')).toBe(
      "This site first found a change in Parliament's copy on 10 December 2026."
    )
  })

  it('gives a single-digit day no leading zero', () => {
    expect(buildTextChangeNoticeText('2027-01-03')).toBe(
      "This site first found a change in Parliament's copy on 3 January 2027."
    )
  })
})
