import { LinkExternal } from '@/components/layout/LinkExternal'
import { LinkFootnoteBack } from '@/components/layout/LinkFootnoteBack'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { TWICE_MARKED_REF_LETTERS } from '@/constants/people/constants'
import { formatSittingDate, formatSourceUrlHost } from '@/lib/format'
import { getSeatNoteId, groupFootnoteFactsBySource } from '@/lib/utils'
import type { NumberedSeatNote, SeatEvent } from '@/types/people/interfaces'
import { Link } from '@tanstack/react-router'
import { Fragment } from 'react'

function getSeatEventSourceKey({ source }: SeatEvent): string {
  return 'url' in source ? source.url : source.reportSlug
}

interface ListSeatNoteProps {
  seatNote: NumberedSeatNote
  isTwiceMarked: boolean
}

export function ListSeatNote({ seatNote, isTwiceMarked }: ListSeatNoteProps) {
  const noteId = getSeatNoteId(seatNote.number)

  function renderSource({ source }: SeatEvent) {
    if ('url' in source) {
      return (
        <LinkExternal href={source.url}>
          {formatSourceUrlHost(source.url)}
        </LinkExternal>
      )
    }
    return (
      <Link
        to="/reports/$reportSlug"
        params={{ reportSlug: source.reportSlug }}
        className={UNDERLINED_LINK_CLASS_NAME}
      >
        Hansard
      </Link>
    )
  }

  function renderSourceRun(run: SeatEvent[]) {
    return run.map((seatEvent, index) => (
      <Fragment key={`${seatEvent.date}-${seatEvent.kind}`}>
        {' '}
        <span className="text-foreground">
          {`${formatSittingDate(seatEvent.date)}, ${seatEvent.status}.`}
        </span>{' '}
        {seatEvent.event}
        {index === run.length - 1 && <> ({renderSource(seatEvent)})</>}
      </Fragment>
    ))
  }

  return (
    <li id={noteId}>
      <p>
        <LinkFootnoteBack
          noteId={noteId}
          refLetters={isTwiceMarked ? TWICE_MARKED_REF_LETTERS : []}
        />
        {groupFootnoteFactsBySource(
          seatNote.events,
          getSeatEventSourceKey
        ).flatMap(renderSourceRun)}
      </p>
    </li>
  )
}
