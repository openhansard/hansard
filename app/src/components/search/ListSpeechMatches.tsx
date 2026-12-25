import type {
  GetSearchSpeechesRequest,
  SpeechMatchData,
} from '@/api/search/getSearchSpeeches'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { ListSpeechMatchesInReport } from '@/components/search/ListSpeechMatchesInReport'
import { RowReportWithSpeeches } from '@/components/search/RowReportWithSpeeches'
import { TextMatchCount } from '@/components/search/TextMatchCount'
import {
  EMPTY_FILTERS_DESCRIPTION,
  EMPTY_SPEECH_OPERATOR_WORDS_DESCRIPTION,
  EMPTY_SPEECH_WORDS_DESCRIPTION,
} from '@/constants/search/constants'
import { hasSearchOperatorWord } from '@/lib/searchQuery'
import { SearchX } from 'lucide-react'
import type { ReactNode } from 'react'
import { useMemo } from 'react'

const EMPTY_WORDS_TITLE = 'No paragraph matches'
const EMPTY_FILTERS_TITLE = 'No paragraphs'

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
  emptyNote?: string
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
  emptyNote,
}: ListSpeechMatchesProps) {
  const reportGroups = useMemo(
    () => groupSpeechMatchesByReport(results),
    [results]
  )
  const hasOperatorWord =
    highlightWords !== undefined && hasSearchOperatorWord(highlightWords)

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
            note={emptyNote}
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
              <RowReportWithSpeeches
                key={group.reportSlug}
                report={group.speeches[0]}
                speechOrdinal={group.speeches[0].ordinal}
                highlightWords={highlightWords}
              >
                <ListSpeechMatchesInReport
                  reportSlug={group.reportSlug}
                  speeches={group.speeches}
                  searchRequest={searchRequest}
                  highlightWords={highlightWords}
                />
              </RowReportWithSpeeches>
            ))}
          </ol>
        </>
      )}
    </div>
  )
}
