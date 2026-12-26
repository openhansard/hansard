import type { DissentData } from '@/api/dissents/getAllDissents'
import { SheetVotes } from '@/components/divisions/SheetVotes'
import { RowDivisionVotes } from '@/components/reports/RowDivisionVotes'
import { TextDivisionNames } from '@/components/reports/TextDivisionNames'
import {
  DISSENT_DECISION_NOTES,
  UNNAMED_MEMBERS_NOTE,
  UNPRINTED_DECISION_NOTE,
} from '@/constants/divisions/constants'
import { buildDissentPanelRows } from '@/lib/dissentPanel'
import { useState } from 'react'

interface SheetDissentVotesProps {
  dissent: DissentData
}

export function SheetDissentVotes({ dissent }: SheetDissentVotesProps) {
  const [isOpen, setIsOpen] = useState<boolean>(false)
  const decisionNote =
    dissent.decision === null
      ? UNPRINTED_DECISION_NOTE
      : DISSENT_DECISION_NOTES[dissent.decision]

  return (
    <SheetVotes
      label={dissent.label}
      hiddenLabel=", show who recorded a dissent or abstention"
      reportTitle={dissent.report_title}
      sittingDate={dissent.sitting_date}
      isOpen={isOpen}
      onOpenChange={setIsOpen}
    >
      <p className="text-muted-foreground mb-3 text-sm">
        {decisionNote} {UNNAMED_MEMBERS_NOTE}
      </p>
      <div className="grid gap-y-3 @lg:grid-cols-[fit-content(15rem)_minmax(0,1fr)_auto_1rem] @lg:gap-x-4 @lg:gap-y-2">
        {buildDissentPanelRows(dissent.members).map((row) => (
          <RowDivisionVotes
            key={row.key}
            row={row}
            hasRuleAbove={false}
            isOpenAtFirst
          />
        ))}
      </div>
      {dissent.minutes !== null && (
        <TextDivisionNames
          minutesSittingDate={dissent.minutes.sitting_date}
          minutesFileUrl={dissent.minutes.file_url}
        />
      )}
    </SheetVotes>
  )
}
