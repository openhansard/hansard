import type { ReportDivisionData } from '@/api/reports/getReport'
import { ListDivisionVotes } from '@/components/reports/ListDivisionVotes'
import {
  LINK_CLASS_NAME,
  RECORDED_VOTE_OFFICIAL_NOTE,
} from '@/constants/constants'
import { ALL_DIVISIONS_LINK_LABEL } from '@/constants/divisions/constants'
import type { ReportType } from '@/constants/reports/enums'
import { Link } from '@tanstack/react-router'

interface ChartDivisionVotesProps {
  division: ReportDivisionData
  reportType: ReportType
  hasColumnMarkers: boolean
  hasDivisionsLink: boolean
}

export function ChartDivisionVotes({
  division,
  reportType,
  hasColumnMarkers,
  hasDivisionsLink,
}: ChartDivisionVotesProps) {
  return (
    <div className="mt-3 flex flex-col sm:flex-row sm:gap-2">
      {hasColumnMarkers && (
        <div className="hidden in-data-[columns=show]:block sm:w-16 sm:shrink-0" />
      )}
      <div className="@container max-w-[70ch] min-w-0 in-data-[width=wide]:max-w-none sm:flex-1">
        <section
          aria-label="Votes by party"
          className="bg-card border-separator rounded-lg border px-3 py-3 @lg:px-4"
        >
          <ListDivisionVotes division={division} reportType={reportType} />
          {hasDivisionsLink && (
            <p className="text-muted-foreground mt-3 text-sm leading-5">
              {RECORDED_VOTE_OFFICIAL_NOTE}
              <br />
              <Link to="/divisions" className={LINK_CLASS_NAME}>
                {ALL_DIVISIONS_LINK_LABEL}
              </Link>
            </p>
          )}
        </section>
      </div>
    </div>
  )
}
