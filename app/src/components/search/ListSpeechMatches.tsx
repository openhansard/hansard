import type {
  GetSearchSpeechesRequest,
  SpeechMatchData,
} from '@/api/search/getSearchSpeeches'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { PopoverDivision } from '@/components/reports/PopoverDivision'
import { PopoverReportType } from '@/components/reports/PopoverReportType'
import { ListSpeechMatchesInReport } from '@/components/search/ListSpeechMatchesInReport'
import { TextMatchCount } from '@/components/search/TextMatchCount'
import { TextSearchResultLinks } from '@/components/search/TextSearchResultLinks'
import { AnalyticsEvent } from '@/constants/analytics/enums'
import { VISITED_LINK_CLASS_NAME } from '@/constants/constants'
import {
  EMPTY_FILTERS_DESCRIPTION,
  EMPTY_SPEECH_OPERATOR_WORDS_DESCRIPTION,
  EMPTY_SPEECH_WORDS_DESCRIPTION,
} from '@/constants/search/constants'
import { countEvent } from '@/lib/analytics'
import { formatParliament, formatSittingDate } from '@/lib/format'
import { hasSearchOperatorWord } from '@/lib/searchQuery'
import { buildSpeechAnchorId } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { SearchX } from 'lucide-react'
import type { ReactNode } from 'react'
import { useEffect, useMemo } from 'react'

const EMPTY_WORDS_TITLE = 'No speech matches'
const EMPTY_FILTERS_TITLE = 'No speeches'

function groupSpeechMatchesByReport(results: SpeechMatchData[]) {
  const reportSlugToSpeeches = new Map<string, SpeechMatchData[]>()
  for (const result of results) {
    const speeches = reportSlugToSpeeches.get(result.report_slug)
    if (speeches === undefined) {
      reportSlugToSpeeches.set(result.report_slug, [result])
    } else {
      speeches.push(result)
    }
  }
  return Array.from(reportSlugToSpeeches, ([reportSlug, speeches]) => ({
    reportSlug,
    speeches,
  }))
}

interface ListSpeechMatchesProps {
  results: SpeechMatchData[]
  searchRequest: GetSearchSpeechesRequest
  hasWords: boolean
  exactWord: string | undefined
  highlightWords: string | undefined
  totalCount: number
  isTotalCapped: boolean
  sortControl: ReactNode
  emptyAction?: ReactNode
}

export function ListSpeechMatches({
  results,
  searchRequest,
  hasWords,
  exactWord,
  highlightWords,
  totalCount,
  isTotalCapped,
  sortControl,
  emptyAction,
}: ListSpeechMatchesProps) {
  const reportGroups = useMemo(
    () => groupSpeechMatchesByReport(results),
    [results]
  )
  const hasOperatorWord =
    highlightWords !== undefined && hasSearchOperatorWord(highlightWords)
  const isEmptyWordsList = hasWords && reportGroups.length === 0

  useEffect(
    function countEmptySpeechList() {
      if (isEmptyWordsList) countEvent(AnalyticsEvent.SEARCH_SPEECHES_EMPTY)
    },
    [isEmptyWordsList]
  )

  return (
    <div className="space-y-4">
      {reportGroups.length === 0 ? (
        <div role="status">
          <NoticeEmpty
            icon={SearchX}
            title={hasWords ? EMPTY_WORDS_TITLE : EMPTY_FILTERS_TITLE}
            description={
              hasWords
                ? hasOperatorWord
                  ? EMPTY_SPEECH_OPERATOR_WORDS_DESCRIPTION
                  : EMPTY_SPEECH_WORDS_DESCRIPTION
                : EMPTY_FILTERS_DESCRIPTION
            }
            action={hasWords ? emptyAction : undefined}
            level="h3"
          />
        </div>
      ) : (
        <>
          <TextMatchCount
            totalCount={totalCount}
            isTotalCapped={isTotalCapped}
            singularNoun={hasWords ? 'paragraph match' : 'paragraph'}
            pluralNoun={hasWords ? 'paragraph matches' : 'paragraphs'}
            hasWords={hasWords}
            exactWord={exactWord}
            sortControl={sortControl}
          />
          <ol>
            {reportGroups.map((group) => (
              <li
                key={group.reportSlug}
                className="border-separator space-y-2 border-b py-4 last:border-b-0"
              >
                <h3 className="font-serif text-base font-semibold break-words lg:text-lg">
                  <Link
                    to="/reports/$reportSlug"
                    params={{ reportSlug: group.reportSlug }}
                    search={{ hl: highlightWords }}
                    hash={buildSpeechAnchorId(group.speeches[0].ordinal)}
                    hashScrollIntoView={false}
                    className={VISITED_LINK_CLASS_NAME}
                  >
                    {group.speeches[0].title}
                  </Link>
                </h3>
                <div className="text-muted-foreground flex flex-wrap items-center gap-x-3 gap-y-1 text-sm">
                  <span>
                    {formatSittingDate(group.speeches[0].sitting_date)}
                  </span>
                  <span>
                    {formatParliament(group.speeches[0].parliament_number)}
                  </span>
                  <PopoverReportType
                    reportType={group.speeches[0].report_type}
                    variant="tag-quiet"
                  />
                  {group.speeches[0].reading_label !== '' && (
                    <span>{group.speeches[0].reading_label}</span>
                  )}
                  {group.speeches[0].division_count > 0 && (
                    <PopoverDivision
                      divisionCount={group.speeches[0].division_count}
                    />
                  )}
                </div>
                <TextSearchResultLinks links={group.speeches[0].report_links} />
                <ListSpeechMatchesInReport
                  reportSlug={group.reportSlug}
                  speeches={group.speeches}
                  searchRequest={searchRequest}
                  highlightWords={highlightWords}
                />
              </li>
            ))}
          </ol>
        </>
      )}
    </div>
  )
}
