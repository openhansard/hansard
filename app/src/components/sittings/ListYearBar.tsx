import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { MouseEvent } from 'react'
import { useEffect, useRef } from 'react'

interface ListYearBarProps {
  years: number[]
  activeYear: number | undefined
  onJumpToYear: (event: MouseEvent<HTMLAnchorElement>) => void
}

export function ListYearBar({
  years,
  activeYear,
  onJumpToYear,
}: ListYearBarProps) {
  const barRef = useRef<HTMLElement>(null)

  useEffect(
    function keepActiveYearInView() {
      const bar = barRef.current
      const link = bar?.querySelector<HTMLElement>('[aria-current="location"]')
      if (!bar || !link) return
      bar.scrollLeft =
        link.offsetLeft + link.offsetWidth / 2 - bar.clientWidth / 2
    },
    [activeYear]
  )

  return (
    <nav
      ref={barRef}
      aria-label="Years"
      className="bg-background border-separator sticky top-0 z-10 -mx-5 -mt-6 snap-x snap-mandatory scroll-pl-5 [scrollbar-width:none] overflow-x-auto border-b sm:mx-0 sm:scroll-pl-0 md:hidden"
    >
      <ol className="flex w-max gap-5 px-5 sm:gap-6 sm:px-0">
        {years.map((year) => (
          <li key={year} className="snap-start">
            <Link
              to="/sittings-dev"
              search={{ year }}
              hash={String(year)}
              onClick={onJumpToYear}
              aria-current={year === activeYear ? 'location' : undefined}
              className={cn(
                'focus-visible:decoration-ring flex h-11 min-w-9 items-center justify-center border-b-2 border-transparent text-sm tabular-nums outline-hidden hover:underline focus-visible:underline sm:h-10',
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
    </nav>
  )
}
