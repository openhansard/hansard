import type { MembershipData, PersonData } from '@/api/people/getAllPersons'
import { ListPartyNotes } from '@/components/people/ListPartyNotes'
import { PopoverSittingMember } from '@/components/people/PopoverSittingMember'
import { TextMatchedNameSpelling } from '@/components/people/TextMatchedNameSpelling'
import { TextPartyNoteMarker } from '@/components/people/TextPartyNoteMarker'
import {
  ENTITY_LINK_CLASS_NAME,
  LINK_CLASS_NAME,
  NUMBER_LOCALE,
} from '@/constants/constants'
import { usePersonMatches } from '@/hooks/usePersonMatches'
import { formatMembershipParliaments, getMembershipParties } from '@/lib/format'
import { getPersonNameMatches } from '@/lib/personName'
import {
  buildPersonSlug,
  getMembershipListKey,
  getPersonsMembershipToPartyNote,
  isSittingMember,
} from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { Fragment } from 'react'

const PERSON_MATCHES_HEADING = 'People'

const PERSON_MATCHES_MAX_LISTED = 3

function getPersonsMergedById(
  first: PersonData[],
  second: PersonData[]
): PersonData[] {
  const personIds = new Set(first.map((person) => person.person_id))
  return [
    ...first,
    ...second.filter((person) => !personIds.has(person.person_id)),
  ]
}

function getMembershipConstituencies(memberships: MembershipData[]): string[] {
  return [
    ...new Set(memberships.flatMap((membership) => membership.constituencies)),
  ]
}

function getPersonsMatchingName(
  persons: PersonData[],
  words: string
): PersonData[] {
  return getPersonNameMatches(words, persons)
    .sort(
      (a, b) =>
        a.rank - b.rank ||
        a.person.canonical_name.localeCompare(b.person.canonical_name)
    )
    .map((match) => match.person)
}

interface ListPersonMatchesProps {
  words: string
  hasPerson: boolean
}

export function ListPersonMatches({
  words,
  hasPerson,
}: ListPersonMatchesProps) {
  const {
    canMatchPeople,
    allPersons,
    personsByConstituency,
    isLoadingPersonMatches,
  } = usePersonMatches(words, hasPerson)

  if (!canMatchPeople || isLoadingPersonMatches) return null
  const personsByName = getPersonsMatchingName(
    allPersons.data?.persons ?? [],
    words
  )
  const matches = getPersonsMergedById(
    personsByName,
    personsByConstituency.data?.persons ?? []
  )
  if (matches.length === 0) return null

  const membershipToPartyNote = getPersonsMembershipToPartyNote(matches)
  const peopleSearch =
    personsByName.length === 0 ? { constituency: words } : { name: words }

  return (
    <section aria-labelledby="person-matches-heading" className="space-y-4">
      <h2
        id="person-matches-heading"
        className="font-serif text-xl lg:text-2xl"
      >
        {PERSON_MATCHES_HEADING}
      </h2>
      {matches.length > PERSON_MATCHES_MAX_LISTED ? (
        <p>
          {matches.length.toLocaleString(NUMBER_LOCALE)} people match &quot;
          {words}&quot;.{' '}
          <Link to="/people" search={peopleSearch} className={LINK_CLASS_NAME}>
            See them all
          </Link>
        </p>
      ) : (
        <>
          <ul>
            {matches.map((person) => (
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
                    className={ENTITY_LINK_CLASS_NAME}
                  >
                    {person.canonical_name}
                  </Link>
                  {isSittingMember(person.memberships) && (
                    <PopoverSittingMember />
                  )}
                </div>
                <TextMatchedNameSpelling typedName={words} person={person} />
                <p className="text-muted-foreground text-sm">
                  {formatMembershipParliaments(person.memberships)}
                  {getMembershipParties(person.memberships).map((party) => (
                    <Fragment key={party}>
                      {`, ${party}`}
                      {person.memberships
                        .filter((membership) => membership.party === party)
                        .map((membership) => (
                          <TextPartyNoteMarker
                            key={getMembershipListKey(membership)}
                            partyNote={membershipToPartyNote.get(membership)}
                          />
                        ))}
                    </Fragment>
                  ))}
                  {getMembershipConstituencies(person.memberships).map(
                    (constituency) => `, ${constituency}`
                  )}
                </p>
                <p>
                  <Link
                    to="/search"
                    search={(previous) => ({
                      parliament: previous.parliament,
                      from: previous.from,
                      to: previous.to,
                      type: previous.type,
                      person: person.person_id,
                    })}
                    className={LINK_CLASS_NAME}
                  >
                    Paragraphs by {person.canonical_name}
                  </Link>
                </p>
              </li>
            ))}
          </ul>
          <ListPartyNotes notes={[...membershipToPartyNote.values()]} />
        </>
      )}
    </section>
  )
}
