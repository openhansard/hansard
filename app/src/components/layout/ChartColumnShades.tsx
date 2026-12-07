import type { OfficeChartColumn } from '@/lib/officeChart'
import { getOfficeChartColumnKey } from '@/lib/officeChart'
import { cn } from '@/lib/utils'

interface ChartColumnShadesProps {
  columns: OfficeChartColumn[]
  className: string
}

export function ChartColumnShades({
  columns,
  className,
}: ChartColumnShadesProps) {
  return (
    <div
      className={cn(
        'pointer-events-none absolute inset-y-0 right-0 -z-10',
        className
      )}
    >
      {columns.map((column, index) =>
        index % 2 === 0 ? (
          <div
            key={getOfficeChartColumnKey(
              column.parliamentNumber,
              column.legislativeAssemblyElectionYear
            )}
            className="bg-chart-shade absolute inset-y-0"
            style={{
              left: `${(index / columns.length) * 100}%`,
              width: `${100 / columns.length}%`,
            }}
          />
        ) : null
      )}
    </div>
  )
}
