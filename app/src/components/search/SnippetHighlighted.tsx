import { TextHighlightSegments } from '@/components/reports/TextHighlighted'
import {
  SNIPPET_MARK_END,
  SNIPPET_MARK_START,
} from '@/constants/search/constants'
import type { HighlightSegment } from '@/lib/highlight'

function parseSnippetSegments(snippet: string): HighlightSegment[] {
  const [leading, ...markedParts] = snippet.split(SNIPPET_MARK_START)
  const segments: HighlightSegment[] = [{ text: leading, isMarked: false }]
  for (const part of markedParts) {
    const [marked, ...rest] = part.split(SNIPPET_MARK_END)
    segments.push({ text: marked, isMarked: true })
    segments.push({ text: rest.join(SNIPPET_MARK_END), isMarked: false })
  }
  return segments.filter((segment) => segment.text !== '')
}

interface SnippetHighlightedProps {
  id: string
  snippet: string
}

export function SnippetHighlighted({ id, snippet }: SnippetHighlightedProps) {
  return (
    // NOTE: the lost-character buttons sit above the link that covers the whole card, so a tap on one opens its note.
    <p id={id} className="text-sm [&_button]:relative [&_button]:z-10">
      <TextHighlightSegments segments={parseSnippetSegments(snippet)} />
    </p>
  )
}
