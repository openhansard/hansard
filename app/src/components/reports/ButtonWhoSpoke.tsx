import { PopoverWhoSpoke } from '@/components/reports/PopoverWhoSpoke'
import { Button } from '@/components/ui/button'
import { WHO_SPOKE_COLUMN_QUERY } from '@/constants/reports/constants'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import { setIsWhoSpokeHidden, useWhoSpoke } from '@/hooks/useWhoSpoke'
import type { WhoSpokeEntry } from '@/lib/whoSpoke'
import { ChevronDown } from 'lucide-react'

interface ButtonWhoSpokeProps {
  entries: WhoSpokeEntry[]
  reportSlug: string
  align: 'start' | 'end'
}

// Where the list has a column beside the text, the header button shows and hides it. Elsewhere it opens the list.
export function ButtonWhoSpoke({
  entries,
  reportSlug,
  align,
}: ButtonWhoSpokeProps) {
  const { isMatching: hasColumn } = useMediaQuery(WHO_SPOKE_COLUMN_QUERY)
  const { isHidden } = useWhoSpoke()

  function toggleColumn() {
    setIsWhoSpokeHidden(!isHidden)
  }

  const label = (
    <>
      Who spoke
      <ChevronDown aria-hidden="true" />
    </>
  )

  if (hasColumn) {
    return (
      <Button
        type="button"
        variant="outline"
        size="sm"
        aria-expanded={!isHidden}
        onClick={toggleColumn}
      >
        {label}
      </Button>
    )
  }

  return (
    <PopoverWhoSpoke
      list={`header-${align}`}
      entries={entries}
      reportSlug={reportSlug}
      align={align}
      trigger={
        <Button type="button" variant="outline" size="sm">
          {label}
        </Button>
      }
    />
  )
}
