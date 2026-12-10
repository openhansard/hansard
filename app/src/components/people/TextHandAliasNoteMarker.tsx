import { LINK_CLASS_NAME } from '@/constants/constants'
import { HAND_ALIAS_NOTE_ID } from '@/constants/people/constants'
import { getFootnoteRefId } from '@/lib/utils'

interface TextHandAliasNoteMarkerProps {
  number: number
}

export function TextHandAliasNoteMarker({
  number,
}: TextHandAliasNoteMarkerProps) {
  return (
    <sup className="ml-1 text-xs">
      <a
        id={getFootnoteRefId(HAND_ALIAS_NOTE_ID)}
        href={`#${HAND_ALIAS_NOTE_ID}`}
        aria-label={`${number}, linked name note`}
        className={LINK_CLASS_NAME}
      >
        {number}
      </a>
    </sup>
  )
}
