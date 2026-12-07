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
} from '@/constants/acts/constants'
import { ActEventKind } from '@/constants/acts/enums'
import {
  BILL_TEXT_LABEL,
  SELECT_COMMITTEE_REPORT_LABEL,
} from '@/constants/bills/constants'
import { ActHistoryEntryKind } from '@/constants/bills/enums'
import {
  BACKDATED_DEFINITION,
  REVISED_EDITION_DEFINITION,
  TIMELINE_FILLED_MARKER_CLASS_NAME,
  TIMELINE_HOLLOW_MARKER_CLASS_NAME,
  TIMELINE_ITEM_CLASS_NAME,
  TIMELINE_LABEL_CLASS_NAME,
  TIMELINE_TITLE_CLASS_NAME,
  VISITED_EMPHASISED_LINK_CLASS_NAME,
} from '@/constants/constants'
import type { ActEvent } from '@/lib/actTimeline'
import { formatOtherActCount, isEntryBackdated } from '@/lib/actTimeline'
import { formatSittingDate } from '@/lib/format'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface RowActEventProps {
  event: ActEvent
  actTitle: string
  isOriginal: boolean
}

export function RowActEvent({ event, actTitle, isOriginal }: RowActEventProps) {
  if ('selectCommitteeReport' in event) {
    return (
      <li
        className={cn(
          TIMELINE_ITEM_CLASS_NAME,
          TIMELINE_HOLLOW_MARKER_CLASS_NAME
        )}
      >
        <span className="font-medium tabular-nums">
          <LinkExternal href={event.selectCommitteeReport.pdf_url}>
            {formatSittingDate(event.selectCommitteeReport.presentation_date)}
          </LinkExternal>
        </span>
        <span className={TIMELINE_LABEL_CLASS_NAME}>
          {SELECT_COMMITTEE_REPORT_LABEL}
        </span>
        <span className={TIMELINE_TITLE_CLASS_NAME}>{event.billTitle}</span>
      </li>
    )
  }

  if (event.kind === ActEventKind.READING) {
    const otherActCount = event.isNewestReading
      ? formatOtherActCount(event.bill.act_count)
      : null
    const readingDate = formatSittingDate(event.report.sitting_date)
    return (
      <li
        className={cn(
          TIMELINE_ITEM_CLASS_NAME,
          TIMELINE_FILLED_MARKER_CLASS_NAME
        )}
      >
        <span className="tabular-nums">{readingDate}</span>
        <span className={TIMELINE_LABEL_CLASS_NAME}>{event.label}</span>
        <Link
          to="/reports/$reportSlug"
          params={{ reportSlug: event.report.report_slug }}
          aria-label={`${event.report.title}, ${event.label}, ${readingDate}`}
          className={cn(
            VISITED_EMPHASISED_LINK_CLASS_NAME,
            TIMELINE_TITLE_CLASS_NAME
          )}
        >
          {event.report.title}
        </Link>
        {otherActCount !== null && (
          <span className={TIMELINE_LABEL_CLASS_NAME}>{otherActCount}</span>
        )}
        {event.billTextUrl !== null && (
          <span className="text-sm">
            <LinkExternal href={event.billTextUrl}>
              {BILL_TEXT_LABEL}
            </LinkExternal>
          </span>
        )}
      </li>
    )
  }

  const { entry } = event

  function renderEntryBody() {
    if (entry.kind === ActHistoryEntryKind.REVISED_EDITION) {
      return (
        <>
          <PopoverDefinition definition={REVISED_EDITION_DEFINITION}>
            <span
              className={cn(DEFINED_TERM_CLASS_NAME, TIMELINE_LABEL_CLASS_NAME)}
            >
              {entry.printed_law_number}
            </span>
          </PopoverDefinition>
          {entry.printed_title !== actTitle && (
            <span className={TIMELINE_TITLE_CLASS_NAME}>
              {entry.printed_title}
            </span>
          )}
        </>
      )
    }
    if (
      entry.kind === ActHistoryEntryKind.SUBSIDIARY_LEGISLATION ||
      entry.kind === ActHistoryEntryKind.OTHER
    ) {
      return (
        <>
          <span className={TIMELINE_LABEL_CLASS_NAME}>
            {entry.printed_law_number}
          </span>
          <span className={TIMELINE_TITLE_CLASS_NAME}>
            {entry.printed_title}
          </span>
        </>
      )
    }
    return (
      <>
        {entry.commencement_date !== null && (
          <span className={TIMELINE_LABEL_CLASS_NAME}>
            {IN_FORCE_LABEL}
            {isEntryBackdated(entry) && (
              <>
                ,{' '}
                <PopoverDefinition definition={BACKDATED_DEFINITION}>
                  <span className={DEFINED_TERM_CLASS_NAME}>
                    {BACKDATED_LABEL}
                  </span>
                </PopoverDefinition>
              </>
            )}
          </span>
        )}
        <span className={TIMELINE_TITLE_CLASS_NAME}>{entry.printed_title}</span>
      </>
    )
  }

  return (
    <li
      className={cn(
        TIMELINE_ITEM_CLASS_NAME,
        TIMELINE_HOLLOW_MARKER_CLASS_NAME
      )}
    >
      {entry.commencement_date !== null && (
        <span className="tabular-nums">
          {formatSittingDate(entry.commencement_date)}
        </span>
      )}
      {renderEntryBody()}
      {isOriginal && <Badge variant="tag-quiet">{ORIGINAL_LABEL}</Badge>}
    </li>
  )
}
