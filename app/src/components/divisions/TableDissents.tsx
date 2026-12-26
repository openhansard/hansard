import type { DissentData } from '@/api/dissents/getAllDissents'
import { SheetDissentVotes } from '@/components/divisions/SheetDissentVotes'
import {
  TableVotes,
  type VoteTableGroup,
} from '@/components/divisions/TableVotes'
import { useMemo } from 'react'

interface TableDissentsProps {
  dissents: DissentData[]
}

const COUNT_HEADS = [
  { label: 'Dissents', narrowClassName: 'w-18', wideClassName: 'w-18' },
  {
    label: 'Abstentions',
    narrowLabel: 'Abst.',
    narrowClassName: 'w-14',
    wideClassName: 'w-26',
  },
]

function groupDissentsByReport(dissents: DissentData[]): VoteTableGroup[] {
  const groups: VoteTableGroup[] = []
  for (const dissent of dissents) {
    const row = {
      key: dissent.id,
      label: <SheetDissentVotes dissent={dissent} />,
      counts: [dissent.dissent_count, dissent.abstention_count],
    }
    const lastGroup: VoteTableGroup | undefined = groups[groups.length - 1]
    if (
      dissent.report_slug !== null &&
      lastGroup?.report.report_slug === dissent.report_slug
    ) {
      lastGroup.rows.push(row)
    } else {
      groups.push({ report: dissent, rows: [row] })
    }
  }
  return groups
}

export function TableDissents({ dissents }: TableDissentsProps) {
  const groups = useMemo(() => groupDissentsByReport(dissents), [dissents])

  return <TableVotes groups={groups} countHeads={COUNT_HEADS} />
}
