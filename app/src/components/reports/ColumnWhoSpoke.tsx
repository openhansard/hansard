import { ListWhoSpoke } from '@/components/reports/ListWhoSpoke'
import { Button } from '@/components/ui/button'
import {
  WHO_SPOKE_HIDDEN_NOTICE,
  WHO_SPOKE_NOTICE_ID,
  WHO_SPOKE_NOTICE_MILLISECONDS,
} from '@/constants/reports/constants'
import { setIsWhoSpokeHidden } from '@/hooks/useWhoSpoke'
import type { WhoSpokeEntry } from '@/lib/whoSpoke'
import { toast } from 'sonner'

function showColumn() {
  setIsWhoSpokeHidden(false)
}

// The notice takes the page's colours and the site's button. The header button needs none, being still under the pointer.
function hideColumn() {
  setIsWhoSpokeHidden(true)
  toast(WHO_SPOKE_HIDDEN_NOTICE, {
    id: WHO_SPOKE_NOTICE_ID,
    duration: WHO_SPOKE_NOTICE_MILLISECONDS,
    // Raised clear of the Top button
    style: {
      background: 'var(--background)',
      color: 'var(--foreground)',
      borderColor: 'var(--border)',
      bottom: '3rem',
    },
    action: (
      <Button
        type="button"
        variant="outline"
        size="sm"
        className="ml-auto"
        onClick={showColumn}
      >
        Undo
      </Button>
    ),
  })
}

interface ColumnWhoSpokeProps {
  entries: WhoSpokeEntry[]
  currentOrdinal: number | null
  onPick: (entry: WhoSpokeEntry) => void
}

// The list beside the text, which stays on screen as the text scrolls
export function ColumnWhoSpoke({
  entries,
  currentOrdinal,
  onPick,
}: ColumnWhoSpokeProps) {
  return (
    <div className="absolute inset-y-0 right-0 w-71 print:hidden">
      <nav
        aria-label="Who spoke"
        className="sticky top-6 flex max-h-[min(calc(100vh-3rem),100%)] flex-col"
      >
        <div className="flex items-baseline justify-between pl-3 text-sm">
          <span className="text-muted-foreground font-medium">Who spoke</span>
          <button
            type="button"
            onClick={hideColumn}
            className="text-link focus-visible:outline-ring cursor-pointer outline-hidden hover:underline focus-visible:outline-1 focus-visible:outline-solid"
          >
            hide
          </button>
        </div>
        <div
          data-who-spoke-list
          className="relative min-h-0 [scrollbar-width:none] overflow-y-auto"
        >
          <ListWhoSpoke
            entries={entries}
            currentOrdinal={currentOrdinal}
            onPick={onPick}
          />
        </div>
      </nav>
    </div>
  )
}
