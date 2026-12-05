import {
  ATTACHED_FILE_NOTE_MARKER_NAME,
  LINK_CLASS_NAME,
} from '@/constants/constants'
import type { AttachedFileNoteMarker } from '@/lib/attachedFiles'
import { getAttachedFileNoteId } from '@/lib/attachedFiles'
import { getFootnoteRefId } from '@/lib/utils'

interface TextAttachedFileNoteMarkerProps {
  marker: AttachedFileNoteMarker
}

export function TextAttachedFileNoteMarker({
  marker,
}: TextAttachedFileNoteMarkerProps) {
  const noteId = getAttachedFileNoteId(marker.number)

  return (
    <sup className="ml-1 text-xs">
      <a
        id={getFootnoteRefId(noteId, marker.refLetter)}
        href={`#${noteId}`}
        aria-label={`${marker.number}, ${ATTACHED_FILE_NOTE_MARKER_NAME}`}
        className={LINK_CLASS_NAME}
      >
        {marker.number}
      </a>
    </sup>
  )
}
