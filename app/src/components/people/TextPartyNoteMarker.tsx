import { LINK_CLASS_NAME } from '@/constants/constants'
import { getFootnoteRefId, getPartyNoteId } from '@/lib/utils'
import type { PartyNote } from '@/types/people/interfaces'

interface TextPartyNoteMarkerProps {
  partyNote: PartyNote | undefined
  refLetter?: string
}

export function TextPartyNoteMarker({
  partyNote,
  refLetter,
}: TextPartyNoteMarkerProps) {
  if (partyNote === undefined) return null

  const noteId = getPartyNoteId(partyNote.number)

  return (
    <sup className="ml-1 text-xs">
      <a
        id={getFootnoteRefId(noteId, refLetter)}
        href={`#${noteId}`}
        aria-label={`${partyNote.number}, party note`}
        className={LINK_CLASS_NAME}
      >
        {partyNote.number}
      </a>
    </sup>
  )
}
