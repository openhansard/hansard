import { ENTITY_LINK_CLASS_NAME } from '@/constants/constants'
import type { PanelMember } from '@/lib/divisionPanel'
import { buildPersonSlug } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface ListPanelMembersProps {
  members: PanelMember[]
}

function renderName(member: PanelMember) {
  if (member.personId === null || member.personSlug === null) {
    return member.name
  }
  return (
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
}

export function ListPanelMembers({ members }: ListPanelMembersProps) {
  return (
    <ul className="gap-x-6 text-sm leading-6 sm:columns-2">
      {members.map((member, memberIndex) => (
        <li key={memberIndex} className="break-inside-avoid">
          {renderName(member)}
          {member.seat !== '' && (
            <>
              {' '}
              <span className="text-muted-foreground inline-block max-w-full">
                {member.seat}
              </span>
            </>
          )}
        </li>
      ))}
    </ul>
  )
}
