import { LinkSearchNote } from '@/components/search/LinkSearchNote'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import {
  EXACT_WORD_LINK_LABEL,
  SEARCH_WORD_FORMS_NOTE,
  SEARCH_WORDS_INPUT_ID,
} from '@/constants/search/constants'
import type { AddedSpellingsNotice } from '@/lib/spellingNotice'
import { Link } from '@tanstack/react-router'

function focusSearchWords() {
  document.getElementById(SEARCH_WORDS_INPUT_ID)?.focus()
}

interface TextWordFormsNoteProps {
  exactWord: string | undefined
  addedSpellingsNotice?: AddedSpellingsNotice
}

export function TextWordFormsNote({
  exactWord,
  addedSpellingsNotice,
}: TextWordFormsNoteProps) {
  if (addedSpellingsNotice !== undefined) {
    const { note, linkLabel, linkWords } = addedSpellingsNotice
    return (
      <p className="text-muted-foreground text-sm">
        {note}{' '}
        <LinkSearchNote linkLabel={linkLabel} linkSearch={{ q: linkWords }} />
      </p>
    )
  }
  return (
    <p className="text-muted-foreground text-sm">
      {SEARCH_WORD_FORMS_NOTE}
      {exactWord !== undefined && (
        <>
          {' '}
          <Link
            to="/search"
            search={(previous) => ({ ...previous, q: `"${exactWord}"` })}
            onClick={focusSearchWords}
            className={UNDERLINED_LINK_CLASS_NAME}
          >
            {EXACT_WORD_LINK_LABEL} &quot;{exactWord}&quot;
          </Link>
        </>
      )}
    </p>
  )
}
