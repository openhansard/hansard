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
import { buildPersonSlug, cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { ChevronDown, ChevronUp } from 'lucide-react'
import { useState } from 'react'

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

export function RowDivisionVotes({ row, hasRuleAbove }: RowDivisionVotesProps) {
  const [isOpen, setIsOpen] = useState<boolean>(false)
  const Chevron = isOpen ? ChevronUp : ChevronDown
  const isSplit = row.groups.length > 1

  function toggleNames() {
    setIsOpen((wasOpen) => !wasOpen)
  }

  return (
    <>
      <button
        type="button"
        aria-expanded={isOpen}
        onClick={toggleNames}
        className={cn(
          'focus-visible:outline-ring grid cursor-pointer items-start rounded-sm text-left text-sm leading-5 outline-hidden focus-visible:outline-1 focus-visible:outline-offset-2 focus-visible:outline-solid @max-lg:grid-cols-[minmax(0,1fr)_auto_1rem] @max-lg:gap-x-3 @max-lg:gap-y-1.5 @lg:col-span-full @lg:grid-cols-subgrid',
          hasRuleAbove && 'border-separator border-t pt-2'
        )}
      >
        <span className="col-start-1 row-start-1 min-w-0">
          {row.isPartyUncertain ? (
            <TooltipRowDefinition
              term={row.label}
              definition={UNCERTAIN_PARTY_NOTE}
            />
          ) : (
            row.label
          )}
        </span>
        {row.groups.some(hasSquares) && (
          <span
            aria-hidden="true"
            className="col-span-3 col-start-1 row-start-2 flex flex-wrap gap-x-1.5 gap-y-0.5 @lg:col-span-1 @lg:col-start-2 @lg:row-start-1 @lg:pt-1.5"
          >
            {row.groups.flatMap((group) =>
              group.runs.map((run, runIndex) => (
                <span
                  key={`${group.choice}-${runIndex}`}
                  className="flex gap-0.5"
                >
                  {run.map((member, memberIndex) => (
                    <TooltipDivisionMember
                      key={memberIndex}
                      choice={group.choice}
                      name={member.name}
                    />
                  ))}
                </span>
              ))
            )}
          </span>
        )}
        <span className="col-start-2 row-start-1 text-right whitespace-nowrap tabular-nums @lg:col-start-3">
          {row.countText}
        </span>
        <span className="text-muted-foreground col-start-3 row-start-1 flex h-5 items-center @lg:col-start-4">
          <Chevron aria-hidden="true" className="size-4" />
        </span>
      </button>
      {isOpen && (
        <div className="col-span-full @lg:col-[2/-1]">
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
        </div>
      )}
    </>
  )
}
