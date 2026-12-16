import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import { MARK_CLASS_NAME } from '@/constants/constants'
import { LOST_CHARACTER_DEFINITION } from '@/constants/reports/constants'
import type { HighlightSegment } from '@/lib/highlight'
import { splitByHighlight } from '@/lib/highlight'
import { splitByLostCharacters } from '@/lib/lostCharacters'

interface TextHighlightedProps {
  text: string
  pattern: RegExp | undefined
}

interface TextHighlightSegmentsProps {
  segments: HighlightSegment[]
}

export function TextHighlightSegments({
  segments,
}: TextHighlightSegmentsProps) {
  const parts = splitByLostCharacters(segments)
  // NOTE: plain text when there is nothing to mark. The People list renders about 2,000 of these, and wrapping each in spans made up half the page's elements.
  if (parts.every((part) => !part.isMarked && !part.isLost)) {
    return segments.map((segment) => segment.text).join('')
  }
  return parts.map((part, index) => {
    if (part.isMarked) {
      return (
        <mark key={index} className={MARK_CLASS_NAME}>
          {part.text}
        </mark>
      )
    }
    if (part.isLost) {
      return (
        <PopoverDefinition key={index} definition={LOST_CHARACTER_DEFINITION}>
          <span className={DEFINED_TERM_CLASS_NAME}>{part.text}</span>
        </PopoverDefinition>
      )
    }
    return <span key={index}>{part.text}</span>
  })
}

export function TextHighlighted({ text, pattern }: TextHighlightedProps) {
  return <TextHighlightSegments segments={splitByHighlight(text, pattern)} />
}
