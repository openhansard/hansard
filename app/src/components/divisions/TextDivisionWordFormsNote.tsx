import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { DIVISIONS_WORDS_INPUT_ID } from '@/constants/divisions/constants'
import { SEARCH_WORD_FORMS_NOTE } from '@/constants/search/constants'
import { Link } from '@tanstack/react-router'

function focusDivisionWords() {
  document.getElementById(DIVISIONS_WORDS_INPUT_ID)?.focus()
}

interface TextDivisionWordFormsNoteProps {
  exactWord: string | undefined
}

// The same note and link as TextWordFormsNote on Search, for the words in this page's own address
export function TextDivisionWordFormsNote({
  exactWord,
}: TextDivisionWordFormsNoteProps) {
  return (
    <p className="text-muted-foreground text-sm">
      {SEARCH_WORD_FORMS_NOTE}
      {exactWord !== undefined && (
        <>
          {' '}
          <Link
            to="/divisions"
            search={(previous) => ({ ...previous, title: `"${exactWord}"` })}
            onClick={focusDivisionWords}
            className={UNDERLINED_LINK_CLASS_NAME}
          >
            Search for the exact word &quot;{exactWord}&quot;
          </Link>
        </>
      )}
    </p>
  )
}
