import type {
  GetSearchSpeechesRequest,
  SpeechMatchData,
} from '@/api/search/getSearchSpeeches'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { LinkSearchNote } from '@/components/search/LinkSearchNote'
import { ListSpeechMatchesInReport } from '@/components/search/ListSpeechMatchesInReport'
import { RowReportWithSpeeches } from '@/components/search/RowReportWithSpeeches'
import { TextMatchCount } from '@/components/search/TextMatchCount'
import {
  ABSENT_WORDS_TITLE_START,
  EMPTY_FILTERS_DESCRIPTION,
  EMPTY_OR_WORDS_DESCRIPTION,
  EMPTY_SPEECH_OPERATOR_WORDS_DESCRIPTION,
  EMPTY_SPEECH_WORDS_DESCRIPTION,
} from '@/constants/search/constants'
import { hasOnlyOrOperator, hasSearchOperatorWord } from '@/lib/searchQuery'
import type {
  AbsentWordsNotice,
  AddedSpellingsNotice,
} from '@/lib/spellingNotice'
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

function getEmptyWordsDescription(words: string | undefined) {
  if (words !== undefined && hasOnlyOrOperator(words)) {
    return EMPTY_OR_WORDS_DESCRIPTION
  }
  if (words !== undefined && hasSearchOperatorWord(words)) {
    return EMPTY_SPEECH_OPERATOR_WORDS_DESCRIPTION
  }
  return EMPTY_SPEECH_WORDS_DESCRIPTION
}

interface ListSpeechMatchesProps {
  results: SpeechMatchData[]
  searchRequest: GetSearchSpeechesRequest
  hasWords: boolean
  hasWordFormsNote: boolean
  exactWord: string | undefined
  addedSpellingsNotice?: AddedSpellingsNotice
  absentWordsNotice?: AbsentWordsNotice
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
  hasWordFormsNote,
  exactWord,
  addedSpellingsNotice,
  absentWordsNotice,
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

  function renderAbsentWordsNotice({
    absentPhrase,
    suggestion,
  }: AbsentWordsNotice) {
    return (
      <NoticeEmpty
        icon={SearchX}
        title={`${ABSENT_WORDS_TITLE_START} ${absentPhrase}`}
        description={
          suggestion && (
            <LinkSearchNote
              linkLabel={suggestion.linkLabel}
              linkSearch={{ q: suggestion.linkWords }}
            />
          )
        }
        level="h3"
      />
    )
  }

  function renderEmptyNotice() {
    if (absentWordsNotice !== undefined) {
      return renderAbsentWordsNotice(absentWordsNotice)
    }
    return (
      <NoticeEmpty
        icon={SearchX}
        title={hasWords ? EMPTY_WORDS_TITLE : EMPTY_FILTERS_TITLE}
        description={
          hasWords
            ? getEmptyWordsDescription(highlightWords)
            : EMPTY_FILTERS_DESCRIPTION
        }
        note={emptyNote}
        action={hasWords ? emptyAction : undefined}
        level="h3"
      />
    )
  }

  return (
    <div className="space-y-4">
      {reportGroups.length === 0 ? (
        <div role="status">{renderEmptyNotice()}</div>
      ) : (
        <>
          <TextMatchCount
            totalCount={totalCount}
            isTotalCapped={isTotalCapped}
            singularNoun={hasWords ? 'paragraph match' : 'paragraph'}
            pluralNoun={hasWords ? 'paragraph matches' : 'paragraphs'}
            hasWordFormsNote={hasWordFormsNote}
            exactWord={exactWord}
            addedSpellingsNotice={addedSpellingsNotice}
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
