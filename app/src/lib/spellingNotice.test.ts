import { getAddedSpellingsNotice } from '@/lib/spellingNotice'
import { describe, expect, it } from 'vitest'

function addedForm(
  typed_word: string,
  added_form: string,
  is_added_form_more_common = true
) {
  return { typed_word, added_form, is_added_form_more_common }
}

describe('getAddedSpellingsNotice', () => {
  it('names the added spelling and links the search with the typed word quoted', () => {
    expect(
      getAddedSpellingsNotice('labor shortage', [addedForm('labor', 'labour')])
    ).toEqual({
      note: 'This search also looked for "labour".',
      linkLabel: 'Search for the exact word "labor"',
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
      linkLabel: 'Search for the exact words "neighborhood" and "center"',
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
