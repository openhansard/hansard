import { PopoverWhoSpoke } from '@/components/reports/PopoverWhoSpoke'
import { Button } from '@/components/ui/button'
import type { WhoSpokeEntry } from '@/lib/whoSpoke'
import { ChevronDown } from 'lucide-react'

interface BarWhoSpokeProps {
  entries: WhoSpokeEntry[]
  reportSlug: string
  currentOrdinal: number | null
}

// NOTE: the year bar on Sittings (FormYearBar) holding the list, for screens with no room beside the text
export function BarWhoSpoke({
  entries,
  reportSlug,
  currentOrdinal,
}: BarWhoSpokeProps) {
  const currentName = entries.find(
    (entry) => entry.ordinal === currentOrdinal
  )?.name

  return (
    <div className="bg-background border-separator fixed inset-x-0 top-0 z-30 border-b px-5 py-1 sm:px-6 md:px-7 print:hidden">
      <PopoverWhoSpoke
        list="bar"
        entries={entries}
        reportSlug={reportSlug}
        currentOrdinal={currentOrdinal}
        align="start"
        trigger={
          <Button
            type="button"
            variant="outline"
            size="sm"
            className="w-full justify-between"
          >
            {currentName ?? 'Who spoke'}
            <ChevronDown aria-hidden="true" />
          </Button>
        }
      />
    </div>
  )
}
