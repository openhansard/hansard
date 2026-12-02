import { LINK_CLASS_NAME } from '@/constants/constants'
import type { MinistryFootnote } from '@/lib/ministries'
import {
  formatMinistryNoteMarkerName,
  getMinistryNoteId,
  getMinistryNoteMarkerId,
} from '@/lib/ministries'

interface TextMinistryNoteMarkerProps {
  footnote: MinistryFootnote
}

export function TextMinistryNoteMarker({
  footnote,
}: TextMinistryNoteMarkerProps) {
  return (
    <sup className="ml-1 text-xs">
      <a
        id={getMinistryNoteMarkerId(footnote.number)}
        href={`#${getMinistryNoteId(footnote.number)}`}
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
