import { SnippetHighlighted } from '@/components/search/SnippetHighlighted'
import {
  SNIPPET_MARK_END,
  SNIPPET_MARK_START,
} from '@/constants/search/constants'
import { buildSpeechAnchorId, cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

function getSnippetText(snippet: string): string {
  return snippet
    .split(SNIPPET_MARK_START)
    .join('')
    .split(SNIPPET_MARK_END)
    .join('')
}

interface RowSpeechMatchProps {
  reportSlug: string
  ordinal: number
  speakerLabel: string
  snippet: string
  highlightWords: string | undefined
}

// NOTE: the snippet sits outside the link, because its lost-character buttons can't nest inside one. The link stretches over the card instead.
export function RowSpeechMatch({
  reportSlug,
  ordinal,
  speakerLabel,
  snippet,
  highlightWords,
}: RowSpeechMatchProps) {
  const hasSpeakerLabel = speakerLabel !== ''
  const link = (
    <Link
      to="/reports/$reportSlug"
      params={{ reportSlug }}
      search={{ hl: highlightWords }}
      hash={buildSpeechAnchorId(ordinal)}
      hashScrollIntoView={false}
      aria-label={`${speakerLabel} ${getSnippetText(snippet)}`.trim()}
      className={cn(
        'outline-hidden',
        hasSpeakerLabel
          ? 'after:absolute after:inset-0'
          : 'focus-visible:outline-ring absolute inset-0 rounded-sm focus-visible:outline-1 focus-visible:outline-offset-2 focus-visible:outline-solid'
      )}
    >
      {speakerLabel}
    </Link>
  )
  return (
    <li className="group relative flex flex-col gap-1">
      {hasSpeakerLabel ? (
        <p className="text-link has-focus-visible:decoration-ring font-semibold group-hover:underline has-focus-visible:underline">
          {link}
        </p>
      ) : (
        link
      )}
      <SnippetHighlighted snippet={snippet} />
    </li>
  )
}
