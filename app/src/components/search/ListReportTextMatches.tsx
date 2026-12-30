import type { ReportTextMatchData } from '@/api/search/getSearchReportMatches'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { PaginationInfiniteScroll } from '@/components/layout/PaginationInfiniteScroll'
import { ListReportsBySitting } from '@/components/reports/ListReportsBySitting'
import { RowReportTitle } from '@/components/reports/RowReportTitle'
import { NoticeAbsentWords } from '@/components/search/NoticeAbsentWords'
import { RowReportWithSpeeches } from '@/components/search/RowReportWithSpeeches'
import { RowSpeechMatch } from '@/components/search/RowSpeechMatch'
import { SkeletonSearchResults } from '@/components/search/SkeletonSearchResults'
import { TextMatchCount } from '@/components/search/TextMatchCount'
import { TextSearchResultLinks } from '@/components/search/TextSearchResultLinks'
import {
  EMPTY_FILTERS_DESCRIPTION,
  EMPTY_OR_WORDS_DESCRIPTION,
  NEXT_PAGE_SKELETON_ROW_COUNT,
  REPORT_MATCHES_EMPTY_TITLE,
  REPORT_MATCHES_EMPTY_WORDS_DESCRIPTION,
  REPORT_MATCHES_PLURAL_NOUN,
  REPORT_MATCHES_SINGULAR_NOUN,
  REPORT_SINGULAR_NOUN,
  REPORTS_EMPTY_TITLE,
  REPORTS_PLURAL_NOUN,
  SPEECH_MATCHES_LIST_CLASS_NAME,
} from '@/constants/search/constants'
import { hasOnlyOrOperator } from '@/lib/searchQuery'
import type {
  AbsentWordsNotice,
  AddedSpellingsNotice,
} from '@/lib/spellingNotice'
import { SearchX } from 'lucide-react'
import type { ReactNode } from 'react'

const ABSENT_WORDS_TITLE_START = 'No report contains'

function getEmptyWordsDescription(words: string | undefined) {
  return words !== undefined && hasOnlyOrOperator(words)
    ? EMPTY_OR_WORDS_DESCRIPTION
    : REPORT_MATCHES_EMPTY_WORDS_DESCRIPTION
}

interface ListReportTextMatchesProps {
  results: ReportTextMatchData[]
  hasWords: boolean
  hasWordFormsNote: boolean
  exactWord: string | undefined
  addedSpellingsNotice?: AddedSpellingsNotice
  absentWordsNotice?: AbsentWordsNotice
  highlightWords: string | undefined
  totalCount: number
  isTotalCapped: boolean
  sortControl: ReactNode
  hasNextPage: boolean
  isFetchingNextPage: boolean
  isFetchNextPageError: boolean
  onLoadMore: () => void
  emptyDescription?: string
  emptyNote?: string
}

export function ListReportTextMatches({
  results,
  hasWords,
  hasWordFormsNote,
  exactWord,
  addedSpellingsNotice,
  absentWordsNotice,
  highlightWords,
  totalCount,
  isTotalCapped,
  sortControl,
  hasNextPage,
  isFetchingNextPage,
  isFetchNextPageError,
  onLoadMore,
  emptyDescription,
  emptyNote,
}: ListReportTextMatchesProps) {
  function renderReportWithSpeech(result: ReportTextMatchData) {
    return (
      <RowReportWithSpeeches
        key={result.report_slug}
        report={result}
        isTextAvailable={result.is_text_available}
        speechOrdinal={result.speech_ordinal}
        highlightWords={highlightWords}
      >
        {result.speech_ordinal !== null && (
          <ul className={SPEECH_MATCHES_LIST_CLASS_NAME}>
            <RowSpeechMatch
              reportSlug={result.report_slug}
              ordinal={result.speech_ordinal}
              speakerLabel={result.speaker_label}
              snippet={result.speech_snippet}
              highlightWords={highlightWords}
            />
          </ul>
        )}
      </RowReportWithSpeeches>
    )
  }

  function renderLine(result: ReportTextMatchData) {
    return (
      <>
        <RowReportTitle
          reportSlug={result.report_slug}
          title={result.title}
          subtitle={result.subtitle}
          readingLabel={result.reading_label}
          reportType={result.report_type}
          sittingDate={result.sitting_date}
          divisionCount={result.division_count}
          isTextAvailable={result.is_text_available}
        />
        <TextSearchResultLinks links={result.report_links} />
      </>
    )
  }

  function renderEmptyNotice() {
    if (absentWordsNotice !== undefined) {
      return (
        <NoticeAbsentWords
          titleStart={ABSENT_WORDS_TITLE_START}
          absentWordsNotice={absentWordsNotice}
        />
      )
    }
    return (
      <NoticeEmpty
        icon={SearchX}
        title={hasWords ? REPORT_MATCHES_EMPTY_TITLE : REPORTS_EMPTY_TITLE}
        description={
          emptyDescription ??
          (hasWords
            ? getEmptyWordsDescription(highlightWords)
            : EMPTY_FILTERS_DESCRIPTION)
        }
        note={emptyNote}
        level="h3"
      />
    )
  }

  if (results.length === 0) {
    return <div role="status">{renderEmptyNotice()}</div>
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
        hasWordFormsNote={hasWordFormsNote}
        exactWord={exactWord}
        addedSpellingsNotice={addedSpellingsNotice}
        sortControl={sortControl}
      />
      {hasWords ? (
        <div className="space-y-4">
          <ol>{results.map(renderReportWithSpeech)}</ol>
          <PaginationInfiniteScroll
            hasNextPage={hasNextPage}
            isFetchingNextPage={isFetchingNextPage}
            isFetchNextPageError={isFetchNextPageError}
            onLoadMore={onLoadMore}
            loadingRows={
              <SkeletonSearchResults
                rowCount={NEXT_PAGE_SKELETON_ROW_COUNT}
                snippetCount={1}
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
