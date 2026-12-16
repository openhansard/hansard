import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import { MARK_CLASS_NAME } from '@/constants/constants'
import {
  LOST_CHARACTER,
  LOST_CHARACTER_DEFINITION,
} from '@/constants/reports/constants'
import type { HighlightSegment } from '@/lib/highlight'
import { splitByHighlight } from '@/lib/highlight'

interface TextHighlightedProps {
  text: string
  pattern: RegExp | undefined
}

function renderLostCharacters(text: string) {
  return text.split(LOST_CHARACTER).map((part, index) => (
    <span key={index}>
      {index > 0 && (
        <PopoverDefinition definition={LOST_CHARACTER_DEFINITION}>
          <span className={DEFINED_TERM_CLASS_NAME}>{LOST_CHARACTER}</span>
        </PopoverDefinition>
      )}
      {part}
    </span>
  ))
}

interface TextHighlightSegmentsProps {
  segments: HighlightSegment[]
}

export function TextHighlightSegments({
  segments,
}: TextHighlightSegmentsProps) {
  // NOTE: plain text when there is nothing to mark. The People list renders about 2,000 of these, and wrapping each in two spans made up half the page's elements.
  if (
    segments.every(
      (segment) => !segment.isMarked && !segment.text.includes(LOST_CHARACTER)
    )
  ) {
    return segments.map((segment) => segment.text).join('')
  }
  return segments.map((segment, index) =>
    segment.isMarked ? (
      <mark key={index} className={MARK_CLASS_NAME}>
        {segment.text}
      </mark>
    ) : (
      <span key={index}>{renderLostCharacters(segment.text)}</span>
    )
  )
}

export function TextHighlighted({ text, pattern }: TextHighlightedProps) {
  return <TextHighlightSegments segments={splitByHighlight(text, pattern)} />
}
