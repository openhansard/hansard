import {
  LABEL_CLASS_NAME,
  RAIL_ITEM_CLASS_NAME,
  READING_CLASS_NAME,
} from '@/components/reports/ListTimelineReadings'
import { buildSpeechAnchorId, cn } from '@/lib/utils'
import type { WhoSpokeEntry } from '@/lib/whoSpoke'
import { useEffect, useRef, type MouseEvent } from 'react'

// Rows as close as those of Wikipedia's Contents, except under a finger
const ROW_CLASS_NAME = cn(READING_CLASS_NAME, 'any-pointer-coarse:py-2 py-1')

interface RowWhoSpokeProps {
  entry: WhoSpokeEntry
  isCurrent: boolean
  onPick: (entry: WhoSpokeEntry) => void
}

// Scrolls the list, never the page, so that a row out of its sight sits in the middle
function keepRowInView(row: HTMLElement) {
  const box = row.closest<HTMLElement>('[data-who-spoke-list]')
  if (!box) return
  const isAbove = row.offsetTop < box.scrollTop
  const isBelow =
    row.offsetTop + row.offsetHeight > box.scrollTop + box.clientHeight
  if (isAbove || isBelow) box.scrollTop = row.offsetTop - box.clientHeight / 2
}

// NOTE: the Timeline's rail (ListTimelineReadings) with a turn on each row in place of a reading. The name is an anchor to the turn's first paragraph on this page; a plain click lands there through onPick, and a click with a modifier key keeps the browser's own new tab.
function RowWhoSpoke({ entry, isCurrent, onPick }: RowWhoSpokeProps) {
  const rowRef = useRef<HTMLLIElement>(null)

  useEffect(
    function showCurrentRow() {
      if (isCurrent && rowRef.current) keepRowInView(rowRef.current)
    },
    [isCurrent]
  )

  function pickMember(event: MouseEvent<HTMLAnchorElement>) {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
    event.preventDefault()
    onPick(entry)
  }

  return (
    <li
      ref={rowRef}
      className={cn(
        RAIL_ITEM_CLASS_NAME,
        'after:bg-border [--marker-top:14px] any-pointer-coarse:[--marker-top:18px]'
      )}
    >
      {entry.isLinked ? (
        <a
          href={`#${buildSpeechAnchorId(entry.ordinal)}`}
          onClick={pickMember}
          aria-current={isCurrent ? 'location' : undefined}
          className={cn(
            ROW_CLASS_NAME,
            'text-link visited:text-visited hover:bg-muted active:bg-muted focus-visible:outline-ring outline-hidden focus-visible:outline-1 focus-visible:-outline-offset-1 focus-visible:outline-solid',
            isCurrent && 'text-foreground visited:text-foreground'
          )}
        >
          <span className={cn(isCurrent && 'font-semibold')}>{entry.name}</span>
          {entry.printedBesideName !== '' && (
            <span className={cn(LABEL_CLASS_NAME, 'text-xs')}>
              {entry.printedBesideName}
            </span>
          )}
        </a>
      ) : (
        <div className={cn(ROW_CLASS_NAME, LABEL_CLASS_NAME)}>{entry.name}</div>
      )}
    </li>
  )
}

interface ListWhoSpokeProps {
  entries: WhoSpokeEntry[]
  currentOrdinal?: number | null
  onPick: (entry: WhoSpokeEntry) => void
}

export function ListWhoSpoke({
  entries,
  currentOrdinal,
  onPick,
}: ListWhoSpokeProps) {
  return (
    <ol className="p-1">
      {entries.map((entry) => (
        <RowWhoSpoke
          key={entry.ordinal}
          entry={entry}
          isCurrent={entry.ordinal === currentOrdinal}
          onPick={onPick}
        />
      ))}
    </ol>
  )
}
