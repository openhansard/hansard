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
import type { LostCharacterSegment } from '@/lib/lostCharacters'
import { groupByUnbrokenRun, splitByLostCharacters } from '@/lib/lostCharacters'

interface TextHighlightedProps {
  text: string
  pattern: RegExp | undefined
}

interface TextHighlightSegmentsProps {
  segments: HighlightSegment[]
  lostCharacterNotes?: (string | undefined)[]
}

function renderSegment(
  segment: LostCharacterSegment,
  index: number,
  definition: string
) {
  if (segment.isMarked) {
    return (
      <mark key={index} className={MARK_CLASS_NAME}>
        {segment.text}
      </mark>
    )
  }
  if (segment.isLost) {
    return (
      // NOTE: inline-block, because copied text gets a line break on either side of an inline-flex button.
      <PopoverDefinition
        key={index}
        definition={definition}
        className="inline-block"
      >
        <span className={DEFINED_TERM_CLASS_NAME}>{segment.text}</span>
      </PopoverDefinition>
    )
  }
  return <span key={index}>{segment.text}</span>
}

export function TextHighlightSegments({
  segments,
  lostCharacterNotes = [],
}: TextHighlightSegmentsProps) {
  const parts = splitByLostCharacters(segments)
  let markIndex = 0
  function renderPart(part: LostCharacterSegment, index: number) {
    const note =
      part.text === LOST_CHARACTER ? lostCharacterNotes[markIndex] : undefined
    // NOTE: counted here, not by a shared helper, because importing the lazy note module would pull it into the first-load bundle.
    markIndex += part.text.split(LOST_CHARACTER).length - 1
    return renderSegment(part, index, note ?? LOST_CHARACTER_DEFINITION)
  }
  // NOTE: plain text when there is nothing to mark. The People list renders about 2,000 of these, and wrapping each in spans made up half the page's elements.
  if (parts.every((part) => !part.isMarked && !part.isLost)) {
    return segments.map((segment) => segment.text).join('')
  }
  return groupByUnbrokenRun(parts).map((run, index) =>
    run.length === 1 ? (
      renderPart(run[0], index)
    ) : (
      <span key={index} className="whitespace-nowrap">
        {run.map(renderPart)}
      </span>
    )
  )
}

export function TextHighlighted({ text, pattern }: TextHighlightedProps) {
  return <TextHighlightSegments segments={splitByHighlight(text, pattern)} />
}
