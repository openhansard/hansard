import { LINK_CLASS_NAME } from '@/constants/constants'
import { getFootnoteRefId } from '@/lib/utils'

interface TextAssemblyNoteMarkerProps {
  noteId: string
  number: number
  refLetter?: string
}

export function TextAssemblyNoteMarker({
  noteId,
  number,
  refLetter,
}: TextAssemblyNoteMarkerProps) {
  return (
    <sup className="ml-1 text-xs">
      <a
        id={getFootnoteRefId(noteId, refLetter)}
        href={`#${noteId}`}
        aria-label={`${number}, Assembly note`}
        className={LINK_CLASS_NAME}
      >
        {number}
      </a>
    </sup>
  )
}
