import { JUMP_TO_TOP_EVENT } from '@/constants/layout/constants'
import { useEffect, useState } from 'react'

// A link to a year lands with the space above it already on screen, and the
// router scrolls to the top on the way there. Watching for an upward scroll
// only once the list starting at that year is shown keeps both from loading
// the year above. Pressing Top forgets the scroll up, because otherwise the
// year above loads over the page heading and the page scrolls down past it to
// hold the reader's year in place.
export function useHasScrolledUp(shownStartYear: number | undefined) {
  const [scrolledUpStartYear, setScrolledUpStartYear] = useState<
    number | undefined
  >(undefined)
  const hasScrolledUp =
    shownStartYear !== undefined && scrolledUpStartYear === shownStartYear

  useEffect(
    function watchForScrollUp() {
      if (shownStartYear === undefined || hasScrolledUp) return
      let lastScrollY = window.scrollY
      function recordScrollUp() {
        if (window.scrollY < lastScrollY) {
          setScrolledUpStartYear(shownStartYear)
        }
        lastScrollY = window.scrollY
      }
      window.addEventListener('scroll', recordScrollUp, { passive: true })
      return () => window.removeEventListener('scroll', recordScrollUp)
    },
    [shownStartYear, hasScrolledUp]
  )

  useEffect(function forgetScrollUpOnJumpToTop() {
    function forgetScrollUp() {
      setScrolledUpStartYear(undefined)
    }
    window.addEventListener(JUMP_TO_TOP_EVENT, forgetScrollUp)
    return () => window.removeEventListener(JUMP_TO_TOP_EVENT, forgetScrollUp)
  }, [])

  return { hasScrolledUp }
}
