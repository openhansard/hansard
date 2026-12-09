import type { PointerEvent } from 'react'
import { useId, useSyncExternalStore } from 'react'

// Radix keeps a tooltip open while the pointer heads toward it and blocks every other trigger until the pointer gets there, so a pointer sliding along a row of squares or bars kept showing the last one's tooltip. Here the last trigger the pointer enters opens, and the tooltip can still be hovered wherever it covers no other trigger
let openTooltipId: string | null = null
const openTooltipListeners = new Set<() => void>()

const TOOLTIP_ID_ATTRIBUTE = 'data-adjacent-tooltip-id'

function setOpenTooltipId(tooltipId: string | null) {
  openTooltipId = tooltipId
  openTooltipListeners.forEach((listener) => listener())
}

function subscribeToOpenTooltip(listener: () => void) {
  openTooltipListeners.add(listener)
  return () => {
    openTooltipListeners.delete(listener)
  }
}

// An open tooltip can lie over the squares or bars beside its own, as a lower line's tooltip lies over the line above. A pointer on the tooltip over one of them opens that one, as the pointer would with no tooltip in the way
function openTriggerUnderTooltip(event: PointerEvent) {
  if (event.pointerType === 'touch') return
  const coveredTooltipId =
    document
      .elementsFromPoint(event.clientX, event.clientY)
      .find((element) => element.hasAttribute(TOOLTIP_ID_ATTRIBUTE))
      ?.getAttribute(TOOLTIP_ID_ATTRIBUTE) ?? null
  if (coveredTooltipId === null || coveredTooltipId === openTooltipId) return
  setOpenTooltipId(coveredTooltipId)
}

export function useAdjacentTooltip() {
  const tooltipId = useId()
  const isOpen = useSyncExternalStore(
    subscribeToOpenTooltip,
    () => openTooltipId === tooltipId
  )

  function openTooltip() {
    setOpenTooltipId(tooltipId)
  }

  // A finger entering a trigger is a tap, which keeps the trigger's own click
  function openOnPointerEnter(event: PointerEvent) {
    if (event.pointerType === 'touch') return
    openTooltip()
  }

  function setIsOpen(isNowOpen: boolean) {
    if (isNowOpen) openTooltip()
    else if (openTooltipId === tooltipId) setOpenTooltipId(null)
  }

  const triggerProps = {
    [TOOLTIP_ID_ATTRIBUTE]: tooltipId,
    onPointerEnter: openOnPointerEnter,
  }
  const contentProps = { onPointerMove: openTriggerUnderTooltip }

  return { isOpen, openTooltip, setIsOpen, triggerProps, contentProps }
}
