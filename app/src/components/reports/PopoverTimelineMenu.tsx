import { Button } from '@/components/ui/button'
import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from '@/components/ui/popover'
import { POPOVER_COLLISION_PADDING } from '@/constants/reports/constants'
import { ChevronDown } from 'lucide-react'
import type { ReactNode } from 'react'

interface PopoverTimelineMenuProps {
  label: string
  align: 'start' | 'end'
  children: ReactNode
}

export function PopoverTimelineMenu({
  label,
  align,
  children,
}: PopoverTimelineMenuProps) {
  return (
    <Popover>
      <PopoverTrigger asChild>
        <Button type="button" variant="outline" size="sm">
          {label}
          <ChevronDown aria-hidden="true" />
        </Button>
      </PopoverTrigger>
      <PopoverContent
        align={align}
        collisionPadding={POPOVER_COLLISION_PADDING}
        aria-label={label}
        data-row-list
        className="relative max-h-[min(36rem,var(--radix-popover-content-available-height))] w-[min(28rem,calc(100vw-2.5rem))] overflow-y-auto p-0"
      >
        {children}
      </PopoverContent>
    </Popover>
  )
}
