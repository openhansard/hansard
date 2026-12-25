import { PopoverDefinition } from '@/components/layout/PopoverDefinition'
import {
  DIVISION_DEFINITION,
  LINK_CLASS_NAME,
  RECORDED_VOTE_LABEL,
  RECORDED_VOTE_OFFICIAL_NOTE,
} from '@/constants/constants'
import { ALL_DIVISIONS_LINK_LABEL } from '@/constants/divisions/constants'
import { Link } from '@tanstack/react-router'
import type { ReactNode } from 'react'

interface PopoverRecordedVoteProps {
  children: ReactNode
  lead?: ReactNode
  className?: string
}

export function PopoverRecordedVote({
  children,
  lead,
  className,
}: PopoverRecordedVoteProps) {
  return (
    <PopoverDefinition
      heading={{
        title: RECORDED_VOTE_LABEL,
        note: RECORDED_VOTE_OFFICIAL_NOTE,
      }}
      lead={lead}
      definition={DIVISION_DEFINITION}
      footer={
        <Link to="/divisions" className={LINK_CLASS_NAME}>
          {ALL_DIVISIONS_LINK_LABEL}
        </Link>
      }
      className={className}
    >
      {children}
    </PopoverDefinition>
  )
}
