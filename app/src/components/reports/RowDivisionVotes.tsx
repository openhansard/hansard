import { RowPanel } from '@/components/layout/RowPanel'
import { TooltipRowDefinition } from '@/components/layout/TooltipRowDefinition'
import { SwatchDivisionChoice } from '@/components/reports/SwatchDivisionChoice'
import { TooltipDivisionMember } from '@/components/reports/TooltipDivisionMember'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { UNCERTAIN_PARTY_NOTE } from '@/constants/divisions/constants'
import { DivisionVoteChoice } from '@/constants/divisions/enums'
import {
  buildDivisionCountText,
  type DivisionChoiceGroup,
  type DivisionMember,
  type DivisionRow,
} from '@/lib/divisionPanel'
import { buildPersonSlug } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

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

function renderMember(member: DivisionMember) {
  if (member.personId === null || member.personSlug === null) {
    return member.name
  }
  return (
    <Link
      to="/people/$personSlug"
      params={{
        personSlug: buildPersonSlug(member.personId, member.personSlug),
      }}
      className={UNDERLINED_LINK_CLASS_NAME}
    >
      {member.name}
    </Link>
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
          <ul className="text-sm leading-6 sm:columns-2 lg:columns-3">
            {group.members.map((member, memberIndex) => (
              <li key={memberIndex} className="break-inside-avoid">
                {renderMember(member)}
              </li>
            ))}
          </ul>
        </div>
      ))}
    </RowPanel>
  )
}
