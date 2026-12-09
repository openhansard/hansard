import { LEGISLATIVE_ASSEMBLY_LABEL } from '@/constants/constants'
import {
  LEGISLATURES_NAV_LABEL,
  PARLIAMENT_RUN_LABEL,
} from '@/constants/seats/constants'
import type { Legislature } from '@/lib/legislatureSeating'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface ListLegislatureNumbersProps {
  legislatures: Legislature[]
  legislatureKey: string
}

// Copies the heading row of the ministry and person charts (ChartAssemblyHeading over ChartParliamentAxis), oldest first as those charts run, with the links of the Sittings year column (ListYearColumn)
export function ListLegislatureNumbers({
  legislatures,
  legislatureKey,
}: ListLegislatureNumbersProps) {
  const runs = [
    {
      label: LEGISLATIVE_ASSEMBLY_LABEL,
      legislatures: legislatures.filter(
        (legislature) => legislature.assemblyElectionYear !== null
      ),
      runClassName: 'shrink-0',
      itemClassName: 'w-12',
    },
    {
      label: PARLIAMENT_RUN_LABEL,
      legislatures: legislatures.filter(
        (legislature) => legislature.assemblyElectionYear === null
      ),
      runClassName: 'min-w-0 flex-1',
      itemClassName: 'min-w-0 flex-1',
    },
  ]

  return (
    <nav
      aria-label={LEGISLATURES_NAV_LABEL}
      className="hidden items-end gap-x-6 md:flex"
    >
      {runs.map((run) => (
        <div key={run.label} className={run.runClassName}>
          <div className="text-muted-foreground border-separator border-b text-center text-[13px] leading-5">
            {run.label}
          </div>
          <ol className="mt-0.5 flex">
            {run.legislatures.map((legislature) => (
              <li
                key={legislature.key}
                className={cn('flex justify-center', run.itemClassName)}
              >
                <Link
                  to="/seats/{-$legislatureKey}"
                  params={{ legislatureKey: legislature.key }}
                  aria-current={
                    legislature.key === legislatureKey ? 'page' : undefined
                  }
                  className={cn(
                    'focus-visible:decoration-ring flex h-8 w-full max-w-9 items-center justify-center border-b-2 border-transparent text-sm tabular-nums outline-hidden hover:underline focus-visible:underline',
                    legislature.key === legislatureKey
                      ? 'border-primary-border text-foreground font-semibold'
                      : 'text-link'
                  )}
                >
                  <span aria-hidden="true">
                    {legislature.assemblyElectionYear ??
                      legislature.parliamentNumber}
                  </span>
                  <span className="sr-only">{legislature.label}</span>
                </Link>
              </li>
            ))}
          </ol>
        </div>
      ))}
    </nav>
  )
}
