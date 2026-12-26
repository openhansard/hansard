import type { DissentData } from '@/api/dissents/getAllDissents'
import { SheetDissentVotes } from '@/components/divisions/SheetDissentVotes'
import { TableVotes } from '@/components/divisions/TableVotes'
import { groupVotesByReport } from '@/lib/divisionRows'
import { useMemo } from 'react'

interface TableDissentsProps {
  dissents: DissentData[]
}

const COLUMNS = [
  { label: 'Dissents', narrowClassName: 'w-18', wideClassName: 'w-18' },
  {
    label: 'Abstentions',
    narrowLabel: 'Abst.',
    narrowClassName: 'w-14',
    wideClassName: 'w-26',
  },
]

export function TableDissents({ dissents }: TableDissentsProps) {
  const groups = useMemo(
    () =>
      groupVotesByReport(dissents).map((reportDissents) => ({
        report: reportDissents[0],
        rows: reportDissents.map((dissent) => ({
          key: dissent.id,
          label: <SheetDissentVotes dissent={dissent} />,
          cells: [dissent.dissent_count, dissent.abstention_count],
        })),
      })),
    [dissents]
  )

  return <TableVotes groups={groups} columns={COLUMNS} />
}
