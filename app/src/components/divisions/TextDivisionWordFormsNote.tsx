import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { DIVISIONS_WORDS_INPUT_ID } from '@/constants/divisions/constants'
import {
  EXACT_WORD_LINK_LABEL,
  SEARCH_WORD_FORMS_NOTE,
} from '@/constants/search/constants'
import type {
  AddedSpellingsNotice,
  SearchWordsLink,
} from '@/lib/spellingNotice'
import { Link } from '@tanstack/react-router'

function focusDivisionWords() {
  document.getElementById(DIVISIONS_WORDS_INPUT_ID)?.focus()
}

function getExactWordLink(
  exactWord: string | undefined
): SearchWordsLink | undefined {
  if (exactWord === undefined) return undefined
  const linkWords = `"${exactWord}"`
  return { linkLabel: `${EXACT_WORD_LINK_LABEL} ${linkWords}`, linkWords }
}

interface TextDivisionWordFormsNoteProps {
  exactWord: string | undefined
  addedSpellingsNotice: AddedSpellingsNotice | undefined
}

// The same notes and links as TextWordFormsNote on Search, for the words in this page's own address
export function TextDivisionWordFormsNote({
  exactWord,
  addedSpellingsNotice,
}: TextDivisionWordFormsNoteProps) {
  const wordsLink = addedSpellingsNotice ?? getExactWordLink(exactWord)
  return (
    <p className="text-muted-foreground text-sm">
      {addedSpellingsNotice?.note ?? SEARCH_WORD_FORMS_NOTE}
      {wordsLink && (
        <>
          {' '}
          <Link
            to="/divisions"
            search={(previous) => ({ ...previous, title: wordsLink.linkWords })}
            onClick={focusDivisionWords}
            className={UNDERLINED_LINK_CLASS_NAME}
          >
            {wordsLink.linkLabel}
          </Link>
        </>
      )}
    </p>
  )
}
