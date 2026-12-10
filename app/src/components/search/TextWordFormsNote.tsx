import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import {
  SEARCH_WORD_FORMS_NOTE,
  SEARCH_WORDS_INPUT_ID,
} from '@/constants/search/constants'
import { Link } from '@tanstack/react-router'

function focusSearchWords() {
  document.getElementById(SEARCH_WORDS_INPUT_ID)?.focus()
}

interface TextWordFormsNoteProps {
  exactWord: string | undefined
}

export function TextWordFormsNote({ exactWord }: TextWordFormsNoteProps) {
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
            Search for the exact word &quot;{exactWord}&quot;
          </Link>
        </>
      )}
    </p>
  )
}
