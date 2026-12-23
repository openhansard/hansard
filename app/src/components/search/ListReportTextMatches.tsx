import type { ReportTextMatchData } from '@/api/search/getSearchReportMatches'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { PaginationInfiniteScroll } from '@/components/layout/PaginationInfiniteScroll'
import { ListReportsBySitting } from '@/components/reports/ListReportsBySitting'
import { RowReportTitle } from '@/components/reports/RowReportTitle'
import { SkeletonReportTextMatches } from '@/components/search/SkeletonReportTextMatches'
import { TextMatchCount } from '@/components/search/TextMatchCount'
import { TextSearchResultLinks } from '@/components/search/TextSearchResultLinks'
import { REPORT_TYPE_LABELS } from '@/constants/reports/constants'
import {
  EMPTY_FILTERS_DESCRIPTION,
  REPORT_MATCHES_EMPTY_TITLE,
  REPORT_MATCHES_EMPTY_WORDS_DESCRIPTION,
  REPORT_MATCHES_PLURAL_NOUN,
  REPORT_MATCHES_SINGULAR_NOUN,
  REPORT_SINGULAR_NOUN,
  REPORTS_EMPTY_TITLE,
  REPORTS_PLURAL_NOUN,
} from '@/constants/search/constants'
import { SearchSort } from '@/constants/search/enums'
import { formatSittingDate } from '@/lib/format'
import { buildSpeechAnchorId } from '@/lib/utils'
import { SearchX } from 'lucide-react'
import type { ReactNode } from 'react'

interface ListReportTextMatchesProps {
  results: ReportTextMatchData[]
  sort: SearchSort
  hasWords: boolean
  exactWord: string | undefined
  highlightWords: string | undefined
  totalCount: number
  isTotalCapped: boolean
  sortControl: ReactNode
  hasNextPage: boolean
  isFetchingNextPage: boolean
  isFetchNextPageError: boolean
  onLoadMore: () => void
}

export function ListReportTextMatches({
  results,
  sort,
  hasWords,
  exactWord,
  highlightWords,
  totalCount,
  isTotalCapped,
  sortControl,
  hasNextPage,
  isFetchingNextPage,
  isFetchNextPageError,
  onLoadMore,
}: ListReportTextMatchesProps) {
  const isRelevanceOrder = sort === SearchSort.RELEVANCE

  function renderLine(result: ReportTextMatchData) {
    return (
      <>
        <RowReportTitle
          reportSlug={result.report_slug}
          title={result.title}
          subtitle={result.reading_label}
          reportType={result.report_type}
          sittingDate={result.sitting_date}
          divisionCount={result.division_count}
          isTextAvailable={result.is_text_available}
          hash={
            result.speech_ordinal === null
              ? undefined
              : buildSpeechAnchorId(result.speech_ordinal)
          }
          highlightWords={highlightWords}
          markers={
            isRelevanceOrder && (
              <>
                <span className="text-muted-foreground ml-3">
                  {formatSittingDate(result.sitting_date)}
                </span>
                <span className="text-muted-foreground ml-3">
                  {REPORT_TYPE_LABELS[result.report_type]}
                </span>
              </>
            )
          }
        />
        <TextSearchResultLinks links={result.report_links} />
      </>
    )
  }

  if (results.length === 0) {
    return (
      <div role="status">
        <NoticeEmpty
          icon={SearchX}
          title={hasWords ? REPORT_MATCHES_EMPTY_TITLE : REPORTS_EMPTY_TITLE}
          description={
            hasWords
              ? REPORT_MATCHES_EMPTY_WORDS_DESCRIPTION
              : EMPTY_FILTERS_DESCRIPTION
          }
          level="h3"
        />
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <TextMatchCount
        shownCount={hasWords ? undefined : results.length}
        totalCount={totalCount}
        isTotalCapped={isTotalCapped}
        singularNoun={
          hasWords ? REPORT_MATCHES_SINGULAR_NOUN : REPORT_SINGULAR_NOUN
        }
        pluralNoun={hasWords ? REPORT_MATCHES_PLURAL_NOUN : REPORTS_PLURAL_NOUN}
        hasWords={hasWords}
        exactWord={exactWord}
        sortControl={sortControl}
      />
      {isRelevanceOrder ? (
        <div className="space-y-4">
          <ol className="list-disc space-y-2 pl-5 text-sm">
            {results.map((result) => (
              <li key={result.report_slug}>{renderLine(result)}</li>
            ))}
          </ol>
          <PaginationInfiniteScroll
            hasNextPage={hasNextPage}
            isFetchingNextPage={isFetchingNextPage}
            isFetchNextPageError={isFetchNextPageError}
            onLoadMore={onLoadMore}
            loadingRows={
              <SkeletonReportTextMatches
                sort={sort}
                hasCountLine={false}
                hasWordFormsNote={false}
                exactWord={undefined}
              />
            }
            shownCount={results.length}
            totalCount={totalCount}
            isTotalCapped={isTotalCapped}
          />
        </div>
      ) : (
        <ListReportsBySitting
          reports={results}
          hasNextPage={hasNextPage}
          isFetchingNextPage={isFetchingNextPage}
          isFetchNextPageError={isFetchNextPageError}
          onLoadMore={onLoadMore}
          renderLine={renderLine}
          totalCount={totalCount}
          isTotalCapped={isTotalCapped}
        />
      )}
    </div>
  )
}
