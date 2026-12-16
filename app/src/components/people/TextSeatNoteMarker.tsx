import { LINK_CLASS_NAME } from '@/constants/constants'
import { getFootnoteRefId, getSeatNoteId } from '@/lib/utils'
import type { NumberedSeatNote } from '@/types/people/interfaces'

interface TextSeatNoteMarkerProps {
  seatNote: NumberedSeatNote | undefined
  refLetter?: string
}

export function TextSeatNoteMarker({
  seatNote,
  refLetter,
}: TextSeatNoteMarkerProps) {
  if (seatNote === undefined) return null

  const noteId = getSeatNoteId(seatNote.number)

  return (
    <sup className="ml-1 text-xs">
      <a
        id={getFootnoteRefId(noteId, refLetter)}
        href={`#${noteId}`}
        aria-label={`${seatNote.number}, seat note`}
        className={LINK_CLASS_NAME}
      >
        {seatNote.number}
      </a>
    </sup>
  )
}
