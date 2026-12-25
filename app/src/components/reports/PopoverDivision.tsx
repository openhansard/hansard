import { DEFINED_TERM_CLASS_NAME } from '@/components/layout/PopoverDefinition'
import { BadgeDivision } from '@/components/reports/BadgeDivision'
import { PopoverRecordedVote } from '@/components/reports/PopoverRecordedVote'

interface PopoverDivisionProps {
  divisionCount: number
}

export function PopoverDivision({ divisionCount }: PopoverDivisionProps) {
  return (
    <PopoverRecordedVote>
      <BadgeDivision
        divisionCount={divisionCount}
        className={DEFINED_TERM_CLASS_NAME}
      />
    </PopoverRecordedVote>
  )
}
