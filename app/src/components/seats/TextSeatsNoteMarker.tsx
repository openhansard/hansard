import { LINK_CLASS_NAME } from '@/constants/constants'
import { SEATS_NOTE_NUMBER } from '@/constants/seats/constants'
import { getFootnoteRefId, getSeatsNoteId } from '@/lib/utils'

export function TextSeatsNoteMarker() {
  const noteId = getSeatsNoteId(SEATS_NOTE_NUMBER)

  return (
    <sup className="ml-1 text-xs">
      <a
        id={getFootnoteRefId(noteId)}
        href={`#${noteId}`}
        aria-label={`${SEATS_NOTE_NUMBER}, note`}
        className={LINK_CLASS_NAME}
      >
        {SEATS_NOTE_NUMBER}
      </a>
    </sup>
  )
}
