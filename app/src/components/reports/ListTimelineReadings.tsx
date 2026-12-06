import { LinkExternal } from '@/components/layout/LinkExternal'
import {
  BILL_TEXT_LABEL,
  SELECT_COMMITTEE_REPORT_LABEL,
} from '@/constants/bills/constants'
import type { TimelineRow } from '@/lib/billTimeline'
import { formatSittingDate } from '@/lib/format'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { ReactNode } from 'react'

// NOTE: the Act page's rail (RowActEvent) at menu size.
export const RAIL_ITEM_CLASS_NAME =
  'before:bg-border relative text-sm [--marker-top:18px] before:pointer-events-none before:absolute before:inset-y-0 before:left-[13px] before:w-px first:before:top-(--marker-top) last:before:bottom-[calc(100%-var(--marker-top))] after:pointer-events-none after:absolute after:top-[calc(var(--marker-top)-4.5px)] after:left-[9px] after:size-[9px] after:rounded-full'

export const READING_CLASS_NAME =
  'flex flex-wrap items-baseline gap-x-3 gap-y-0.5 rounded-sm py-2 pr-3 pl-9'

export const LABEL_CLASS_NAME = 'text-muted-foreground'

// NOTE: RowActEvent's hollow marker on this rail, 8px right of where the Act page puts it.
export const HOLLOW_MARKER_CLASS_NAME =
  'after:border-border after:bg-popover after:top-[calc(var(--marker-top)-3.5px)] after:left-[10px] after:size-[7px] after:border'

function getTimelineRowKey(row: TimelineRow): string {
  return 'reportSlug' in row
    ? row.reportSlug
    : `select-committee-${row.parliamentReportId}`
}

interface ListTimelineReadingsProps {
  rows: TimelineRow[]
  reportSlug: string
  tail?: ReactNode
}

export function ListTimelineReadings({
  rows,
  reportSlug,
  tail,
}: ListTimelineReadingsProps) {
  return (
    <ol className="p-1">
      {rows.map((row) => {
        if ('parliamentReportId' in row) {
          return (
            <li
              key={getTimelineRowKey(row)}
              className={cn(RAIL_ITEM_CLASS_NAME, HOLLOW_MARKER_CLASS_NAME)}
            >
              <div className={READING_CLASS_NAME}>
                <span className="font-medium tabular-nums">
                  <LinkExternal href={row.pdfUrl}>
                    {formatSittingDate(row.presentationDate)}
                  </LinkExternal>
                </span>
                <span className={LABEL_CLASS_NAME}>
                  {SELECT_COMMITTEE_REPORT_LABEL}
                </span>
              </div>
            </li>
          )
        }
        const isCurrent = row.reportSlug === reportSlug
        return (
          <li
            key={getTimelineRowKey(row)}
            aria-current={isCurrent ? 'page' : undefined}
            className={cn(
              RAIL_ITEM_CLASS_NAME,
              isCurrent ? 'after:bg-primary' : 'after:bg-border'
            )}
          >
            {isCurrent ? (
              <div className={cn(READING_CLASS_NAME, 'bg-accent')}>
                <span className="font-semibold tabular-nums">
                  {formatSittingDate(row.sittingDate)}
                </span>
                <span className={LABEL_CLASS_NAME}>{row.label}</span>
              </div>
            ) : (
              <Link
                to="/reports/$reportSlug"
                params={{ reportSlug: row.reportSlug }}
                className={cn(
                  READING_CLASS_NAME,
                  'text-link visited:text-visited hover:bg-muted active:bg-muted focus-visible:outline-ring outline-hidden focus-visible:outline-1 focus-visible:-outline-offset-1 focus-visible:outline-solid'
                )}
              >
                <span className="font-medium tabular-nums">
                  {formatSittingDate(row.sittingDate)}
                </span>
                <span className={LABEL_CLASS_NAME}>{row.label}</span>
              </Link>
            )}
            {row.billTextUrl !== null && (
              <p className="pr-3 pb-2 pl-9">
                <LinkExternal href={row.billTextUrl}>
                  {BILL_TEXT_LABEL}
                </LinkExternal>
              </p>
            )}
          </li>
        )
      })}
      {tail}
    </ol>
  )
}
