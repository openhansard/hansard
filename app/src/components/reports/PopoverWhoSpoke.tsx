import { HeadingWhoSpoke } from '@/components/reports/HeadingWhoSpoke'
import { ListWhoSpoke } from '@/components/reports/ListWhoSpoke'
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from '@/components/ui/popover'
import {
  POPOVER_COLLISION_PADDING,
  WHO_SPOKE_BAR_LIST_SHARE,
  WHO_SPOKE_COLUMN_QUERY,
  WHO_SPOKE_COLUMN_WIDTH_CLASS_NAME,
} from '@/constants/reports/constants'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import {
  setOpenWhoSpokeList,
  useWhoSpoke,
  type WhoSpokeList,
} from '@/hooks/useWhoSpoke'
import { showWhoSpoke } from '@/lib/moveWhoSpoke'
import { pickSpeech } from '@/lib/pickSpeech'
import { cn } from '@/lib/utils'
import type { WhoSpokeEntry } from '@/lib/whoSpoke'
import { useRouter } from '@tanstack/react-router'
import { useRef, useState, type ReactNode } from 'react'

interface PopoverWhoSpokeProps {
  list: WhoSpokeList
  entries: WhoSpokeEntry[]
  reportSlug: string
  currentOrdinal?: number | null
  align: 'start' | 'end'
  trigger: ReactNode
}

// NOTE: the Timeline control (PopoverTimeline) with turns in place of readings. It stays open after a pick, so a reader can look through several speeches, and closes on a press outside it or Escape. Royce's ruling of 17 Dec 2026.
export function PopoverWhoSpoke({
  list,
  entries,
  reportSlug,
  currentOrdinal,
  align,
  trigger,
}: PopoverWhoSpokeProps) {
  const router = useRouter()
  const { openList } = useWhoSpoke()
  const triggerRef = useRef<HTMLButtonElement>(null)
  const contentRef = useRef<HTMLDivElement>(null)
  const { isMatching: hasColumn } = useMediaQuery(WHO_SPOKE_COLUMN_QUERY)
  const [alignOffset, setAlignOffset] = useState<number>(0)

  // Beside the text, the header's popup ends where the sidebar would
  function measureAlignOffset() {
    const button = triggerRef.current
    const actions = button?.closest('[data-report-actions]')
    if (!hasColumn || !button || !actions) return 0
    return (
      button.getBoundingClientRect().right -
      actions.getBoundingClientRect().right
    )
  }

  function changeOpen(isOpen: boolean) {
    if (isOpen) setAlignOffset(measureAlignOffset())
    setOpenWhoSpokeList(isOpen ? list : null)
  }

  function hasTriggerLeft() {
    const button = triggerRef.current
    return button !== null && button.getBoundingClientRect().bottom < 0
  }

  // Focusing a button that has left the screen would scroll the page back to it
  function stayOnSpeech(event: Event) {
    if (hasTriggerLeft()) event.preventDefault()
  }

  function pickTurn(entry: WhoSpokeEntry) {
    // The speech lands under the list in the bar, which takes less than half the screen
    const listHeight = Math.min(
      contentRef.current?.offsetHeight ?? 0,
      window.innerHeight * WHO_SPOKE_BAR_LIST_SHARE
    )
    const barHeight = triggerRef.current?.parentElement?.offsetHeight ?? 0
    pickSpeech(
      entry,
      reportSlug,
      router.state.location.href,
      hasColumn ? 0 : listHeight + barHeight
    )
    // A list opened in the header leaves the screen with its button, so the icon or the bar takes it over
    if (list.startsWith('header') && hasTriggerLeft()) {
      setOpenWhoSpokeList(hasColumn ? 'icon' : 'bar')
    }
  }

  function keepOpen(event: Event) {
    event.preventDefault()
  }

  return (
    <Popover open={openList === list} onOpenChange={changeOpen}>
      <PopoverTrigger asChild ref={triggerRef}>
        {trigger}
      </PopoverTrigger>
      <PopoverContent
        ref={contentRef}
        align={align}
        collisionPadding={POPOVER_COLLISION_PADDING}
        aria-label="Who spoke"
        onFocusOutside={keepOpen}
        onCloseAutoFocus={stayOnSpeech}
        alignOffset={alignOffset}
        // A list below the column widths hangs over the text, so reading starts under it
        data-who-spoke-cover={hasColumn ? undefined : true}
        className={cn(
          'flex flex-col overflow-hidden p-0',
          hasColumn
            ? WHO_SPOKE_COLUMN_WIDTH_CLASS_NAME
            : 'w-[min(28rem,calc(100vw-2.5rem))]',
          list === 'bar'
            ? 'max-h-[min(40vh,var(--radix-popover-content-available-height))]'
            : 'max-h-[min(36rem,var(--radix-popover-content-available-height))]'
        )}
      >
        {hasColumn && (
          <div className="pt-2 pr-3">
            <HeadingWhoSpoke action="move to sidebar" onAction={showWhoSpoke} />
          </div>
        )}
        <div
          data-who-spoke-list
          className="relative min-h-0 [scrollbar-width:none] overflow-y-auto"
        >
          <ListWhoSpoke
            entries={entries}
            currentOrdinal={currentOrdinal}
            onPick={pickTurn}
          />
        </div>
      </PopoverContent>
    </Popover>
  )
}
