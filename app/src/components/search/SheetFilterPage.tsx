import {
  Sheet,
  SheetClose,
  SheetContent,
  SheetDescription,
  SheetHeader,
  SheetTitle,
  SheetTrigger,
} from '@/components/ui/sheet'
import { ChevronLeft } from 'lucide-react'
import type { ReactNode } from 'react'

interface SheetFilterPageProps {
  title: string
  trigger: ReactNode
  isOpen: boolean
  onOpenChange: (isOpen: boolean) => void
  children: ReactNode
}

// NOTE: on a phone a list filter opens as a page over the Filters sheet instead of a popover, because the keyboard leaves a popover too little room and it opened upward with its search box off the screen. The page is as tall as the Filters sheet can grow, so its search box sits near the top, above the keyboard. Its back link copies the phone back link on record pages (BreadcrumbAct), and its list keeps the popover's border. Royce's pick of 20 Dec 2026 (inbox round 177, draft 4), for every list filter in a Filters sheet.
// NOTE: the page does not slide up. It takes the Filters sheet's place at once, so its search box is already near the top when it takes focus. Sliding up, the box took focus below the screen, and iPhone Safari scrolled down to show it above the keyboard, which left the box above the screen once the page settled.
export function SheetFilterPage({
  title,
  trigger,
  isOpen,
  onOpenChange,
  children,
}: SheetFilterPageProps) {
  function focusSearchBox(event: Event) {
    event.preventDefault()
    if (!(event.currentTarget instanceof HTMLElement)) return
    event.currentTarget.querySelector('input')?.focus()
  }

  return (
    <Sheet open={isOpen} onOpenChange={onOpenChange}>
      <SheetTrigger asChild>{trigger}</SheetTrigger>
      <SheetContent
        side="bottom"
        showOverlay={false}
        showCloseButton={false}
        isAnimated={false}
        className="h-[90dvh]"
        onOpenAutoFocus={focusSearchBox}
      >
        <SheetHeader className="gap-1">
          <SheetClose className="text-link hover:text-foreground focus-visible:decoration-ring -my-1.5 inline-flex w-fit items-center gap-1 py-3 text-sm font-medium underline-offset-4 outline-hidden transition-colors duration-150 hover:underline focus-visible:underline">
            <ChevronLeft aria-hidden="true" className="size-4" />
            Filters
          </SheetClose>
          <SheetTitle>{title}</SheetTitle>
          <SheetDescription hidden />
        </SheetHeader>
        <div className="flex min-h-0 flex-1 flex-col px-4 pb-4 [&_[data-slot=command-list]]:max-h-none [&_[data-slot=command-list]]:flex-1 [&_[data-slot=command]]:min-h-0 [&_[data-slot=command]]:flex-1 [&_[data-slot=command]]:border">
          {children}
        </div>
      </SheetContent>
    </Sheet>
  )
}
