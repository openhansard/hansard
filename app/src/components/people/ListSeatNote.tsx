import { LinkFootnoteBack } from '@/components/layout/LinkFootnoteBack'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import {
  SEAT_NOTE_ID,
  TWICE_MARKED_REF_LETTERS,
} from '@/constants/people/constants'
import { formatSittingDate } from '@/lib/format'
import type { SeatNote } from '@/types/people/interfaces'
import { Link } from '@tanstack/react-router'

interface ListSeatNoteProps {
  seatNote: SeatNote
  isTwiceMarked: boolean
}

export function ListSeatNote({ seatNote, isTwiceMarked }: ListSeatNoteProps) {
  return (
    <li id={SEAT_NOTE_ID}>
      <p>
        <LinkFootnoteBack
          noteId={SEAT_NOTE_ID}
          refLetters={isTwiceMarked ? TWICE_MARKED_REF_LETTERS : []}
        />{' '}
        <span className="text-foreground">
          {`${formatSittingDate(seatNote.vacatedOn)}, ${seatNote.status}.`}
        </span>{' '}
        {seatNote.event} (
        <Link
          to="/reports/$reportSlug"
          params={{ reportSlug: seatNote.sourceReportSlug }}
          className={UNDERLINED_LINK_CLASS_NAME}
        >
          Hansard
        </Link>
        )
      </p>
    </li>
  )
}
