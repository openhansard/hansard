import { LEGISLATURES_NAV_LABEL } from '@/constants/seats/constants'
import type { Legislature } from '@/lib/legislatureSeating'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { useEffect, useRef } from 'react'

interface ListLegislatureColumnProps {
  legislatureGroups: Legislature[][]
  legislatureKey: string
}

// Copies the Sittings year column (ListYearColumn), one legislature to a line. The page's column is 16rem, not the Sittings 14.5rem, so the longest label, an Assembly's, fits on one line
export function ListLegislatureColumn({
  legislatureGroups,
  legislatureKey,
}: ListLegislatureColumnProps) {
  const columnRef = useRef<HTMLElement>(null)

  useEffect(
    function keepChosenLegislatureInView() {
      const column = columnRef.current
      const link = column?.querySelector<HTMLElement>('[aria-current="page"]')
      if (!column || !link) return
      column.scrollTop =
        link.offsetTop + link.offsetHeight / 2 - column.clientHeight / 2
    },
    [legislatureKey]
  )

  return (
    <nav
      ref={columnRef}
      aria-label={LEGISLATURES_NAV_LABEL}
      className="sticky top-8 hidden max-h-[calc(100vh-2rem)] [scrollbar-width:none] overflow-y-auto pb-4 md:block"
    >
      {legislatureGroups.map((legislatures) => (
        <ol key={legislatures[0].key} className="mt-3.5 first:mt-0">
          {legislatures.map((legislature) => (
            <li key={legislature.key}>
              <Link
                to="/seats/{-$legislatureKey}"
                params={{ legislatureKey: legislature.key }}
                aria-current={
                  legislature.key === legislatureKey ? 'page' : undefined
                }
                className={cn(
                  'focus-visible:decoration-ring inline-flex h-8 items-center border-b-2 border-transparent text-sm whitespace-nowrap tabular-nums outline-hidden hover:underline focus-visible:underline',
                  legislature.key === legislatureKey
                    ? 'border-primary-border text-foreground font-semibold'
                    : 'text-link'
                )}
              >
                {legislature.label}
              </Link>
            </li>
          ))}
        </ol>
      ))}
    </nav>
  )
}
