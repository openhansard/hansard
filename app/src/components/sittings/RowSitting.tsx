import type { SittingData } from '@/api/sittings/getAllSittings'
import {
  NUMBER_LOCALE,
  VISITED_EMPHASISED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { formatSittingDayMonth } from '@/lib/format'
import { formatCount } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

const PREVIEW_TITLE_COUNT = 3

interface RowSittingProps {
  sitting: SittingData
  year: number
}

function renderPreview({ chamber_titles, report_count }: SittingData) {
  const previewTitles = chamber_titles.slice(0, PREVIEW_TITLE_COUNT)
  if (previewTitles.length === 0) {
    return (
      report_count > 0 && (
        <p className="text-muted-foreground mt-0.5 text-sm tabular-nums">
          {formatCount(report_count, 'report', 'reports')}
        </p>
      )
    )
  }
  const moreCount = report_count - previewTitles.length
  return (
    <div className="mt-1.5 space-y-1 text-sm">
      <ul className="space-y-1">
        {previewTitles.map((chamberTitle) => (
          <li key={chamberTitle.report_slug}>{chamberTitle.title}</li>
        ))}
      </ul>
      {moreCount > 0 && (
        <p className="text-muted-foreground tabular-nums">
          and {moreCount.toLocaleString(NUMBER_LOCALE)} more
        </p>
      )}
    </div>
  )
}

export function RowSitting({ sitting, year }: RowSittingProps) {
  return (
    <li className="border-separator border-b py-5 first:pt-3 last:border-b-0">
      <h3 className="text-lg font-medium">
        <Link
          to="/sittings/$sittingDate"
          params={{ sittingDate: sitting.sitting_date }}
          className={VISITED_EMPHASISED_LINK_CLASS_NAME}
        >
          {formatSittingDayMonth(sitting.sitting_date)}
          <span className="sr-only"> {year}</span>
        </Link>
      </h3>
      {renderPreview(sitting)}
    </li>
  )
}
