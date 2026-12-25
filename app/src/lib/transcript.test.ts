import { SpeechKind } from '@/constants/reports/enums'
import { hasQuestionPutNote, isQuestionPutAgreedLine } from '@/lib/transcript'
import { describe, expect, it } from 'vitest'

describe('isQuestionPutAgreedLine', () => {
  it.each([
    'Question put, and agreed to.',
    'Question put and agreed to.',
    'Question put, and agreed to,',
    '  Question put, and agreed to.  ',
    'Original Question put, and agreed to.',
    'Original question put, and agreed to.',
    'Question put, agreed to.',
    'Main Question put, and agreed to.',
    'Question on the Motion put, and agreed to.',
    'Question for Third Reading put, and agreed to.',
    'Original Question, as amended, put, and agreed to.',
    'Original Question, as amended put and agreed to.',
    'Main Question, as amended, put, and agreed to.',
    'Question, as amended, put and agreed to.',
  ])('matches %j', (transcript) => {
    expect(isQuestionPutAgreedLine(transcript)).toBe(true)
  })

  it.each([
    'With the consent of Mr Speaker and the general assent of Members present, question put and agreed to.',
    'Question put, and negatived.',
    'Question put.',
    'Question, "That the words proposed to be left out, be left out", put and agreed to.',
  ])('does not match %j', (transcript) => {
    expect(isQuestionPutAgreedLine(transcript)).toBe(false)
  })
})

describe('hasQuestionPutNote', () => {
  const agreedLine = {
    kind: SpeechKind.PROCEDURAL,
    transcript: 'Question put, and agreed to.',
  }

  it('hides the note on the line that follows a vote count, as in bill-707 paragraph 16', () => {
    expect(hasQuestionPutNote(agreedLine, 15, new Set([15, 30]))).toBe(false)
  })

  it('shows the note on an ordinary line', () => {
    expect(hasQuestionPutNote(agreedLine, 6, new Set([15, 30]))).toBe(true)
  })
})
