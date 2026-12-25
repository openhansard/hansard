import { groupYearsByDecade } from '@/lib/sittingsByYear'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { useEffect, useRef } from 'react'

interface ListBudgetYearColumnProps {
  years: number[]
  activeYear: number | undefined
}

export function ListBudgetYearColumn({
  years,
  activeYear,
}: ListBudgetYearColumnProps) {
  const columnRef = useRef<HTMLElement>(null)

  useEffect(
    function keepActiveYearInView() {
      const column = columnRef.current
      const link = column?.querySelector<HTMLElement>('[aria-current="page"]')
      if (!column || !link) return
      column.scrollTop =
        link.offsetTop + link.offsetHeight / 2 - column.clientHeight / 2
    },
    [activeYear]
  )

  return (
    <nav
      ref={columnRef}
      aria-label="Years"
      className="sticky top-8 hidden max-h-[calc(100vh-2rem)] [scrollbar-width:none] overflow-y-auto pb-4 md:block print:hidden"
    >
      {groupYearsByDecade(years).map((decadeYears) => (
        <ol
          key={decadeYears[0]}
          className="mt-3.5 grid grid-cols-5 gap-x-3 first:mt-0"
        >
          {decadeYears.map((year) => (
            <li key={year}>
              <Link
                to="/budgets/$year"
                params={{ year: String(year) }}
                aria-current={year === activeYear ? 'page' : undefined}
                className={cn(
                  'focus-visible:decoration-ring flex h-8 min-w-9 items-center justify-center border-b-2 border-transparent text-sm tabular-nums outline-hidden hover:underline focus-visible:underline',
                  year === activeYear
                    ? 'border-primary-border text-foreground font-semibold'
                    : 'text-link'
                )}
              >
                {year}
              </Link>
            </li>
          ))}
        </ol>
      ))}
    </nav>
  )
}
