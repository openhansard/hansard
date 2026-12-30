import { WHO_SPOKE_READING_LINE_PX } from '@/constants/reports/constants'
import type { WhoSpokeList } from '@/hooks/useWhoSpoke'
import { buildSpeechAnchorId } from '@/lib/utils'
import type { WhoSpokeEntry } from '@/lib/whoSpoke'
import { useEffect, useRef, useState } from 'react'

const LINE_BELOW_LIST_PX = 44

// The turn being read, and whether the reader has scrolled past the header's buttons and the top of the text
export function useReadingPlace(
  entries: WhoSpokeEntry[],
  openList: WhoSpokeList | null
) {
  const textRef = useRef<HTMLDivElement>(null)
  const [currentOrdinal, setCurrentOrdinal] = useState<number | null>(null)
  const [isPastTop, setIsPastTop] = useState<boolean>(false)
  const [isPastActions, setIsPastActions] = useState<boolean>(false)

  useEffect(
    function trackReadingPlace() {
      function readPlace() {
        // An open list hangs over the top of the text, so reading starts below it
        const list = document.querySelector(
          '[data-who-spoke-cover][data-state=open]'
        )
        const readingLine = Math.max(
          WHO_SPOKE_READING_LINE_PX,
          list ? list.getBoundingClientRect().bottom + LINE_BELOW_LIST_PX : 0
        )
        const current = [...entries].reverse().find((entry) => {
          const start = document.getElementById(
            buildSpeechAnchorId(entry.startOrdinal)
          )
          return (
            start !== null && start.getBoundingClientRect().top <= readingLine
          )
        })
        setCurrentOrdinal(current?.ordinal ?? null)
        const text = textRef.current
        setIsPastTop(text !== null && text.getBoundingClientRect().top < 0)
        const actions = document.querySelector('[data-report-actions]')
        setIsPastActions(
          actions !== null && actions.getBoundingClientRect().bottom < 0
        )
      }
      readPlace()
      // A list that has just opened is placed a frame later
      const frame = requestAnimationFrame(() =>
        requestAnimationFrame(readPlace)
      )
      window.addEventListener('scroll', readPlace, { passive: true })
      window.addEventListener('resize', readPlace)
      return function stopTrackingReadingPlace() {
        cancelAnimationFrame(frame)
        window.removeEventListener('scroll', readPlace)
        window.removeEventListener('resize', readPlace)
      }
    },
    [entries, openList]
  )

  return { textRef, currentOrdinal, isPastTop, isPastActions }
}
