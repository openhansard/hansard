import {
  CHART_GRID_CLASS_NAME,
  CHART_TRACK_CLASS_NAME,
  LEGISLATIVE_ASSEMBLY_LABEL,
} from '@/constants/constants'
import type { OfficeChartColumn } from '@/lib/officeChart'
import { cn } from '@/lib/utils'

interface ChartAssemblyHeadingProps {
  columns: OfficeChartColumn[]
  spacerClassName?: string
}

export function ChartAssemblyHeading({
  columns,
  spacerClassName,
}: ChartAssemblyHeadingProps) {
  const termColumnCount = columns.filter(
    (column) => column.legislativeAssemblyElectionYear !== null
  ).length
  if (termColumnCount === 0) return null
  // The term columns always come first, because the Legislative Assembly sat
  // before the first Parliament.
  return (
    <div className={CHART_GRID_CLASS_NAME}>
      <div className={cn('col-[1/3] @max-[480px]:col-1', spacerClassName)} />
      <div className={cn(CHART_TRACK_CLASS_NAME, 'pt-0.5')}>
        <div
          className="text-muted-foreground border-separator border-b text-center text-[13px] leading-5"
          style={{ width: `${(termColumnCount / columns.length) * 100}%` }}
        >
          {LEGISLATIVE_ASSEMBLY_LABEL}
        </div>
      </div>
    </div>
  )
}
