import { LINK_CLASS_NAME } from '@/constants/constants'
import {
  SPELLING_NOTE_ID,
  SPELLING_NOTE_NUMBER,
} from '@/constants/people/constants'
import { getFootnoteRefId } from '@/lib/utils'

export function TextSpellingNoteMarker() {
  return (
    <sup className="ml-1 text-xs">
      <a
        id={getFootnoteRefId(SPELLING_NOTE_ID)}
        href={`#${SPELLING_NOTE_ID}`}
        aria-label={`${SPELLING_NOTE_NUMBER}, spelling note`}
        className={LINK_CLASS_NAME}
      >
        {SPELLING_NOTE_NUMBER}
      </a>
    </sup>
  )
}
