import { BarWhoSpoke } from '@/components/reports/BarWhoSpoke'
import { ColumnWhoSpoke } from '@/components/reports/ColumnWhoSpoke'
import { IconWhoSpoke } from '@/components/reports/IconWhoSpoke'
import {
  WHO_SPOKE_COLUMN_QUERY,
  WHO_SPOKE_RETURN_STATE_KEY,
} from '@/constants/reports/constants'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import { useReadingPlace } from '@/hooks/useReadingPlace'
import { setOpenWhoSpokeList, useWhoSpoke } from '@/hooks/useWhoSpoke'
import { pickSpeech } from '@/lib/pickSpeech'
import { cn } from '@/lib/utils'
import type { WhoSpokeEntry } from '@/lib/whoSpoke'
import { useRouter } from '@tanstack/react-router'
import { useEffect, type ReactNode } from 'react'

// The router reads nothing new on Back, so the place is restored here, after its own scroll
function returnToPlace(event: PopStateEvent) {
  const scrollY = event.state?.[WHO_SPOKE_RETURN_STATE_KEY]
  if (typeof scrollY !== 'number') return
  requestAnimationFrame(() => window.scrollTo(0, scrollY))
}

interface SectionWhoSpokeProps {
  entries: WhoSpokeEntry[]
  reportSlug: string
  children: ReactNode
}

// The report's text, with its turns beside it or behind an icon on a wide screen and in a bar at the top on a narrower one
export function SectionWhoSpoke({
  entries,
  reportSlug,
  children,
}: SectionWhoSpokeProps) {
  const router = useRouter()
  const { isMatching: hasColumn } = useMediaQuery(WHO_SPOKE_COLUMN_QUERY)
  const { isHidden, openList } = useWhoSpoke()
  const { textRef, currentOrdinal, isPastTop, isPastActions } = useReadingPlace(
    entries,
    openList
  )
  const isColumnShown = hasColumn && !isHidden
  const isIconShown = hasColumn && isHidden && isPastActions
  useEffect(function listenForBack() {
    window.addEventListener('popstate', returnToPlace)
    return function leaveReport() {
      window.removeEventListener('popstate', returnToPlace)
      setOpenWhoSpokeList(null)
    }
  }, [])

  // Back at the top, the bar leaves and takes its open list with it
  useEffect(
    function closeListWithBar() {
      if (!isPastTop) return
      return () => setOpenWhoSpokeList(null)
    },
    [isPastTop]
  )

  // The icon does the same
  useEffect(
    function closeListWithIcon() {
      if (!isPastActions) return
      return () => setOpenWhoSpokeList(null)
    },
    [isPastActions]
  )

  function pickTurn(entry: WhoSpokeEntry) {
    pickSpeech(entry, reportSlug, router.state.location.href)
  }

  return (
    <div
      ref={textRef}
      className={cn(
        'relative',
        // The column's 260px and a 16px gap leave Standard text its full 70ch beside the copy buttons, so opening the list doesn't re-wrap it
        isColumnShown && 'xl:pr-69 print:pr-0'
      )}
    >
      {children}
      {isColumnShown && (
        <ColumnWhoSpoke
          entries={entries}
          currentOrdinal={currentOrdinal}
          onPick={pickTurn}
        />
      )}
      {isIconShown && (
        <IconWhoSpoke
          entries={entries}
          reportSlug={reportSlug}
          currentOrdinal={currentOrdinal}
        />
      )}
      {!hasColumn && isPastTop && (
        <BarWhoSpoke
          entries={entries}
          reportSlug={reportSlug}
          currentOrdinal={currentOrdinal}
        />
      )}
    </div>
  )
}
