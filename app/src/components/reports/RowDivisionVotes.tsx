import { ListPanelMembers } from '@/components/layout/ListPanelMembers'
import { RowPanel } from '@/components/layout/RowPanel'
import { TooltipRowDefinition } from '@/components/layout/TooltipRowDefinition'
import { SwatchDivisionChoice } from '@/components/reports/SwatchDivisionChoice'
import { TooltipDivisionMember } from '@/components/reports/TooltipDivisionMember'
import { UNCERTAIN_PARTY_NOTE } from '@/constants/divisions/constants'
import { DivisionVoteChoice } from '@/constants/divisions/enums'
import {
  buildDivisionCountText,
  type DivisionChoiceGroup,
  type DivisionRow,
} from '@/lib/divisionPanel'

interface RowDivisionVotesProps {
  row: DivisionRow
  hasRuleAbove: boolean
}

function hasSquares(group: DivisionChoiceGroup): boolean {
  return (
    group.choice === DivisionVoteChoice.AYE ||
    group.choice === DivisionVoteChoice.NO ||
    group.choice === DivisionVoteChoice.ABSTAIN
  )
}

function renderSquares(row: DivisionRow) {
  if (!row.groups.some(hasSquares)) return null
  return row.groups.flatMap((group) =>
    group.runs.map((run, runIndex) => (
      <span key={`${group.choice}-${runIndex}`} className="flex gap-0.5">
        {run.map((member, memberIndex) => (
          <TooltipDivisionMember
            key={memberIndex}
            choice={group.choice}
            name={member.name}
          />
        ))}
      </span>
    ))
  )
}

export function RowDivisionVotes({ row, hasRuleAbove }: RowDivisionVotesProps) {
  const isSplit = row.groups.length > 1

  return (
    <RowPanel
      label={
        row.isPartyUncertain ? (
          <TooltipRowDefinition
            term={row.label}
            definition={UNCERTAIN_PARTY_NOTE}
          />
        ) : (
          row.label
        )
      }
      squares={renderSquares(row)}
      countText={row.countText}
      hasRuleAbove={hasRuleAbove}
      hasFullWidthNames={false}
    >
      {row.groups.map((group) => (
        <div key={group.choice} className="not-first:mt-2">
          {isSplit && (
            <p className="text-muted-foreground flex items-center gap-2 text-sm leading-5 font-medium">
              {hasSquares(group) && (
                <SwatchDivisionChoice choice={group.choice} />
              )}
              {buildDivisionCountText([group])}
            </p>
          )}
          <ListPanelMembers members={group.members} personCardSitting={null} />
        </div>
      ))}
    </RowPanel>
  )
}
