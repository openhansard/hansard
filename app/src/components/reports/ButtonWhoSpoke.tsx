import { PopoverWhoSpoke } from '@/components/reports/PopoverWhoSpoke'
import { Button } from '@/components/ui/button'
import { WHO_SPOKE_COLUMN_QUERY } from '@/constants/reports/constants'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import { useWhoSpoke } from '@/hooks/useWhoSpoke'
import type { WhoSpokeEntry } from '@/lib/whoSpoke'
import { ChevronDown } from 'lucide-react'

interface ButtonWhoSpokeProps {
  entries: WhoSpokeEntry[]
  reportSlug: string
  align: 'start' | 'end'
}

// With the list beside the text, the header needs no button for it
export function ButtonWhoSpoke({
  entries,
  reportSlug,
  align,
}: ButtonWhoSpokeProps) {
  const { isMatching: hasColumn } = useMediaQuery(WHO_SPOKE_COLUMN_QUERY)
  const { isHidden } = useWhoSpoke()

  if (hasColumn && !isHidden) return null

  return (
    <PopoverWhoSpoke
      list={`header-${align}`}
      entries={entries}
      reportSlug={reportSlug}
      align={align}
      trigger={
        <Button
          type="button"
          variant="outline"
          size="sm"
          data-who-spoke-trigger
        >
          Who spoke
          <ChevronDown aria-hidden="true" />
        </Button>
      }
    />
  )
}
