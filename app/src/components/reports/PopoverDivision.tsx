import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import { BadgeDivision } from '@/components/reports/BadgeDivision'
import { DIVISION_DEFINITION } from '@/constants/constants'

interface PopoverDivisionProps {
  divisionCount: number
}

export function PopoverDivision({ divisionCount }: PopoverDivisionProps) {
  return (
    <PopoverDefinition definition={DIVISION_DEFINITION}>
      <BadgeDivision
        divisionCount={divisionCount}
        className={DEFINED_TERM_CLASS_NAME}
      />
    </PopoverDefinition>
  )
}
