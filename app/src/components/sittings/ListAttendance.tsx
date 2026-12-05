import type { AttendanceData } from '@/api/sittings/getSitting'
import { HeadingSection } from '@/components/layout/HeadingSection'
import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import { HoverCardPerson } from '@/components/people/HoverCardPerson'
import {
  ABSENCE_DEFINITION,
  NUMBER_LOCALE,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { buildPersonSlug } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface ListAttendanceProps {
  attendance: AttendanceData[]
  sittingDate: string
  parliamentNumber: number
}

interface ListAttendanceGroupProps {
  headingId: string
  heading: string
  members: AttendanceData[]
  sittingDate: string
  parliamentNumber: number
  definition?: string
}

function ListAttendanceGroup({
  headingId,
  heading,
  members,
  sittingDate,
  parliamentNumber,
  definition,
}: ListAttendanceGroupProps) {
  function renderHeading() {
    return definition ? (
      <PopoverDefinition definition={definition}>
        <span className={DEFINED_TERM_CLASS_NAME}>{heading}</span>
      </PopoverDefinition>
    ) : (
      heading
    )
  }

  return (
    <section aria-labelledby={headingId} className="space-y-2">
      <HeadingSection
        id={headingId}
        name={heading}
        level="h3"
        headingClassName="font-serif text-lg lg:text-xl"
      >
        {renderHeading()} ({members.length.toLocaleString(NUMBER_LOCALE)})
      </HeadingSection>
      {members.length > 0 && (
        <ul className="gap-x-8 text-sm leading-6 sm:columns-2 lg:columns-3">
          {members.map((member, index) => (
            <li key={`${member.name}-${index}`} className="break-inside-avoid">
              {member.person_id !== null ? (
                <HoverCardPerson
                  personId={member.person_id}
                  personSlug={member.person_slug}
                  sittingDate={sittingDate}
                  parliamentNumber={parliamentNumber}
                >
                  <Link
                    to="/people/$personSlug"
                    params={{
                      personSlug: buildPersonSlug(
                        member.person_id,
                        member.person_slug
                      ),
                    }}
                    className={UNDERLINED_LINK_CLASS_NAME}
                  >
                    {member.person_name}
                  </Link>
                </HoverCardPerson>
              ) : (
                <span>{member.name}</span>
              )}
              {member.constituency !== '' && (
                <span className="text-muted-foreground">
                  {' '}
                  {member.constituency}
                </span>
              )}
            </li>
          ))}
        </ul>
      )}
    </section>
  )
}

export function ListAttendance({
  attendance,
  sittingDate,
  parliamentNumber,
}: ListAttendanceProps) {
  return (
    <div className="space-y-6">
      <ListAttendanceGroup
        headingId="present"
        heading="Present"
        members={attendance.filter((member) => member.is_present)}
        sittingDate={sittingDate}
        parliamentNumber={parliamentNumber}
      />
      <ListAttendanceGroup
        headingId="absent"
        heading="Absent"
        members={attendance.filter((member) => !member.is_present)}
        sittingDate={sittingDate}
        parliamentNumber={parliamentNumber}
        definition={ABSENCE_DEFINITION}
      />
    </div>
  )
}
