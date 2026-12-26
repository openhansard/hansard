import type { AddedFormData } from '@/api/search/getSearchSpeeches'
import {
  ADDED_SPELLINGS_NOTE_START,
  EXACT_WORD_LINK_LABEL,
  EXACT_WORDS_LINK_LABEL,
} from '@/constants/search/constants'
import { replaceUnquotedWords } from '@/lib/searchQuery'

export interface SearchWordsLink {
  linkLabel: string
  linkWords: string
}

export interface AddedSpellingsNotice extends SearchWordsLink {
  note: string
}

function quoteWords(words: string[], joiner: string): string {
  return words.map((word) => `"${word}"`).join(joiner)
}

// NOTE: the notice names a spelling only when more of the record holds it than the typed one, and otherwise the general line shows
export function getAddedSpellingsNotice(
  words: string,
  addedForms: AddedFormData[]
): AddedSpellingsNotice | undefined {
  const commonForms = addedForms.filter(
    (addedForm) => addedForm.is_added_form_more_common
  )
  if (commonForms.length === 0) return undefined
  const typedWords = commonForms.map((addedForm) => addedForm.typed_word)
  const linkLabel =
    typedWords.length > 1 ? EXACT_WORDS_LINK_LABEL : EXACT_WORD_LINK_LABEL
  const addedWords = commonForms.map((addedForm) => addedForm.added_form)
  return {
    note: `${ADDED_SPELLINGS_NOTE_START} ${quoteWords(addedWords, ' and ')}.`,
    linkLabel: `${linkLabel} ${quoteWords(typedWords, ' and ')}`,
    linkWords: replaceUnquotedWords(
      words,
      new Map(typedWords.map((word) => [word.toLowerCase(), `"${word}"`]))
    ),
  }
}
