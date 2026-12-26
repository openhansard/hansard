import { TableVotes } from '@/components/divisions/TableVotes'
import { TextDivisionLabel } from '@/components/divisions/TextDivisionLabel'
import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import {
  DIVISION_VOTE_CHOICE_LABELS,
  PAIRED_DEFINITION,
} from '@/constants/divisions/constants'
import { DivisionVoteChoice } from '@/constants/divisions/enums'
import { groupDivisionsByReport } from '@/lib/divisionRows'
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

function renderVoteChoice(voteChoice: DivisionVoteChoice) {
  const label = DIVISION_VOTE_CHOICE_LABELS[voteChoice]
  if (voteChoice !== DivisionVoteChoice.PAIRED) return label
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
      groupDivisionsByReport(votes).map(({ rows }) => ({
        report: rows[0].division,
        rows: rows.map(({ division, label }) => ({
          key: division.id,
          label: <TextDivisionLabel division={division} label={label} />,
          cells: [renderVoteChoice(division.vote_choice)],
        })),
      })),
    [votes]
  )

  return <TableVotes groups={groups} columns={COLUMNS} />
}
