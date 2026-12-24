import type { ActEntryData } from '@/api/acts/getAct'
import { PopoverLapsed } from '@/components/acts/PopoverLapsed'
import { TooltipOtherActs } from '@/components/acts/TooltipOtherActs'
import { LinkExternal } from '@/components/layout/LinkExternal'
import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import { Badge } from '@/components/ui/badge'
import {
  BACKDATED_LABEL,
  IN_FORCE_LABEL,
  ORIGINAL_LABEL,
  PROPOSED_BILL_LABEL,
  REVISED_EDITION_LABEL,
} from '@/constants/acts/constants'
import { ActEventKind } from '@/constants/acts/enums'
import { SELECT_COMMITTEE_REPORT_LABEL } from '@/constants/bills/constants'
import {
  BACKDATED_DEFINITION,
  REVISED_EDITION_DEFINITION,
  TIMELINE_DATED_FILLED_MARKER_CLASS_NAME,
  TIMELINE_DATED_GREY_MARKER_CLASS_NAME,
  TIMELINE_DATED_HOLLOW_MARKER_CLASS_NAME,
  TIMELINE_DATED_ITEM_CLASS_NAME,
  TIMELINE_LABEL_CLASS_NAME,
  TIMELINE_TITLE_CLASS_NAME,
  VISITED_EMPHASISED_LINK_CLASS_NAME,
} from '@/constants/constants'
import type { ActEvent } from '@/lib/actTimeline'
import { isEntryBackdated } from '@/lib/actTimeline'
import { formatSittingDate } from '@/lib/format'
import { getReportHeading } from '@/lib/reportTitle'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { ReactNode } from 'react'

const DATE_CELL_CLASS_NAME = 'sm:col-start-1 sm:row-start-1 sm:text-right'

const CAPTION_CLASS_NAME = cn(TIMELINE_LABEL_CLASS_NAME, 'max-sm:ml-2 sm:block')

const BODY_CELL_CLASS_NAME =
  'col-start-2 flex min-w-0 flex-wrap items-baseline gap-x-3 gap-y-1 sm:col-start-3 sm:row-start-1'

interface RowActEventProps {
  event: ActEvent
  actTitle: string
  isOriginal: boolean
}

interface ItemDatedProps {
  markerClassName: string
  date: ReactNode
  caption: ReactNode
  children: ReactNode
}

// NOTE: the date and its kind of event sit in a column left of the rail on a wide screen, and on one line above the body on a phone.
export function ItemDated({
  markerClassName,
  date,
  caption,
  children,
}: ItemDatedProps) {
  return (
    <li className={cn(TIMELINE_DATED_ITEM_CLASS_NAME, markerClassName)}>
      <div className={cn(DATE_CELL_CLASS_NAME, 'col-start-2')}>
        <span className="tabular-nums">{date}</span>
        <span className={CAPTION_CLASS_NAME}>{caption}</span>
      </div>
      <div className={cn(BODY_CELL_CLASS_NAME, 'max-sm:row-start-2')}>
        {children}
      </div>
    </li>
  )
}

export function LinkProposedBill({ href }: { href: string }) {
  return (
    <span className="text-sm">
      <LinkExternal href={href}>{PROPOSED_BILL_LABEL}</LinkExternal>
    </span>
  )
}

export function LinkProposedBillUnderTitle({
  href,
  isOnReadingsOnPhones,
}: {
  href: string
  isOnReadingsOnPhones: boolean
}) {
  return (
    <span className={cn('basis-full', isOnReadingsOnPhones && 'max-sm:hidden')}>
      <LinkProposedBill href={href} />
    </span>
  )
}

export function TextReportSubtitle({ subtitle }: { subtitle: string }) {
  if (subtitle === '') return null
  return <span className="text-muted-foreground">{subtitle}</span>
}

export function CaptionInForce({ entry }: { entry: ActEntryData }) {
  if (entry.commencement_date === null) return null
  return (
    <>
      {IN_FORCE_LABEL}
      {isEntryBackdated(entry) && (
        <>
          ,{' '}
          <PopoverDefinition definition={BACKDATED_DEFINITION}>
            <span className={DEFINED_TERM_CLASS_NAME}>{BACKDATED_LABEL}</span>
          </PopoverDefinition>
        </>
      )}
    </>
  )
}

