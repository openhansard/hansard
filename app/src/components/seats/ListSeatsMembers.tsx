import { HoverCardPerson } from '@/components/people/HoverCardPerson'
import { ENTITY_LINK_CLASS_NAME } from '@/constants/constants'
import type { ChamberMember } from '@/lib/chamberPlanSeats'
import { buildPersonSlug, cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface ListSeatsMembersProps {
  members: ChamberMember[]
  openingDate: string
  parliamentNumber: number
  hasColumns: boolean
}

function renderName(
  member: ChamberMember,
  openingDate: string,
  parliamentNumber: number
) {
  if (member.personId === null || member.personSlug === null) {
    return member.name
  }
  return (
    <HoverCardPerson
      personId={member.personId}
      personSlug={member.personSlug}
      sittingDate={member.nominatedFrom ?? openingDate}
      parliamentNumber={parliamentNumber}
      printedSeat={member.seat}
    >
      <Link
        to="/people/$personSlug"
        params={{
          personSlug: buildPersonSlug(member.personId, member.personSlug),
        }}
        className={ENTITY_LINK_CLASS_NAME}
      >
        {member.name}
      </Link>
    </HoverCardPerson>
  )
}

// The row names the party, so each line carries the seat alone. A Nominated Member who joined after the opening was on no list, so has no printed seat to show
function formatSeat(member: ChamberMember): string {
  return member.nominatedFrom === null ? member.seat : ''
}

export function ListSeatsMembers({
  members,
  openingDate,
  parliamentNumber,
  hasColumns,
}: ListSeatsMembersProps) {
  return (
    <ul
      className={cn('gap-x-6 text-sm leading-6', hasColumns && 'sm:columns-2')}
    >
      {members.map((member, memberIndex) => {
        const seat = formatSeat(member)
        return (
          <li key={memberIndex} className="break-inside-avoid">
            {renderName(member, openingDate, parliamentNumber)}
            {seat !== '' && (
              <>
                {' '}
                <span className="text-muted-foreground inline-block max-w-full">
                  {seat}
                </span>
              </>
            )}
          </li>
        )
      })}
    </ul>
  )
}
