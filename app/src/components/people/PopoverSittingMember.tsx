import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import { BadgeSittingMember } from '@/components/people/BadgeSittingMember'
import { SITTING_MP_DEFINITION } from '@/constants/constants'

export function PopoverSittingMember() {
  return (
    <PopoverDefinition definition={SITTING_MP_DEFINITION}>
      <BadgeSittingMember className={DEFINED_TERM_CLASS_NAME} />
    </PopoverDefinition>
  )
}