export function BodyInForce({
  entry,
  isOriginal,
  isBillLinkOnReadingsOnPhones = false,
}: {
  entry: ActEntryData
  isOriginal: boolean
  isBillLinkOnReadingsOnPhones?: boolean
}) {
  return (
    <>
      <span className={TIMELINE_TITLE_CLASS_NAME}>{entry.printed_title}</span>
      {isOriginal && <Badge variant="tag-quiet">{ORIGINAL_LABEL}</Badge>}
      {entry.bill?.bill_text_url != null && (
        <LinkProposedBillUnderTitle
          href={entry.bill.bill_text_url}
          isOnReadingsOnPhones={isBillLinkOnReadingsOnPhones}
        />
      )}
    </>
  )
}

interface RowActRepealProps {
  repealDate: string
  repealStatus: string
}

// NOTE: the date comes from SSO's link to its repealed copy and the caption is the status word SSO prints, Repealed, Expired or Spent. No reading falls after it, so it heads the list. The row prints no title, because it would repeat the page's, as a revised edition with the Act's own title prints none.
export function RowActRepeal({ repealDate, repealStatus }: RowActRepealProps) {
  return (
    <ItemDated
      markerClassName={TIMELINE_DATED_HOLLOW_MARKER_CLASS_NAME}
      date={formatSittingDate(repealDate)}
      caption={repealStatus}
    >
      {null}
    </ItemDated>
  )
}

export function RowActEvent({ event, actTitle, isOriginal }: RowActEventProps) {
  if ('selectCommitteeReport' in event) {
    return (
      <ItemDated
        markerClassName={TIMELINE_DATED_HOLLOW_MARKER_CLASS_NAME}
        date={
          <span className="font-medium">
            <LinkExternal href={event.selectCommitteeReport.pdf_url}>
              {formatSittingDate(event.selectCommitteeReport.presentation_date)}
            </LinkExternal>
          </span>
        }
        caption={SELECT_COMMITTEE_REPORT_LABEL}
      >
        <span className={TIMELINE_TITLE_CLASS_NAME}>{event.billTitle}</span>
        {event.isLapsedBillNewest && <PopoverLapsed />}
      </ItemDated>
    )
  }

  if (event.kind === ActEventKind.READING) {
    const readingDate = formatSittingDate(event.report.sitting_date)
    return (
      <ItemDated
        markerClassName={TIMELINE_DATED_FILLED_MARKER_CLASS_NAME}
        date={readingDate}
        caption={event.label}
      >
        <Link
          to="/reports/$reportSlug"
          params={{ reportSlug: event.report.report_slug }}
          aria-label={`${getReportHeading(event.report)}, ${event.label}, ${readingDate}`}
          className={cn(
            VISITED_EMPHASISED_LINK_CLASS_NAME,
            TIMELINE_TITLE_CLASS_NAME
          )}
        >
          {event.report.title}
        </Link>
        <TextReportSubtitle subtitle={event.report.subtitle} />
        {event.isNewestReading && (
          <TooltipOtherActs actCount={event.bill.act_count} />
        )}
        {event.isLapsedBillNewest && <PopoverLapsed />}
        {event.billTextUrl !== null && (
          <LinkProposedBill href={event.billTextUrl} />
        )}
      </ItemDated>
    )
  }

  const { entry } = event

  if (event.kind === ActEventKind.REVISED_EDITION) {
    return (
      <ItemDated
        markerClassName={TIMELINE_DATED_GREY_MARKER_CLASS_NAME}
        date={
          entry.commencement_date !== null &&
          formatSittingDate(entry.commencement_date)
        }
        caption={REVISED_EDITION_LABEL}
      >
        <PopoverDefinition definition={REVISED_EDITION_DEFINITION}>
          <span className={DEFINED_TERM_CLASS_NAME}>
            {entry.printed_law_number}
          </span>
        </PopoverDefinition>
        {entry.printed_title !== actTitle && (
          <span className={TIMELINE_TITLE_CLASS_NAME}>
            {entry.printed_title}
          </span>
        )}
      </ItemDated>
    )
  }

  return (
    <ItemDated
      markerClassName={TIMELINE_DATED_HOLLOW_MARKER_CLASS_NAME}
      date={
        entry.commencement_date !== null &&
        formatSittingDate(entry.commencement_date)
      }
      caption={<CaptionInForce entry={entry} />}
    >
      <BodyInForce entry={entry} isOriginal={isOriginal} />
    </ItemDated>
  )
}
