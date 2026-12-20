import { SkeletonInline } from '@/components/layout/SkeletonInline'
import { TabsList, TabsTrigger } from '@/components/ui/tabs'
import { ACT_STATUS_LABELS, ALL_ACTS_LABEL } from '@/constants/acts/constants'
import { ActStatus } from '@/constants/acts/enums'
import { FILTER_ALL, NUMBER_LOCALE } from '@/constants/constants'

interface FormFilterActStatusProps {
  total: number | undefined
  counts: Record<ActStatus, number> | undefined
}

// While the list loads, a bar holds each count's place, as TextMutedCount's
// does, so the tabs do not move when the counts land.
function Count({ count }: { count: number | undefined }) {
  if (count === undefined) return <SkeletonInline className="h-3.5 w-6" />
  return (
    <span className="font-normal tabular-nums">
      {count.toLocaleString(NUMBER_LOCALE)}
    </span>
  )
}

export function FormFilterActStatus({
  total,
  counts,
}: FormFilterActStatusProps) {
  return (
    <TabsList
      variant="line"
      className="mr-auto flex-wrap group-data-[orientation=horizontal]/tabs:h-auto"
    >
      <TabsTrigger value={FILTER_ALL}>
        {ALL_ACTS_LABEL}
        <Count count={total} />
      </TabsTrigger>
      {Object.values(ActStatus).map((status) => (
        <TabsTrigger key={status} value={status}>
          {ACT_STATUS_LABELS[status]}
          <Count count={counts?.[status]} />
        </TabsTrigger>
      ))}
    </TabsList>
  )
}
