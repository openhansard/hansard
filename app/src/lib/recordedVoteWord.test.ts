import { TranscriptSegmentKind } from '@/constants/reports/enums'
import {
  findRecordedVoteWord,
  splitAtRecordedVoteWord,
} from '@/lib/recordedVoteWord'
import { describe, expect, it } from 'vitest'

function getMarkedWord(text: string): string | null {
  const range = findRecordedVoteWord(text)
  if (range === null) return null
  return `${text.slice(0, range[0])}[${text.slice(...range)}]${text.slice(range[1])}`
}

describe('findRecordedVoteWord', () => {
  it.each([
    'Clerk, ring the division bells.',
    'I call for a Division, Sir.',
    'Ms Sylvia Lim, you have claimed a Division.',
    'Take a division.',
    'A Division will be taken to ascertain the votes.',
    'Will hon Members who support the Division, please rise in their places?',
    'Division taken: Ayes, 66; No, 1.',
    'Division.',
    'Division, Sir.',
  ])('marks the voting use in %s', (text) => {
    expect(findRecordedVoteWord(text)).not.toBeNull()
  })

  it.each([
    'The 32 electoral divisions will have to be revised.',
    'He heads the Crime Division of the police.',
    'A Division III officer may apply.',
    'It takes a division to raise a child.',
    'This would call for a division of labour.',
    'In no instance has the Division taken action.',
    'Division',
  ])('leaves %s', (text) => {
    expect(findRecordedVoteWord(text)).toBeNull()
  })

  it('marks only the first voting use in a paragraph', () => {
    expect(getMarkedWord('Ring the division bells. Take a division.')).toBe(
      'Ring the [division] bells. Take a division.'
    )
  })

  it('passes over another kind of division to reach a vote', () => {
    expect(
      getMarkedWord('We claim a Division I post. I claim a division.')
    ).toBe('We claim a Division I post. I claim a [division].')
  })
})

describe('splitAtRecordedVoteWord', () => {
  function buildParts(text: string, reportSlug: string | null) {
    const segments = [{ kind: TranscriptSegmentKind.TEXT, text }]
    return [{ segments, reportSlug, noteMarkers: [] }]
  }

  it('cuts the word and its punctuation out, keeping the text', () => {
    const { parts, wordSegment, tailSegment } = splitAtRecordedVoteWord(
      buildParts('I claim a division, Sir.', null)
    )
    expect(parts[0].segments.map((segment) => segment.text)).toEqual([
      'I claim a ',
      'division',
      ',',
      ' Sir.',
    ])
    expect(wordSegment?.text).toBe('division')
    expect(tailSegment?.text).toBe(',')
  })

  it('leaves a word inside a link', () => {
    const { wordSegment } = splitAtRecordedVoteWord(
      buildParts('Ring the division bells.', 'bill-1')
    )
    expect(wordSegment).toBeUndefined()
  })
})
