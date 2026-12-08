import {
  FOOTNOTE_BACK_LINK_NAME,
  LINK_CLASS_NAME,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { getFootnoteRefId } from '@/lib/utils'
import { Fragment } from 'react'

interface LinkFootnoteBackProps {
  noteId: string
  refLetters?: string[]
}

export function LinkFootnoteBack({
  noteId,
  refLetters = [],
}: LinkFootnoteBackProps) {
  if (refLetters.length === 0) {
    return (
      <a
        href={`#${getFootnoteRefId(noteId)}`}
        aria-label={FOOTNOTE_BACK_LINK_NAME}
        className={UNDERLINED_LINK_CLASS_NAME}
      >
        ^
      </a>
    )
  }

  return (
    <>
      ^{' '}
      <sup className="text-xs italic">
        {refLetters.map((refLetter, index) => (
          <Fragment key={refLetter}>
            {index > 0 && ' '}
            <a
              href={`#${getFootnoteRefId(noteId, refLetter)}`}
              aria-label={`${FOOTNOTE_BACK_LINK_NAME}, ${index + 1} of ${refLetters.length}`}
              className={LINK_CLASS_NAME}
            >
              {refLetter}
            </a>
          </Fragment>
        ))}
      </sup>
    </>
  )
}
