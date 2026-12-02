import type { ReferencedReportData } from '@/api/reports/getReport'
import { VISITED_EMPHASISED_LINK_CLASS_NAME } from '@/constants/constants'
import {
  BACK_TO_SITTING_LABEL,
  NEXT_REPORT_LABEL,
  PREVIOUS_REPORT_LABEL,
} from '@/constants/reports/constants'
import { formatSittingDate } from '@/lib/format'
import { Link } from '@tanstack/react-router'

interface ListReportNeighboursProps {
  sittingDate: string
  previousReport: ReferencedReportData | null
  nextReport: ReferencedReportData | null
}

interface RowNeighbourProps {
  label: string
  sittingDate: string
  // NOTE: report responses are cached for an hour, so just after a release one can arrive without this field; the row then falls back to the sitting link rather than crashing the page
  report: ReferencedReportData | null | undefined
}

function RowNeighbour({ label, sittingDate, report }: RowNeighbourProps) {
  return (
    <li className="min-w-0 text-sm">
      <p className="text-muted-foreground">
        {report ? label : BACK_TO_SITTING_LABEL}
      </p>
      {report ? (
        <Link
          to="/reports/$reportSlug"
          params={{ reportSlug: report.report_slug }}
          className={VISITED_EMPHASISED_LINK_CLASS_NAME}
        >
          {report.title}
        </Link>
      ) : (
        <Link
          to="/sittings/$sittingDate"
          params={{ sittingDate }}
          className={VISITED_EMPHASISED_LINK_CLASS_NAME}
        >
          {formatSittingDate(sittingDate)}
        </Link>
      )}
    </li>
  )
}

export function ListReportNeighbours({
  sittingDate,
  previousReport,
  nextReport,
}: ListReportNeighboursProps) {
  return (
    <ul className="grid gap-5 sm:grid-cols-2 sm:gap-8 print:hidden">
      <RowNeighbour
        label={PREVIOUS_REPORT_LABEL}
        sittingDate={sittingDate}
        report={previousReport}
      />
      <RowNeighbour
        label={NEXT_REPORT_LABEL}
        sittingDate={sittingDate}
        report={nextReport}
      />
    </ul>
  )
}
