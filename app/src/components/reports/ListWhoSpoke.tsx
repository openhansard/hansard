import {
  LABEL_CLASS_NAME,
  RAIL_ITEM_CLASS_NAME,
  READING_CLASS_NAME,
} from '@/components/reports/ListTimelineReadings'
import { buildSpeechAnchorId, cn } from '@/lib/utils'
import type { WhoSpokeEntry } from '@/lib/whoSpoke'
import type { MouseEvent } from 'react'

interface RowWhoSpokeProps {
  entry: WhoSpokeEntry
  onPick: (entry: WhoSpokeEntry) => void
}

// NOTE: the Timeline's rail (ListTimelineReadings) with a Member on each row in place of a reading. The name is an anchor to the Member's first paragraph on this page; a plain click lands there through onPick, and a click with a modifier key keeps the browser's own new tab.
function RowWhoSpoke({ entry, onPick }: RowWhoSpokeProps) {
  function pickMember(event: MouseEvent<HTMLAnchorElement>) {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return
    event.preventDefault()
    onPick(entry)
  }

  return (
    <li className={cn(RAIL_ITEM_CLASS_NAME, 'after:bg-border')}>
      {entry.isLinked ? (
        <a
          href={`#${buildSpeechAnchorId(entry.ordinal)}`}
          onClick={pickMember}
          className={cn(
            READING_CLASS_NAME,
            'text-link visited:text-visited hover:bg-muted active:bg-muted focus-visible:outline-ring outline-hidden focus-visible:outline-1 focus-visible:-outline-offset-1 focus-visible:outline-solid'
          )}
        >
          <span className="font-medium">{entry.name}</span>
          {entry.printedBesideName !== '' && (
            <span className={LABEL_CLASS_NAME}>{entry.printedBesideName}</span>
          )}
        </a>
      ) : (
        <div className={cn(READING_CLASS_NAME, LABEL_CLASS_NAME)}>
          {entry.name}
        </div>
      )}
    </li>
  )
}

interface ListWhoSpokeProps {
  entries: WhoSpokeEntry[]
  onPick: (entry: WhoSpokeEntry) => void
}

export function ListWhoSpoke({ entries, onPick }: ListWhoSpokeProps) {
  return (
    <ol className="p-1">
      {entries.map((entry) => (
        <RowWhoSpoke key={entry.ordinal} entry={entry} onPick={onPick} />
      ))}
    </ol>
  )
}
