import { buildTextChangeNoticeText } from '@/lib/textChangeNotice'
import { describe, expect, it } from 'vitest'

describe('buildTextChangeNoticeText', () => {
  it('dates the note in the sitting date format', () => {
    expect(buildTextChangeNoticeText('2026-12-10')).toBe(
      'Parliament changed this report on its website, and the text below shows the updated version. This site first saw the change on 10 December 2026.'
    )
  })

  it('gives a single-digit day no leading zero', () => {
    expect(buildTextChangeNoticeText('2027-01-03')).toBe(
      'Parliament changed this report on its website, and the text below shows the updated version. This site first saw the change on 3 January 2027.'
    )
  })
})
