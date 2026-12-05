import type {
  SittingChamberTitleData,
  SittingData,
} from '@/api/sittings/getAllSittings'
import {
  VISITED_EMPHASISED_LINK_CLASS_NAME,
  VISITED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { formatSittingDayMonth } from '@/lib/format'
import { formatSittingCounts } from '@/lib/sittingsByYear'
import { Link } from '@tanstack/react-router'
import { Fragment } from 'react'

const CHAMBER_TITLE_SEPARATOR = '; '

interface RowSittingProps {
  sitting: SittingData
  year: number
}

function renderChamberTitles(chamberTitles: SittingChamberTitleData[]) {
  return chamberTitles.map((chamberTitle, index) => (
    <Fragment key={chamberTitle.report_slug}>
      {index > 0 && CHAMBER_TITLE_SEPARATOR}
      <Link
        to="/reports/$reportSlug"
        params={{ reportSlug: chamberTitle.report_slug }}
        className={VISITED_LINK_CLASS_NAME}
      >
        {chamberTitle.title}
      </Link>
    </Fragment>
  ))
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
      <p className="text-muted-foreground mt-0.5 text-sm tabular-nums">
        {formatSittingCounts(sitting)}
      </p>
      {sitting.chamber_titles.length > 0 && (
        <p className="mt-2.5 line-clamp-2 text-sm focus-within:line-clamp-none">
          {renderChamberTitles(sitting.chamber_titles)}
        </p>
      )}
    </li>
  )
}
