import type { PointerEvent } from 'react'
import { useId, useSyncExternalStore } from 'react'

// Radix keeps a tooltip open while the pointer heads toward it and blocks every other trigger until the pointer gets there, so a pointer sliding along a row of squares or bars kept showing the last one's tooltip. Here the last trigger the pointer enters opens, and the tooltip can still be hovered: the pointer reaches it by moving straight up from its trigger
let openTooltipId: string | null = null
const openTooltipListeners = new Set<() => void>()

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

  return { isOpen, openTooltip, openOnPointerEnter, setIsOpen }
}
