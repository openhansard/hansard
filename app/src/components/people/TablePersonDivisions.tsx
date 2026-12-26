import { SheetDissentVotes } from '@/components/divisions/SheetDissentVotes'
import { TableVotes } from '@/components/divisions/TableVotes'
import { TextDivisionLabel } from '@/components/divisions/TextDivisionLabel'
import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import {
  DIVISION_VOTE_CHOICE_LABELS,
  PAIRED_DEFINITION,
  RECORDED_DISSENT_CHOICE_LABELS,
} from '@/constants/divisions/constants'
import { DivisionVoteChoice } from '@/constants/divisions/enums'
import { groupVotesByReport } from '@/lib/divisionRows'
import type { PersonVote } from '@/lib/personDivisions'
import { useMemo } from 'react'

interface TablePersonDivisionsProps {
  votes: PersonVote[]
}

const COLUMNS = [
  {
    label: 'Listed as',
    narrowClassName: 'w-24',
    wideClassName: 'w-24',
    className: 'text-left',
  },
]

function renderLabel(vote: PersonVote) {
  if (vote.dissent !== null) return <SheetDissentVotes dissent={vote.dissent} />
  return <TextDivisionLabel division={vote.division} label={vote.label} />
}

function renderChoice(vote: PersonVote) {
  if (vote.dissent !== null) return RECORDED_DISSENT_CHOICE_LABELS[vote.choice]
  const label = DIVISION_VOTE_CHOICE_LABELS[vote.choice]
  if (vote.choice !== DivisionVoteChoice.PAIRED) return label
  return (
    <PopoverDefinition
      definition={PAIRED_DEFINITION}
      className={DEFINED_TERM_CLASS_NAME}
    >
      {label}
    </PopoverDefinition>
  )
}

export function TablePersonDivisions({ votes }: TablePersonDivisionsProps) {
  const groups = useMemo(
    () =>
      groupVotesByReport(votes).map((reportVotes) => ({
        report: reportVotes[0],
        rows: reportVotes.map((vote) => ({
          key: vote.key,
          label: renderLabel(vote),
          cells: [renderChoice(vote)],
        })),
      })),
    [votes]
  )

  return <TableVotes groups={groups} columns={COLUMNS} />
}
