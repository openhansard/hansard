import {
  BEFORE_MATCH_EVENT,
  UNTIL_FOUND_HIDDEN_VALUE,
} from '@/constants/layout/constants'
import { cn } from '@/lib/utils'
import { ChevronDown, ChevronUp } from 'lucide-react'
import { type ReactNode, useLayoutEffect, useRef, useState } from 'react'

const ROW_LAYOUT_CLASS_NAME =
  'grid items-start text-left text-sm leading-5 @max-lg:grid-cols-[minmax(0,1fr)_auto_1rem] @max-lg:gap-x-3 @max-lg:gap-y-1.5 @lg:col-span-full @lg:grid-cols-subgrid'

const ROW_RULE_ABOVE_CLASS_NAME = 'border-separator border-t pt-2'

// The button and its names share one grid item so a folded row stays in flow; Firefox can paint one frame with the names box's old content-visibility, and in flow that frame looks like the open or the folded row instead of names spilled over the panel
const ROW_GROUP_CLASS_NAME = 'grid @lg:col-span-full @lg:grid-cols-subgrid'

// The panel grids' row gap (gap-y-3 @lg:gap-y-2), set inside the names so a folded box adds no height
const NAMES_GAP_CLASS_NAME = 'pt-3 @lg:pt-2'

interface RowPanelProps {
  label: ReactNode
  squares: ReactNode
  countText: string
  hasRuleAbove: boolean
  hasFullWidthNames: boolean
  isOpenAtFirst?: boolean
  children: ReactNode
}

export function RowPanel({
  label,
  squares,
  countText,
  hasRuleAbove,
  hasFullWidthNames,
  isOpenAtFirst = false,
  children,
}: RowPanelProps) {
  const [isOpen, setIsOpen] = useState<boolean>(isOpenAtFirst)
  const namesRef = useRef<HTMLDivElement>(null)
  const Chevron = isOpen ? ChevronUp : ChevronDown

  // React writes hidden="" for any truthy value and has no beforematch prop, so the row sets both itself; find in page then reaches folded names
  useLayoutEffect(() => {
    const names = namesRef.current
    if (names === null) return
    if (isOpen) names.removeAttribute('hidden')
    else names.setAttribute('hidden', UNTIL_FOUND_HIDDEN_VALUE)
    function openNames() {
      setIsOpen(true)
    }
    names.addEventListener(BEFORE_MATCH_EVENT, openNames)
    return () => names.removeEventListener(BEFORE_MATCH_EVENT, openNames)
  }, [isOpen])

  function toggleNames() {
    setIsOpen((wasOpen) => !wasOpen)
  }

  const summary = (
    <>
      <span className="col-start-1 row-start-1 min-w-0">{label}</span>
      {squares !== null && (
        <span
          aria-hidden="true"
          className="col-span-3 col-start-1 row-start-2 flex flex-wrap gap-x-1.5 gap-y-0.5 @lg:col-span-1 @lg:col-start-2 @lg:row-start-1 @lg:pt-1.5"
        >
          {squares}
        </span>
      )}
      <span className="col-start-2 row-start-1 text-right whitespace-nowrap tabular-nums @lg:col-start-3">
        {countText}
      </span>
    </>
  )

  if (children === null) {
    return (
      <div
        className={cn(
          ROW_LAYOUT_CLASS_NAME,
          hasRuleAbove && ROW_RULE_ABOVE_CLASS_NAME
        )}
      >
        {summary}
      </div>
    )
  }

  return (
    <div className={ROW_GROUP_CLASS_NAME}>
      <button
        type="button"
        aria-expanded={isOpen}
        onClick={toggleNames}
        className={cn(
          ROW_LAYOUT_CLASS_NAME,
          'focus-visible:outline-ring cursor-pointer rounded-sm outline-hidden focus-visible:outline-1 focus-visible:outline-offset-2 focus-visible:outline-solid',
          hasRuleAbove && ROW_RULE_ABOVE_CLASS_NAME
        )}
      >
        {summary}
        <span className="text-muted-foreground col-start-3 row-start-1 flex h-5 items-center @lg:col-start-4 print:invisible">
          <Chevron aria-hidden="true" className="size-4" />
        </span>
      </button>
      <div
        ref={namesRef}
        className={cn('col-span-full', !hasFullWidthNames && '@lg:col-[2/-1]')}
      >
        <div className={NAMES_GAP_CLASS_NAME}>{children}</div>
      </div>
    </div>
  )
}
