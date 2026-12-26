import type { GetMinistryResponse } from '@/api/offices/getMinistry'
import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import { ChartMinistry } from '@/components/ministries/ChartMinistry'
import { Button } from '@/components/ui/button'
import {
  MINISTRY_SHOW_CURRENT_LABEL,
  MINISTRY_SHOW_EVERYONE_TEMPLATE,
  MINISTRY_YEAR_SLOT,
} from '@/constants/ministries/constants'
import {
  getFirstPrintDate,
  getMinistryWithCurrentHolders,
} from '@/lib/currentMinistryHolders'
import { formatYear } from '@/lib/ministries'
import { useId, useMemo, useState } from 'react'

interface SectionMinistryHoldersProps {
  ministry: GetMinistryResponse
  parliaments: ParliamentData[]
  legislativeAssemblies: LegislativeAssemblyData[]
  markedPersonId: number | undefined
}

export function SectionMinistryHolders({
  ministry,
  parliaments,
  legislativeAssemblies,
  markedPersonId,
}: SectionMinistryHoldersProps) {
  const currentMinistry = useMemo(
    () => getMinistryWithCurrentHolders(ministry),
    [ministry]
  )
  const currentPersonIds = new Set(
    currentMinistry.holders.map((holder) => holder.person_id)
  )
  const hiddenHolders = ministry.holders.filter(
    (holder) => !currentPersonIds.has(holder.person_id)
  )
  // A link that marks someone who has left opens on the chart that shows them
  const [isExpanded, setIsExpanded] = useState<boolean>(() =>
    hiddenHolders.some((holder) => holder.person_id === markedPersonId)
  )
  const chartId = useId()
  const hasHiddenHolders = hiddenHolders.length > 0

  function toggleExpanded() {
    setIsExpanded((previous) => !previous)
  }

  return (
    <div className="space-y-2">
      <div id={chartId}>
        <ChartMinistry
          ministry={
            isExpanded || !hasHiddenHolders ? ministry : currentMinistry
          }
          parliaments={parliaments}
          legislativeAssemblies={legislativeAssemblies}
          markedPersonId={markedPersonId}
        />
      </div>
      {hasHiddenHolders && (
        <Button
          type="button"
          variant="link"
          size="sm"
          className="px-0"
          aria-expanded={isExpanded}
          aria-controls={chartId}
          onClick={toggleExpanded}
        >
          {isExpanded
            ? MINISTRY_SHOW_CURRENT_LABEL
            : MINISTRY_SHOW_EVERYONE_TEMPLATE.replace(
                MINISTRY_YEAR_SLOT,
                formatYear(getFirstPrintDate(ministry.holders))
              )}
        </Button>
      )}
    </div>
  )
}
