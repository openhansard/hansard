import { formatParliament } from '@/lib/format'
import type { ParliamentYearLinks } from '@/lib/sittingsByYear'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { MouseEvent } from 'react'
import { useEffect, useRef } from 'react'

interface ListYearColumnProps {
  parliamentYearLinks: ParliamentYearLinks[]
  activeHash: string | undefined
  onJumpToYear: (event: MouseEvent<HTMLAnchorElement>) => void
}

export function ListYearColumn({
  parliamentYearLinks,
  activeHash,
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
    [activeHash]
  )

  return (
    <nav
      ref={columnRef}
      aria-label="Years"
      className="sticky top-0 hidden max-h-screen [scrollbar-width:none] overflow-y-auto pt-1 pb-4 md:block"
    >
      {parliamentYearLinks.map(({ parliamentNumber, yearLinks }) => (
        <div key={parliamentNumber} className="mt-3.5 first:mt-0">
          <p className="text-muted-foreground text-[13px] leading-5">
            {formatParliament(parliamentNumber)}
          </p>
          <ol className="flex flex-wrap gap-x-3">
            {yearLinks.map(({ year, hash }) => (
              <li key={year}>
                <Link
                  to="/sittings-dev"
                  search={{ year }}
                  hash={hash}
                  onClick={onJumpToYear}
                  aria-current={hash === activeHash ? 'location' : undefined}
                  className={cn(
                    'focus-visible:decoration-ring flex h-8 min-w-9 items-center justify-center border-b-2 border-transparent text-sm tabular-nums outline-hidden hover:underline focus-visible:underline',
                    hash === activeHash
                      ? 'border-primary-border text-foreground font-semibold'
                      : 'text-link'
                  )}
                >
                  {year}
                </Link>
              </li>
            ))}
          </ol>
        </div>
      ))}
    </nav>
  )
}
