import { TabsList, TabsTrigger } from '@/components/ui/tabs'
import {
  ACT_EVENT_KIND_LABELS,
  ALL_EVENTS_LABEL,
  ALL_EVENTS_TAB,
} from '@/constants/acts/constants'
import type { ActEventKind } from '@/constants/acts/enums'
import { NUMBER_LOCALE } from '@/constants/constants'

interface FormFilterActEventsProps {
  availableKinds: ActEventKind[]
  counts: Record<ActEventKind, number>
}

function Count({ count }: { count: number }) {
  return (
    <span className="font-normal tabular-nums">
      {count.toLocaleString(NUMBER_LOCALE)}
    </span>
  )
}

// NOTE: on a phone the tabs stay on one line and scroll sideways to the screen's edge, where the last tab shows cut, so a reader sees there is more. Royce's pick of 20 Dec 2026 (inbox round 177, draft 4).
export function FormFilterActEvents({
  availableKinds,
  counts,
}: FormFilterActEventsProps) {
  const total = availableKinds.reduce((sum, kind) => sum + counts[kind], 0)
  return (
    <TabsList
      variant="line"
      className="mr-auto flex-wrap group-data-[orientation=horizontal]/tabs:h-auto max-sm:-mr-5 max-sm:w-[calc(100%+20px)] max-sm:[scrollbar-width:none] max-sm:flex-nowrap max-sm:justify-start max-sm:overflow-x-auto max-sm:pr-5 max-sm:pb-2 max-sm:*:flex-none"
    >
      <TabsTrigger value={ALL_EVENTS_TAB}>
        {ALL_EVENTS_LABEL}
        <Count count={total} />
      </TabsTrigger>
      {availableKinds.map((kind) => (
        <TabsTrigger key={kind} value={kind}>
          {ACT_EVENT_KIND_LABELS[kind]}
          <Count count={counts[kind]} />
        </TabsTrigger>
      ))}
    </TabsList>
  )
}
