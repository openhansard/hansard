import { HoverCardPerson } from '@/components/people/HoverCardPerson'
import { ENTITY_LINK_CLASS_NAME } from '@/constants/constants'
import type { PanelMember } from '@/lib/divisionPanel'
import { buildPersonSlug } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { ReactNode } from 'react'

interface PersonCardSitting {
  sittingDate: string
  parliamentNumber: number
}

interface ListPanelMembersProps<TMember extends PanelMember> {
  members: TMember[]
  personCardSitting: PersonCardSitting | null
  renderMemberNote?: (member: TMember) => ReactNode
}

function renderName(
  member: PanelMember,
  personCardSitting: PersonCardSitting | null
) {
  if (member.personId === null || member.personSlug === null) {
    return member.name
  }
  const link = (
    <Link
      to="/people/$personSlug"
      params={{
        personSlug: buildPersonSlug(member.personId, member.personSlug),
      }}
      className={ENTITY_LINK_CLASS_NAME}
    >
      {member.name}
    </Link>
  )
  if (personCardSitting === null) return link
  return (
    <HoverCardPerson
      personId={member.personId}
      personSlug={member.personSlug}
      sittingDate={personCardSitting.sittingDate}
      parliamentNumber={personCardSitting.parliamentNumber}
      printedSeat={member.seat}
    >
      {link}
    </HoverCardPerson>
  )
}

export function ListPanelMembers<TMember extends PanelMember>({
  members,
  personCardSitting,
  renderMemberNote,
}: ListPanelMembersProps<TMember>) {
  return (
    <ul className="gap-x-6 text-sm leading-6 @lg:columns-2">
      {members.map((member, memberIndex) => (
        <li key={memberIndex} className="break-inside-avoid">
          {renderName(member, personCardSitting)}
          {member.seat !== '' && (
            <>
              {' '}
              <span className="text-muted-foreground inline-block max-w-full">
                {member.seat}
              </span>
            </>
          )}
          {renderMemberNote?.(member)}
        </li>
      ))}
    </ul>
  )
}
