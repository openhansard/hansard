import { LINK_CLASS_NAME } from '@/constants/constants'
import type { MinistryFootnote } from '@/lib/ministries'
import {
  formatMinistryNoteMarkerName,
  getMinistryNoteId,
} from '@/lib/ministries'
import { getFootnoteRefId } from '@/lib/utils'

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
        className={LINK_CLASS_NAME}
      >
        {footnote.number}
      </a>
    </sup>
  )
}
