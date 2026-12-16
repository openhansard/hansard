import { splitByLostCharacters } from '@/lib/lostCharacters'
import { describe, expect, it } from 'vitest'

function getLostTexts(text: string): string[] {
  return splitByLostCharacters([{ text, isMarked: false }])
    .filter((segment) => segment.isLost)
    .map((segment) => segment.text)
}

describe('splitByLostCharacters', () => {
  it.each([
    ['from 23% to 22(r)%', ['(r)']],
    ['must register at 16«', ['«']],
    ['4ª%', ['ª']],
    ['7¬ per cent', ['¬']],
    ['2� and �', ['�', '�']],
    ['section 12(c)', []],
    ['12(C)', []],
    ['12(R)', []],
    ['30º', []],
    ['paragraph (r) and « ª ¬', []],
  ])('finds the lost characters in %s', (text, expectedLostTexts) => {
    expect(getLostTexts(text)).toEqual(expectedLostTexts)
  })

  it('keeps the text as printed', () => {
    expect(
      splitByLostCharacters([{ text: 'to 22(r)% now', isMarked: false }])
    ).toEqual([
      { text: 'to 22', isMarked: false, isLost: false },
      { text: '(r)', isMarked: false, isLost: true },
      { text: '% now', isMarked: false, isLost: false },
    ])
  })

  it('finds a mark whose digit ends the segment before it', () => {
    expect(
      splitByLostCharacters([
        { text: '22', isMarked: true },
        { text: '(r)%', isMarked: false },
      ])
    ).toEqual([
      { text: '22', isMarked: true, isLost: false },
      { text: '(r)', isMarked: false, isLost: true },
      { text: '%', isMarked: false, isLost: false },
    ])
  })

  it('leaves a highlighted segment whole', () => {
    expect(
      splitByLostCharacters([{ text: '16« and �', isMarked: true }])
    ).toEqual([{ text: '16« and �', isMarked: true, isLost: false }])
  })
})
