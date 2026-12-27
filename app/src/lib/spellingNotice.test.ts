import {
  getAbsentWordsNotice,
  getAddedSpellingsNotice,
} from '@/lib/spellingNotice'
import { describe, expect, it } from 'vitest'

function addedForm(
  typed_word: string,
  added_form: string,
  is_added_form_more_common = true
) {
  return { typed_word, added_form, is_added_form_more_common }
}

function absentWord(typed_word: string, suggested_word: string | null) {
  return { typed_word, suggested_word }
}

describe('getAddedSpellingsNotice', () => {
  it('names the added spelling and links the search with the typed word quoted', () => {
    expect(
      getAddedSpellingsNotice('labor shortage', [addedForm('labor', 'labour')])
    ).toEqual({
      note: 'This search also looked for "labour".',
      linkLabel: 'Search with the exact word "labor"',
      linkWords: '"labor" shortage',
    })
  })

  it('names two added spellings', () => {
    expect(
      getAddedSpellingsNotice('neighborhood center', [
        addedForm('neighborhood', 'neighbourhood'),
        addedForm('center', 'centre'),
      ])
    ).toEqual({
      note: 'This search also looked for "neighbourhood" and "centre".',
      linkLabel: 'Search with the exact words "neighborhood" and "center"',
      linkWords: '"neighborhood" "center"',
    })
  })

  it('leaves out a spelling the record holds less than the typed one', () => {
    expect(
      getAddedSpellingsNotice('labour centre', [
        addedForm('labour', 'labor', false),
        addedForm('centre', 'center', false),
      ])
    ).toBeUndefined()
  })
})

describe('getAbsentWordsNotice', () => {
  it('offers a one-word search its suggestion', () => {
    expect(
      getAbsentWordsNotice('happyness', [absentWord('happyness', 'happiness')])
    ).toEqual({
      absentPhrase: '"happyness"',
      suggestion: {
        linkLabel: 'Search "happiness"',
        linkWords: 'happiness',
      },
    })
  })

  it('keeps the other words of a longer search', () => {
    expect(
      getAbsentWordsNotice('quarentine hotel stays', [
        absentWord('quarentine', 'quarantine'),
      ])?.suggestion
    ).toEqual({
      linkLabel: 'Search with "quarantine"',
      linkWords: 'quarantine hotel stays',
    })
  })

  it('names two absent words and suggests both', () => {
    expect(
      getAbsentWordsNotice('quarentine guidence', [
        absentWord('quarentine', 'quarantine'),
        absentWord('guidence', 'guidance'),
      ])
    ).toEqual({
      absentPhrase: '"quarentine" or "guidence"',
      suggestion: {
        linkLabel: 'Search with "quarantine" and "guidance"',
        linkWords: 'quarantine guidance',
      },
    })
  })

  it('names a word with no suggestion and offers no link', () => {
    expect(
      getAbsentWordsNotice('quokka', [absentWord('quokka', null)])
    ).toEqual({ absentPhrase: '"quokka"' })
  })

  it('says nothing when no word is absent', () => {
    expect(getAbsentWordsNotice('hotel stays', [])).toBeUndefined()
  })
})
