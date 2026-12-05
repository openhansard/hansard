import { ListWhoSpoke } from '@/components/reports/ListWhoSpoke'
import { Button } from '@/components/ui/button'
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from '@/components/ui/popover'
import {
  PICKED_PARAGRAPH_ATTRIBUTE,
  POPOVER_COLLISION_PADDING,
} from '@/constants/reports/constants'
import { replaceAddressWithLink } from '@/lib/address'
import { buildSpeechPermalink } from '@/lib/citation'
import { buildSpeechAnchorId } from '@/lib/utils'
import type { WhoSpokeEntry } from '@/lib/whoSpoke'
import { ChevronDown } from 'lucide-react'
import { useRef, useState } from 'react'

// NOTE: React does not render this attribute, so it stays through re-renders. A CSS animation plays once per element, so a second pick of the same Member rewinds it to show the fade again.
function markPickedParagraph(paragraph: HTMLElement) {
  paragraph.setAttribute(PICKED_PARAGRAPH_ATTRIBUTE, '')
  for (const animation of paragraph.getAnimations({ subtree: true })) {
    animation.currentTime = 0
    animation.play()
  }
}

interface PopoverWhoSpokeProps {
  entries: WhoSpokeEntry[]
  reportSlug: string
  align: 'start' | 'end'
}

// NOTE: the Timeline control (PopoverTimeline) with Members in place of readings. A pick lands on the paragraph as ListSpeeches does on load, and writes its link into the address as a paragraph's actions do on hover, rather than through a hash navigation: once the address holds another paragraph's link, a hash navigation makes the router reload the report at that paragraph instead.
export function PopoverWhoSpoke({
  entries,
  reportSlug,
  align,
}: PopoverWhoSpokeProps) {
  const [isOpen, setIsOpen] = useState<boolean>(false)
  const pickedEntryRef = useRef<WhoSpokeEntry | null>(null)

  function pickMember(entry: WhoSpokeEntry) {
    pickedEntryRef.current = entry
    setIsOpen(false)
  }

  function landOnPickedParagraph(event: Event) {
    const pickedEntry = pickedEntryRef.current
    if (pickedEntry === null) return
    pickedEntryRef.current = null
    event.preventDefault()
    const paragraph = document.getElementById(
      buildSpeechAnchorId(pickedEntry.ordinal)
    )
    if (!paragraph) return
    paragraph.scrollIntoView()
    paragraph.focus({ preventScroll: true })
    markPickedParagraph(paragraph)
    replaceAddressWithLink(
      buildSpeechPermalink(reportSlug, pickedEntry.ordinal, pickedEntry.anchor)
    )
  }

  return (
    <Popover open={isOpen} onOpenChange={setIsOpen}>
      <PopoverTrigger asChild>
        <Button type="button" variant="outline" size="sm">
          Who spoke
          <ChevronDown aria-hidden="true" />
        </Button>
      </PopoverTrigger>
      <PopoverContent
        align={align}
        collisionPadding={POPOVER_COLLISION_PADDING}
        aria-label="Who spoke"
        onCloseAutoFocus={landOnPickedParagraph}
        className="relative max-h-[min(36rem,var(--radix-popover-content-available-height))] w-[min(28rem,calc(100vw-2.5rem))] overflow-y-auto p-0"
      >
        <ListWhoSpoke entries={entries} onPick={pickMember} />
      </PopoverContent>
    </Popover>
  )
}
