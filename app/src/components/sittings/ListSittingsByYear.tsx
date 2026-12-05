import { HeadingSection } from '@/components/layout/HeadingSection'
import { RowSitting } from '@/components/sittings/RowSitting'
import { scrollAgainWhenFontsLoad } from '@/lib/scrollAgain'
import {
  formatParliamentRunLabel,
  getRunAnchorIds,
  isRunAnchorId,
} from '@/lib/sittingsByYear'
import type { SittingYear } from '@/lib/sittingYears'
import { useLocation } from '@tanstack/react-router'
import { Fragment, useEffect } from 'react'

interface ListSittingsByYearProps {
  sittingYears: SittingYear[]
}

export function ListSittingsByYear({ sittingYears }: ListSittingsByYearProps) {
  const hash = useLocation({ select: (location) => location.hash })

  useEffect(
    function scrollToLinkedRunLabel() {
      const runLabel = isRunAnchorId(hash)
        ? document.getElementById(hash)
        : null
      if (runLabel === null) return
      runLabel.scrollIntoView()
      runLabel.focus({ preventScroll: true })
      return scrollAgainWhenFontsLoad({
        fontsReady: document.fonts.ready,
        getScrollY: () => window.scrollY,
        scroll: () => runLabel.scrollIntoView(),
      })
    },
    [hash]
  )

  return (
    <div className="space-y-8">
      {sittingYears.map(({ year, runs }) => {
        const runAnchorIds = getRunAnchorIds(year, runs)
        return (
          <section key={year} data-year={year}>
            <HeadingSection
              id={String(year)}
              name={String(year)}
              className="mb-1"
              headingClassName="scroll-mt-14 font-serif text-xl md:scroll-mt-4 lg:text-2xl"
            />
            {runs.map((run, index) => (
              <Fragment key={run.sittings[0].sitting_date}>
                <p
                  id={runAnchorIds[index]}
                  tabIndex={runAnchorIds[index] === undefined ? undefined : -1}
                  className="text-muted-foreground mt-4 scroll-mt-14 pb-1 text-sm font-medium outline-hidden first-of-type:mt-0 md:scroll-mt-4"
                >
                  {formatParliamentRunLabel(run)}
                </p>
                <ol>
                  {run.sittings.map((sitting) => (
                    <RowSitting
                      key={sitting.sitting_date}
                      sitting={sitting}
                      year={year}
                    />
                  ))}
                </ol>
              </Fragment>
            ))}
          </section>
        )
      })}
    </div>
  )
}
