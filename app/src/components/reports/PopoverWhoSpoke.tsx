import { ListWhoSpoke } from '@/components/reports/ListWhoSpoke'
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from '@/components/ui/popover'
import {
  POPOVER_COLLISION_PADDING,
  WHO_SPOKE_BAR_LIST_SHARE,
} from '@/constants/reports/constants'
import {
  setOpenWhoSpokeList,
  useWhoSpoke,
  type WhoSpokeList,
} from '@/hooks/useWhoSpoke'
import { pickSpeech } from '@/lib/pickSpeech'
import { cn } from '@/lib/utils'
import type { WhoSpokeEntry } from '@/lib/whoSpoke'
import { useRouter } from '@tanstack/react-router'
import { useRef, type ReactNode } from 'react'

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

  function changeOpen(isOpen: boolean) {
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
      listHeight + barHeight
    )
    // A list opened in the header leaves the screen with its button, so the bar takes it over
    if (list !== 'bar' && hasTriggerLeft()) setOpenWhoSpokeList('bar')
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
        data-who-spoke-list
        className={cn(
          'relative w-[min(28rem,calc(100vw-2.5rem))] [scrollbar-width:none] overflow-y-auto p-0',
          list === 'bar'
            ? 'max-h-[min(40vh,var(--radix-popover-content-available-height))]'
            : 'max-h-[min(36rem,var(--radix-popover-content-available-height))]'
        )}
      >
        <ListWhoSpoke
          entries={entries}
          currentOrdinal={currentOrdinal}
          onPick={pickTurn}
        />
      </PopoverContent>
    </Popover>
  )
}
