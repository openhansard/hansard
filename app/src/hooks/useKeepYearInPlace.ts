import { useEffect, useLayoutEffect, useRef } from 'react'

interface YearSectionPosition {
  year: number
  documentTop: number
}

interface UseKeepYearInPlaceOptions {
  newestYear: number | undefined
  canLoadNewerYear: boolean
  isLoadingNewerYear: boolean
  isLoadNewerYearError: boolean
}

function getYearSectionPosition(year: number): YearSectionPosition | undefined {
  const section = document.querySelector(`section[data-year="${year}"]`)
  if (section === null) return undefined
  return {
    year,
    documentTop: section.getBoundingClientRect().top + window.scrollY,
  }
}

// Newer years load above the one the reader is on, so the page scrolls down by
// the height that landed above it. The browser's own scroll anchoring is off
// while the page is open, because where a browser has it, it would move the
// page a second time.
export function useKeepYearInPlace({
  newestYear,
  canLoadNewerYear,
  isLoadingNewerYear,
  isLoadNewerYearError,
}: UseKeepYearInPlaceOptions) {
  const lastPosition = useRef<YearSectionPosition | undefined>(undefined)

  useEffect(function turnOffScrollAnchoring() {
    document.body.style.overflowAnchor = 'none'
    return () => {
      document.body.style.overflowAnchor = ''
    }
  }, [])

  useLayoutEffect(
    function scrollPastWhatLandedAbove() {
      const last = lastPosition.current
      const current =
        last === undefined ? undefined : getYearSectionPosition(last.year)
      if (last !== undefined && current !== undefined) {
        window.scrollBy(0, current.documentTop - last.documentTop)
      }
      lastPosition.current =
        newestYear === undefined
          ? undefined
          : getYearSectionPosition(newestYear)
    },
    [newestYear, canLoadNewerYear, isLoadingNewerYear, isLoadNewerYearError]
  )
}
