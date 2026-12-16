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
  snippet: string
}

// NOTE: the lost-character buttons sit above the link that covers the whole card, with room around them, so a tap on or near one opens its note.
const SNIPPET_CLASS_NAME =
  'text-sm [&_button]:relative [&_button]:z-10 [&_button]:after:absolute [&_button]:after:-inset-x-2 [&_button]:after:-inset-y-1'

export function SnippetHighlighted({ snippet }: SnippetHighlightedProps) {
  return (
    <p className={SNIPPET_CLASS_NAME}>
      <TextHighlightSegments segments={parseSnippetSegments(snippet)} />
    </p>
  )
}
