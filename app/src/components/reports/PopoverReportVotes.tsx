import type { GetReportResponse } from '@/api/reports/getReport'
import { DEFINED_TERM_CLASS_NAME } from '@/components/layout/PopoverDefinition'
import { BadgeDivision } from '@/components/reports/BadgeDivision'
import { PopoverRecordedVote } from '@/components/reports/PopoverRecordedVote'
import { AnalyticsEvent } from '@/constants/analytics/enums'
import { LINK_CLASS_NAME } from '@/constants/constants'
import { countEvent } from '@/lib/analytics'
import { pickVote } from '@/lib/pickVote'
import { getReportVotes, type ReportVote } from '@/lib/reportVotes'
import { cn } from '@/lib/utils'
import { useRouter } from '@tanstack/react-router'

interface PopoverReportVotesProps {
  report: GetReportResponse
}

// NOTE: the badge the lists show (PopoverDivision), with the way to each vote above its definition. Numbers show only where two links would read the same. A pick moves focus to the vote, and focus leaving the panel closes it.
export function PopoverReportVotes({ report }: PopoverReportVotesProps) {
  const router = useRouter()
  const votes = getReportVotes(report)
  if (votes.length === 0) return null
  const hasRepeatedLabel =
    new Set(votes.map((vote) => vote.label)).size < votes.length

  function goToVote(vote: ReportVote) {
    countEvent(AnalyticsEvent.REPORT_VOTE)
    pickVote(vote, report.report_slug, router.state.location.href)
  }

  return (
    <PopoverRecordedVote
      lead={
        <ol
          className={cn(
            'border-separator border-b pb-2',
            hasRepeatedLabel && 'list-decimal pl-5'
          )}
        >
          {votes.map((vote) => (
            <li key={vote.ordinal}>
              <button
                type="button"
                onClick={() => goToVote(vote)}
                className={cn(
                  LINK_CLASS_NAME,
                  'block w-full cursor-pointer py-1 text-left any-pointer-coarse:py-3'
                )}
              >
                <span className="line-clamp-4">{vote.label}</span>
              </button>
            </li>
          ))}
        </ol>
      }
      // 44 px on touch, grown downwards because the date link sits just above
      className="relative any-pointer-coarse:after:absolute any-pointer-coarse:after:inset-x-0 any-pointer-coarse:after:-top-0.5 any-pointer-coarse:after:-bottom-5"
    >
      <BadgeDivision
        divisionCount={votes.length}
        className={DEFINED_TERM_CLASS_NAME}
      />
    </PopoverRecordedVote>
  )
}
