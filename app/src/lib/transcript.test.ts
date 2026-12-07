import { isQuestionPutAgreedLine } from '@/lib/transcript'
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
