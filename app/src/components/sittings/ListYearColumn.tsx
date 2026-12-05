import { groupYearsByDecade } from '@/lib/sittingsByYear'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { MouseEvent } from 'react'
import { useEffect, useRef } from 'react'

interface ListYearColumnProps {
  years: number[]
  activeYear: number | undefined
  onJumpToYear: (event: MouseEvent<HTMLAnchorElement>) => void
}

export function ListYearColumn({
  years,
  activeYear,
  onJumpToYear,
}: ListYearColumnProps) {
  const columnRef = useRef<HTMLElement>(null)

  useEffect(
    function keepActiveYearInView() {
      const column = columnRef.current
      const link = column?.querySelector<HTMLElement>(
        '[aria-current="location"]'
      )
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
      className="sticky top-8 hidden max-h-[calc(100vh-2rem)] [scrollbar-width:none] overflow-y-auto pb-4 md:block"
    >
      {groupYearsByDecade(years).map((decadeYears) => (
        <ol
          key={decadeYears[0]}
          className="mt-3.5 grid grid-cols-5 gap-x-3 first:mt-0"
        >
          {decadeYears.map((year) => (
            <li key={year}>
              <Link
                to="/sittings"
                search={{ year }}
                hash={String(year)}
                onClick={onJumpToYear}
                aria-current={year === activeYear ? 'location' : undefined}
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
