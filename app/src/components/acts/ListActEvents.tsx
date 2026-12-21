import { RowActEvent } from '@/components/acts/RowActEvent'
import { RowActGroup } from '@/components/acts/RowActGroup'
import { ALL_EVENTS_TAB } from '@/constants/acts/constants'
import { ActEventKind } from '@/constants/acts/enums'
import type {
  ActEvent,
  ActEventTab,
  ActGroup,
  ActLawGroup,
} from '@/lib/actTimeline'
import type { ReactNode } from 'react'

function getActEventKey(event: ActEvent): string {
  if ('selectCommitteeReport' in event) {
    return `${event.entryOrdinal}-select-committee-${event.selectCommitteeReport.parliament_report_id}`
  }
  return event.kind === ActEventKind.READING
    ? `${event.entryOrdinal}-${event.report.report_slug}`
    : `${event.entry.ordinal}`
}

function getActLawGroupKey(group: ActLawGroup): string {
  return group.entry === null ? group.bill.bill_key : `${group.entry.ordinal}`
}

interface ListActEventsProps {
  events: ActEvent[]
  groups: ActGroup[]
  tab: ActEventTab
  actTitle: string
  originalOrdinal: number | null
  repealRow: ReactNode
}

export function ListActEvents({
  events,
  groups,
  tab,
  actTitle,
  originalOrdinal,
  repealRow,
}: ListActEventsProps) {
  function renderEvent(event: ActEvent) {
    return (
      <RowActEvent
        key={getActEventKey(event)}
        event={event}
        actTitle={actTitle}
        isOriginal={
          event.kind !== ActEventKind.READING &&
          event.entry.ordinal === originalOrdinal
        }
      />
    )
  }

  if (tab !== ALL_EVENTS_TAB) {
    return (
      <ol>{events.filter((event) => event.kind === tab).map(renderEvent)}</ol>
    )
  }

  return (
    <ol>
      {repealRow}
      {groups.map((group) =>
        group.entry === null && group.bill === null ? (
          renderEvent(group.readings[0])
        ) : (
          <RowActGroup
            key={getActLawGroupKey(group)}
            group={group}
            actTitle={actTitle}
            isOriginal={
              group.entry !== null && group.entry.ordinal === originalOrdinal
            }
          />
        )
      )}
    </ol>
  )
}
