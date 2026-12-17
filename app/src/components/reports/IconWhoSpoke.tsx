import { PopoverWhoSpoke } from '@/components/reports/PopoverWhoSpoke'
import { Button } from '@/components/ui/button'
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import { useWhoSpoke } from '@/hooks/useWhoSpoke'
import type { WhoSpokeEntry } from '@/lib/whoSpoke'
import { List } from 'lucide-react'

interface IconWhoSpokeProps {
  entries: WhoSpokeEntry[]
  reportSlug: string
  currentOrdinal: number | null
}

// A hidden list's button, once the header has scrolled away
export function IconWhoSpoke({
  entries,
  reportSlug,
  currentOrdinal,
}: IconWhoSpokeProps) {
  const { openList } = useWhoSpoke()

  return (
    <div className="fixed top-6 right-6 z-30 print:hidden">
      <Tooltip>
        <PopoverWhoSpoke
          list="icon"
          entries={entries}
          reportSlug={reportSlug}
          currentOrdinal={currentOrdinal}
          align="end"
          trigger={
            <TooltipTrigger asChild>
              <Button
                type="button"
                variant="outline"
                size="icon-sm"
                aria-label="Who spoke"
                data-who-spoke-icon
              >
                <List aria-hidden="true" />
              </Button>
            </TooltipTrigger>
          }
        />
        {openList !== 'icon' && (
          <TooltipContent side="left">Who spoke</TooltipContent>
        )}
      </Tooltip>
    </div>
  )
}
