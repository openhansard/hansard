import type {
  GetSearchSpeechesRequest,
  SpeechMatchData,
} from '@/api/search/getSearchSpeeches'
import { useGetSearchSpeechesByReport } from '@/api/search/getSearchSpeechesByReport'
import { SnippetHighlighted } from '@/components/search/SnippetHighlighted'
import { Button } from '@/components/ui/button'
import { Skeleton } from '@/components/ui/skeleton'
import { Spinner } from '@/components/ui/spinner'
import { NUMBER_LOCALE, SMALL_LINK_CLASS_NAME } from '@/constants/constants'
import {
  SNIPPET_MARK_END,
  SNIPPET_MARK_START,
  VISIBLE_SPEECH_MATCHES_PER_REPORT,
} from '@/constants/search/constants'
import { buildSpeechAnchorId, cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { RotateCw, TriangleAlert } from 'lucide-react'
import { useId, useState } from 'react'

const LOADING_ROW_COUNT = 2

function getSnippetText(snippet: string): string {
  return snippet
    .split(SNIPPET_MARK_START)
    .join('')
    .split(SNIPPET_MARK_END)
    .join('')
}

interface ListSpeechMatchesInReportProps {
  reportSlug: string
  speeches: SpeechMatchData[]
  searchRequest: GetSearchSpeechesRequest
  highlightWords: string | undefined
}

export function ListSpeechMatchesInReport({
  reportSlug,
  speeches,
  searchRequest,
  highlightWords,
}: ListSpeechMatchesInReportProps) {
  const [isExpanded, setIsExpanded] = useState<boolean>(false)
  const listId = useId()
  const reportMatches = useGetSearchSpeechesByReport(
    isExpanded ? { ...searchRequest, report: reportSlug } : undefined
  )
  const firstSpeeches = speeches.slice(0, VISIBLE_SPEECH_MATCHES_PER_REPORT)
  const firstOrdinals = new Set(firstSpeeches.map((speech) => speech.ordinal))
  const hiddenCount = speeches[0].report_match_count - firstSpeeches.length
  const moreSpeeches = (reportMatches.data?.results ?? []).filter(
    (speech) => !firstOrdinals.has(speech.ordinal)
  )
  const shownSpeeches = isExpanded
    ? [...firstSpeeches, ...moreSpeeches]
    : firstSpeeches
  const unfetchedCount = hiddenCount - moreSpeeches.length

  function toggleExpanded() {
    setIsExpanded((previous) => !previous)
  }

  function retryReportMatches() {
    void reportMatches.refetch()
  }

  function renderExpandedState() {
    if (!isExpanded) return undefined
    if (reportMatches.isLoading) {
      return Array.from({ length: LOADING_ROW_COUNT }, (_, index) => (
        <li key={`loading-${index}`} className="space-y-1">
          <Skeleton className="h-6 w-48" />
          <div>
            <Skeleton className="h-5 w-full" />
            <Skeleton className="h-5 w-2/3" />
          </div>
        </li>
      ))
    }
    if (reportMatches.isLoadingError) {
      return (
        <li className="flex flex-wrap items-center gap-4">
          <div role="alert" className="flex flex-row gap-4">
            <TriangleAlert className="text-destructive" />
            <p className="text-destructive">
              Couldn&apos;t load the other matches.
            </p>
          </div>
          <Button
            variant="outline"
            size="sm"
            disabled={reportMatches.isRefetching}
            onClick={retryReportMatches}
          >
            {reportMatches.isRefetching ? (
              <>
                <Spinner />
                Retrying…
              </>
            ) : (
              <>
                <RotateCw className="h-4 w-4" />
                Try again
              </>
            )}
          </Button>
        </li>
      )
    }
    if (unfetchedCount <= 0) return undefined
    return (
      <li>
        <Link
          to="/reports/$reportSlug"
          params={{ reportSlug }}
          search={{ hl: highlightWords }}
          className={SMALL_LINK_CLASS_NAME}
        >
          {unfetchedCount.toLocaleString(NUMBER_LOCALE)} more in the report
        </Link>
      </li>
    )
  }

  // NOTE: the snippet sits outside the link, because its lost-character buttons can't nest inside one. The link stretches over the card instead.
  function renderSpeechMatch(speech: SpeechMatchData) {
    const hasSpeakerLabel = speech.speaker_label !== ''
    const link = (
      <Link
        to="/reports/$reportSlug"
        params={{ reportSlug: speech.report_slug }}
        search={{ hl: highlightWords }}
        hash={buildSpeechAnchorId(speech.ordinal)}
        hashScrollIntoView={false}
        aria-label={`${speech.speaker_label} ${getSnippetText(speech.snippet)}`.trim()}
        className={cn(
          'outline-hidden',
          hasSpeakerLabel
            ? 'after:absolute after:inset-0'
            : 'focus-visible:outline-ring absolute inset-0 rounded-sm focus-visible:outline-1 focus-visible:outline-offset-2 focus-visible:outline-solid'
        )}
      >
        {speech.speaker_label}
      </Link>
    )
    return (
      <li key={speech.ordinal} className="group relative flex flex-col gap-1">
        {hasSpeakerLabel ? (
          <p className="text-link has-focus-visible:decoration-ring font-semibold group-hover:underline has-focus-visible:underline">
            {link}
          </p>
        ) : (
          link
        )}
        <SnippetHighlighted snippet={speech.snippet} />
      </li>
    )
  }

  return (
    <>
      <ul
        id={listId}
        className="border-separator ml-1 space-y-4 border-l-2 pl-4"
      >
        {shownSpeeches.map(renderSpeechMatch)}
        {renderExpandedState()}
      </ul>
      {hiddenCount > 0 && (
        <div className="ml-2">
          <Button
            type="button"
            variant="link"
            size="sm"
            aria-expanded={isExpanded}
            aria-controls={listId}
            onClick={toggleExpanded}
          >
            {isExpanded
              ? 'Show fewer'
              : `Show ${hiddenCount.toLocaleString(NUMBER_LOCALE)} more in this report`}
          </Button>
        </div>
      )}
    </>
  )
}
