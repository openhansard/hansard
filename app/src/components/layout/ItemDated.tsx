import {
  TIMELINE_DATED_ITEM_CLASS_NAME,
  TIMELINE_LABEL_CLASS_NAME,
} from '@/constants/constants'
import { cn } from '@/lib/utils'
import type { ReactNode } from 'react'

const DATE_CELL_CLASS_NAME = 'sm:col-start-1 sm:row-start-1 sm:text-right'

const CAPTION_CLASS_NAME = cn(TIMELINE_LABEL_CLASS_NAME, 'max-sm:ml-2 sm:block')

const BODY_CELL_CLASS_NAME =
  'col-start-2 flex min-w-0 flex-wrap items-baseline gap-x-3 gap-y-1 sm:col-start-3 sm:row-start-1'

interface ItemDatedProps {
  markerClassName: string
  className?: string
  date: ReactNode
  caption: ReactNode
  children: ReactNode
}

// NOTE: the date and its caption sit in a column left of the rail on a wide screen, and on one line above the body on a phone.
export function ItemDated({
  markerClassName,
  className,
  date,
  caption,
  children,
}: ItemDatedProps) {
  return (
    <li
      className={cn(TIMELINE_DATED_ITEM_CLASS_NAME, markerClassName, className)}
    >
      <div className={cn(DATE_CELL_CLASS_NAME, 'col-start-2')}>
        <span className="tabular-nums">{date}</span>
        <span className={CAPTION_CLASS_NAME}>{caption}</span>
      </div>
      <div className={cn(BODY_CELL_CLASS_NAME, 'max-sm:row-start-2')}>
        {children}
      </div>
    </li>
  )
}
