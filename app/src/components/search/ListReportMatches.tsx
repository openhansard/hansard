import type { ReportMatchData } from '@/api/search/getSearchReports'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { PopoverDivision } from '@/components/reports/PopoverDivision'
import { PopoverReportType } from '@/components/reports/PopoverReportType'
import { TextMatchCount } from '@/components/search/TextMatchCount'
import { Badge } from '@/components/ui/badge'
import {
  TEXT_NOT_IN_ARCHIVE_LABEL,
  VISITED_LINK_CLASS_NAME,
} from '@/constants/constants'
import {
  EMPTY_FILTERS_DESCRIPTION,
  EMPTY_TITLE_OPERATOR_WORDS_DESCRIPTION,
  EMPTY_TITLE_WORDS_DESCRIPTION,
} from '@/constants/search/constants'
import { formatParliament, formatSittingDate } from '@/lib/format'
import { hasSearchOperatorWord } from '@/lib/searchQuery'
import { isTextPublished } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { SearchX } from 'lucide-react'
import type { ReactNode } from 'react'

const EMPTY_WORDS_TITLE = 'No title matches'
const EMPTY_FILTERS_TITLE = 'No reports'

interface ListReportMatchesProps {
  results: ReportMatchData[]
  hasWords: boolean
  exactWord: string | undefined
  highlightWords: string | undefined
  totalCount: number
  isTotalCapped: boolean
  sortControl: ReactNode
}

export function ListReportMatches({
  results,
  hasWords,
  exactWord,
  highlightWords,
  totalCount,
  isTotalCapped,
  sortControl,
}: ListReportMatchesProps) {
  const hasOperatorWord =
    highlightWords !== undefined && hasSearchOperatorWord(highlightWords)

  return (
    <div className="space-y-4">
      {results.length === 0 ? (
        <div role="status">
          <NoticeEmpty
            icon={SearchX}
            title={hasWords ? EMPTY_WORDS_TITLE : EMPTY_FILTERS_TITLE}
            description={
              hasWords
                ? hasOperatorWord
                  ? EMPTY_TITLE_OPERATOR_WORDS_DESCRIPTION
                  : EMPTY_TITLE_WORDS_DESCRIPTION
                : EMPTY_FILTERS_DESCRIPTION
            }
            level="h3"
          />
        </div>
      ) : (
        <>
          <TextMatchCount
            shownCount={results.length}
            totalCount={totalCount}
            isTotalCapped={isTotalCapped}
            singularNoun={hasWords ? 'title match' : 'report'}
            pluralNoun={hasWords ? 'title matches' : 'reports'}
            hasWords={hasWords}
            exactWord={exactWord}
            sortControl={sortControl}
          />
          <ol>
            {results.map((result) => (
              <li
                key={result.report_slug}
                className="border-separator space-y-2 border-b py-4 last:border-b-0"
              >
                <h3 className="font-serif text-base font-semibold break-words lg:text-lg">
                  <Link
                    to="/reports/$reportSlug"
                    params={{ reportSlug: result.report_slug }}
                    search={{ hl: highlightWords }}
                    className={VISITED_LINK_CLASS_NAME}
                  >
                    {result.title}
                  </Link>
                </h3>
                <div className="text-muted-foreground flex flex-wrap items-center gap-x-3 gap-y-1 text-sm">
                  <span>{formatSittingDate(result.sitting_date)}</span>
                  <span>{formatParliament(result.parliament_number)}</span>
                  <PopoverReportType
                    reportType={result.report_type}
                    variant="tag-quiet"
                  />
                  {!result.is_text_available &&
                    isTextPublished(
                      result.report_type,
                      result.sitting_date
                    ) && (
                      <Badge variant="outline">
                        {TEXT_NOT_IN_ARCHIVE_LABEL}
                      </Badge>
                    )}
                  {result.division_count > 0 && (
                    <PopoverDivision divisionCount={result.division_count} />
                  )}
                </div>
              </li>
            ))}
          </ol>
        </>
      )}
    </div>
  )
}
