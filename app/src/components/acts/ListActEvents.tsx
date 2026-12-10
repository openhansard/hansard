import { RowActEvent } from '@/components/acts/RowActEvent'
import { ActEventKind } from '@/constants/acts/enums'
import type { ActEvent } from '@/lib/actTimeline'

function getActEventKey(event: ActEvent): string {
  if ('selectCommitteeReport' in event) {
    return `${event.entryOrdinal}-select-committee-${event.selectCommitteeReport.parliament_report_id}`
  }
  return event.kind === ActEventKind.READING
    ? `${event.entryOrdinal}-${event.report.report_slug}`
    : `${event.entry.ordinal}`
}

interface ListActEventsProps {
  events: ActEvent[]
  actTitle: string
  originalOrdinal: number | null
}

export function ListActEvents({
  events,
  actTitle,
  originalOrdinal,
}: ListActEventsProps) {
  if (events.length === 0) {
    return (
      <p className="text-muted-foreground text-sm">
        No history matches the filter.
      </p>
    )
  }

  return (
    <ol>
      {events.map((event) => (
        <RowActEvent
          key={getActEventKey(event)}
          event={event}
          actTitle={actTitle}
          isOriginal={
            event.kind !== ActEventKind.READING &&
            event.entry.ordinal === originalOrdinal
          }
        />
      ))}
    </ol>
  )
}
