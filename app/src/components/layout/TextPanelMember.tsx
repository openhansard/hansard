import { ENTITY_LINK_CLASS_NAME } from '@/constants/constants'
import type { PanelMember } from '@/lib/divisionPanel'
import { buildPersonSlug } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface TextPanelMemberProps {
  member: PanelMember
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

export function TextPanelMember({ member }: TextPanelMemberProps) {
  return (
    <>
      {renderName(member)}
      {member.seat !== '' && (
        <>
          {' '}
          <span className="text-muted-foreground inline-block max-w-full">
            {member.seat}
          </span>
        </>
      )}
    </>
  )
}
