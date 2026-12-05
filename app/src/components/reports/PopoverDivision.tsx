import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import { BadgeDivision } from '@/components/reports/BadgeDivision'
import { DIVISION_DEFINITION, LINK_CLASS_NAME } from '@/constants/constants'
import { ALL_DIVISIONS_LINK_LABEL } from '@/constants/divisions/constants'
import { Link } from '@tanstack/react-router'

interface PopoverDivisionProps {
  divisionCount: number
}

export function PopoverDivision({ divisionCount }: PopoverDivisionProps) {
  return (
    <PopoverDefinition
      definition={DIVISION_DEFINITION}
      footer={
        <Link to="/divisions" className={LINK_CLASS_NAME}>
          {ALL_DIVISIONS_LINK_LABEL}
        </Link>
      }
    >
      <BadgeDivision
        divisionCount={divisionCount}
        className={DEFINED_TERM_CLASS_NAME}
      />
    </PopoverDefinition>
  )
}
