import type { PersonData } from '@/api/people/getAllPersons'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { BadgeSittingMember } from '@/components/people/BadgeSittingMember'
import { ListPartyNotes } from '@/components/people/ListPartyNotes'
import { TextMatchedNameSpelling } from '@/components/people/TextMatchedNameSpelling'
import { TextPartyNoteMarker } from '@/components/people/TextPartyNoteMarker'
import { TextHighlighted } from '@/components/reports/TextHighlighted'
import { NUMBER_LOCALE } from '@/constants/constants'
import { formatParliament } from '@/lib/format'
import {
  buildPersonSlug,
  getPersonsMembershipToPartyNote,
  isSittingMember,
} from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { Users } from 'lucide-react'
import { Fragment } from 'react'

interface ListPersonsProps {
  persons: PersonData[]
  typedName: string
  namePattern: RegExp | undefined
  constituencyPattern: RegExp | undefined
}

export function ListPersons({
  persons,
  typedName,
  namePattern,
  constituencyPattern,
}: ListPersonsProps) {
  const membershipToPartyNote = getPersonsMembershipToPartyNote(persons)

  // NOTE: one status region holds the count or the empty notice, so a screen reader hears the change when the typed name stops matching.
  return (
    <>
      <div className="space-y-2">
        <div role="status">
          {persons.length === 0 ? (
            <NoticeEmpty
              icon={Users}
              title="No people match these filters"
              description="Try fewer filters or a different spelling."
            />
          ) : (
            <p className="text-muted-foreground text-sm">
              {persons.length.toLocaleString(NUMBER_LOCALE)}{' '}
              {persons.length === 1 ? 'person' : 'people'}
            </p>
          )}
        </div>
        <ul>
          {persons.map((person) => (
            <li
              key={person.person_id}
              className="border-separator space-y-1 border-b py-3 last:border-b-0"
            >
              <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
                <Link
                  to="/people/$personSlug"
                  params={{
                    personSlug: buildPersonSlug(
                      person.person_id,
                      person.person_slug
                    ),
                  }}
                  className="text-link focus-visible:decoration-ring font-semibold outline-hidden hover:underline focus-visible:underline"
                >
                  <TextHighlighted
                    text={person.canonical_name}
                    pattern={namePattern}
                  />
                </Link>
                {isSittingMember(person.memberships) && <BadgeSittingMember />}
              </div>
              <TextMatchedNameSpelling
                typedName={typedName}
                person={person}
                namePattern={namePattern}
              />
              <p className="text-muted-foreground text-sm">
                {person.memberships.map((membership, index) => (
                  <Fragment
                    key={`${membership.parliament_number}-${membership.party}`}
                  >
                    {index > 0 && '; '}
                    {formatParliament(membership.parliament_number)}
                    {membership.constituencies.map((constituency) => (
                      <Fragment key={constituency}>
                        {', '}
                        <Link
                          to="/search"
                          search={{ constituency }}
                          className="text-link focus-visible:decoration-ring outline-hidden hover:underline focus-visible:underline"
                        >
                          <TextHighlighted
                            text={constituency}
                            pattern={constituencyPattern}
                          />
                        </Link>
                      </Fragment>
                    ))}
                    {`, ${membership.party}`}
                    <TextPartyNoteMarker
                      partyNote={membershipToPartyNote.get(membership)}
                    />
                  </Fragment>
                ))}
              </p>
            </li>
          ))}
        </ul>
      </div>
      <ListPartyNotes notes={[...membershipToPartyNote.values()]} />
    </>
  )
}
