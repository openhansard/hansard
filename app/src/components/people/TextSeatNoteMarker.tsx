import { LINK_CLASS_NAME } from '@/constants/constants'
import { SEAT_NOTE_ID } from '@/constants/people/constants'
import { getFootnoteRefId } from '@/lib/utils'

interface TextSeatNoteMarkerProps {
  number: number
  refLetter?: string
}

export function TextSeatNoteMarker({
  number,
  refLetter,
}: TextSeatNoteMarkerProps) {
  return (
    <sup className="ml-1 text-xs">
      <a
        id={getFootnoteRefId(SEAT_NOTE_ID, refLetter)}
        href={`#${SEAT_NOTE_ID}`}
        aria-label={`${number}, seat note`}
        className={LINK_CLASS_NAME}
      >
        {number}
      </a>
    </sup>
  )
}
