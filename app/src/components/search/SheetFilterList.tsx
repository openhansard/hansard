import {
  Sheet,
  SheetClose,
  SheetContent,
  SheetDescription,
  SheetTitle,
  SheetTrigger,
} from '@/components/ui/sheet'
import { useVisualViewport } from '@/hooks/useVisualViewport'
import type { ReactNode } from 'react'

const LIST_MARGIN_PX = 16

interface SheetFilterListProps {
  title: string
  trigger: ReactNode
  isOpen: boolean
  onOpenChange: (isOpen: boolean) => void
  children: ReactNode
}

// NOTE: on a phone a list filter opens near the top of the screen instead of under its field, because the keyboard leaves a list under the field too little room and it opened upward with its search box off the screen. The box copies the desktop popover, and a tap anywhere outside it closes it, as the selects on the same Filters sheet do. Royce's ruling of 20 Dec 2026, which replaced the page with a back link he picked that morning (inbox round 177, draft 4).
// NOTE: the box follows the visual viewport, which shrinks under iPhone Safari's keyboard while the layout viewport and dvh do not, so its rows end above the keyboard and its search box stays in view.
// NOTE: the box has its own overlay, made transparent, because the Filters sheet's scroll lock cancels every touch drag outside its own layers, and a nested sheet with no overlay is not one of them, so the list could not be scrolled with a finger.
// NOTE: the box does not slide in. Sliding, the search box took focus below the screen, and iPhone Safari scrolled down to show it above the keyboard, which left the box above the screen once it settled.
export function SheetFilterList({
  title,
  trigger,
  isOpen,
  onOpenChange,
  children,
}: SheetFilterListProps) {
  const { top, height } = useVisualViewport()

  function focusSearchBox(event: Event) {
    event.preventDefault()
    if (!(event.currentTarget instanceof HTMLElement)) return
    event.currentTarget.querySelector('input')?.focus()
  }

  return (
    <Sheet open={isOpen} onOpenChange={onOpenChange}>
      <SheetTrigger asChild>{trigger}</SheetTrigger>
      <SheetContent
        side="top"
        overlayClassName="bg-transparent"
        showCloseButton={false}
        isAnimated={false}
        className="bg-popover text-popover-foreground inset-x-4 gap-0 rounded-md border shadow-md transition-none [&_[data-slot=command]]:min-h-0"
        style={{
          top: top + LIST_MARGIN_PX,
          maxHeight: height - 2 * LIST_MARGIN_PX,
        }}
        onOpenAutoFocus={focusSearchBox}
      >
        <SheetClose className="sr-only">Close</SheetClose>
        <SheetTitle className="sr-only">{title}</SheetTitle>
        <SheetDescription hidden />
        {children}
      </SheetContent>
    </Sheet>
  )
}
