import {
  ATTACHED_FILE_NOTE_MARKER_NAME,
  LINK_CLASS_NAME,
} from '@/constants/constants'
import type { AttachedFileNoteMarker } from '@/lib/attachedFiles'
import { getAttachedFileNoteId } from '@/lib/attachedFiles'
import { getFootnoteRefId } from '@/lib/utils'
import { Fragment } from 'react'

interface TextAttachedFileNoteMarkersProps {
  markers: AttachedFileNoteMarker[]
}

// A run of markers holds no spaces, so a report row pointing to many files
// would not wrap at all. The line may break between two markers, never before
// the first, which stays on its word.
export function TextAttachedFileNoteMarkers({
  markers,
}: TextAttachedFileNoteMarkersProps) {
  return markers.map((marker, index) => {
    const noteId = getAttachedFileNoteId(marker.number)
    return (
      <Fragment key={`${marker.number}${marker.refLetter}`}>
        {index > 0 && <wbr />}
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
      </Fragment>
    )
  })
}
