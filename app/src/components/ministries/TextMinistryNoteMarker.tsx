import { LINK_CLASS_NAME } from '@/constants/constants'
import type { MinistryFootnote } from '@/lib/ministries'
import {
  formatMinistryNoteMarkerName,
  getMinistryNoteId,
} from '@/lib/ministries'
import { cn, getFootnoteRefId } from '@/lib/utils'

// Grows the tap area to 24 px square (WCAG 2.2 SC 2.5.8) and cancels the growth
// with negative margins, so the number and the line around it do not move. It
// grows to the right, not the left, so it stays clear of the entry's link.
const NOTE_MARKER_TAP_AREA_CLASS_NAME =
  '-my-3 -mr-4 -ml-1 inline-block pr-4 pl-1 leading-6'

interface TextMinistryNoteMarkerProps {
  footnote: MinistryFootnote
}

export function TextMinistryNoteMarker({
  footnote,
}: TextMinistryNoteMarkerProps) {
  const noteId = getMinistryNoteId(footnote.number)

  return (
    <sup className="ml-1 text-xs">
      <a
        id={getFootnoteRefId(noteId)}
        href={`#${noteId}`}
        aria-label={formatMinistryNoteMarkerName(
          footnote.number,
          footnote.entry.name
        )}
        className={cn(LINK_CLASS_NAME, NOTE_MARKER_TAP_AREA_CLASS_NAME)}
      >
        {footnote.number}
      </a>
    </sup>
  )
}
