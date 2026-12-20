import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import type { PersonData } from '@/api/people/getAllPersons'
import { HeadingSection } from '@/components/layout/HeadingSection'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { ListPartyNotes } from '@/components/people/ListPartyNotes'
import { PopoverSittingMember } from '@/components/people/PopoverSittingMember'
import { TextMatchedNameSpelling } from '@/components/people/TextMatchedNameSpelling'
import { TextPartyNoteMarker } from '@/components/people/TextPartyNoteMarker'
import { TextHighlighted } from '@/components/reports/TextHighlighted'
import {
  ENTITY_LINK_CLASS_NAME,
  PHONE_MEDIA_QUERY,
  SECTION_HEADING_CLASS_NAME,
  SECTION_HEADING_ROW_CLASS_NAME,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import { formatMembershipParliament } from '@/lib/format'
import {
  getMembershipSeatRuns,
  listLegislatureTerms,
} from '@/lib/membershipSeatRuns'
import {
  buildPersonSlug,
  formatCount,
  getMembershipListKey,
  getPersonsMembershipToPartyNote,
  isSittingMember,
} from '@/lib/utils'
import { Link, useLocation } from '@tanstack/react-router'
import { Users } from 'lucide-react'
import { Fragment, startTransition, useEffect, useState } from 'react'

interface ListPersonsProps {
  persons: PersonData[]
  parliaments: ParliamentData[]
  legislativeAssemblies: LegislativeAssemblyData[]
  typedName: string
  namePattern: RegExp | undefined
  constituencyPattern: RegExp | undefined
}

const LETTER_HEADING_ID_PREFIX = 'letter-'

const FIRST_SCREEN_PERSON_COUNT = 40

// History entries that have shown this list since the page loaded.
const shownHistoryEntryKeys = new Set<string>()

function groupPersonsByLetter(
  persons: PersonData[]
): Map<string, PersonData[]> {
  const letterToPersons = new Map<string, PersonData[]>()
  for (const person of persons) {
    const letter = person.canonical_name.charAt(0).toUpperCase()
    const letterPersons = letterToPersons.get(letter) ?? []
    letterPersons.push(person)
    letterToPersons.set(letter, letterPersons)
  }
  return letterToPersons
}

export function ListPersons({
  persons,
  parliaments,
  legislativeAssemblies,
  typedName,
  namePattern,
  constituencyPattern,
}: ListPersonsProps) {
  const { isMatching: isPhone } = useMediaQuery(PHONE_MEDIA_QUERY)
  const terms = listLegislatureTerms(parliaments, legislativeAssemblies)
  const membershipToPartyNote = getPersonsMembershipToPartyNote(persons)
  const historyEntryKey = useLocation({
    select: (location) => location.state.__TSR_key,
  })
  // NOTE: arriving from the menu draws the first screen of rows at once and the rest straight after, because building every row before the first paint froze Firefox for about 130 ms. Coming back to an entry that showed the list, as Back does, draws every row at once, so the router can restore the reader's place on a page of full height.
  const [isEveryRowShown, setIsEveryRowShown] = useState<boolean>(
    () =>
      historyEntryKey === undefined ||
      shownHistoryEntryKeys.has(historyEntryKey)
  )
  const shownPersons = isEveryRowShown
    ? persons
    : persons.slice(0, FIRST_SCREEN_PERSON_COUNT)

  useEffect(
    function rememberHistoryEntryShown() {
      if (historyEntryKey !== undefined)
        shownHistoryEntryKeys.add(historyEntryKey)
    },
    [historyEntryKey]
  )

  useEffect(
    function showEveryRowAfterFirstScreen() {
      if (!isEveryRowShown) startTransition(() => setIsEveryRowShown(true))
    },
    [isEveryRowShown]
  )

  function renderConstituencyLink(constituency: string) {
    return (
      <Link
        to="/search"
        search={{ constituency }}
        className={UNDERLINED_LINK_CLASS_NAME}
      >
        <TextHighlighted text={constituency} pattern={constituencyPattern} />
      </Link>
    )
  }

  function renderMemberships(person: PersonData) {
    return person.memberships.map((membership, index) => (
      <Fragment key={getMembershipListKey(membership)}>
        {index > 0 && '; '}
        {formatMembershipParliament(membership, legislativeAssemblies)}
        {membership.constituencies.map((constituency) => (
          <Fragment key={constituency}>
            {', '}
            {renderConstituencyLink(constituency)}
          </Fragment>
        ))}
        {`, ${membership.party}`}
        <TextPartyNoteMarker
          partyNote={membershipToPartyNote.get(membership)}
        />
      </Fragment>
    ))
  }

  // NOTE: on a phone each seat shows with the years it was held and no party, because a member of many Parliaments filled several lines with the same seat and party. Where a term had no seat, the party stands in. The party notes explain parties the line leaves out, so they go too. The person page keeps every membership. Royce's pick of 20 Dec 2026 (inbox round 177, draft 2), against his rule of 7 Dec 2026 that every printed value shows on every device.
  function renderSeatRuns(person: PersonData) {
    return getMembershipSeatRuns(person.memberships, terms).map(
      (run, index) => (
        <Fragment key={run.key}>
          {index > 0 && '; '}
          {run.constituencies.length === 0
            ? run.party
            : run.constituencies.map((constituency, constituencyIndex) => (
                <Fragment key={constituency}>
                  {constituencyIndex > 0 && ', '}
                  {renderConstituencyLink(constituency)}
                </Fragment>
              ))}
          {run.years !== '' && `, ${run.years}`}
        </Fragment>
      )
    )
  }

  function renderPerson(person: PersonData) {
    return (
      <li
        key={person.person_id}
        className="border-separator space-y-1 border-b py-2 last:border-b-0"
      >
        <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
          <Link
            to="/people/$personSlug"
            params={{
              personSlug: buildPersonSlug(person.person_id, person.person_slug),
            }}
            className={ENTITY_LINK_CLASS_NAME}
          >
            <TextHighlighted
              text={person.canonical_name}
              pattern={namePattern}
            />
          </Link>
          {isSittingMember(person.memberships) && <PopoverSittingMember />}
        </div>
        <TextMatchedNameSpelling
          typedName={typedName}
          person={person}
          namePattern={namePattern}
        />
        <p className="text-muted-foreground text-sm">
          {isPhone ? renderSeatRuns(person) : renderMemberships(person)}
        </p>
      </li>
    )
  }

  // NOTE: one status region holds the count or the empty notice, so a screen reader hears the change when the typed name stops matching.
  return (
    <>
      <div className="space-y-2">
        <div className="space-y-8">
          {[...groupPersonsByLetter(shownPersons)].map(
            ([letter, letterPersons]) => {
              const headingId = `${LETTER_HEADING_ID_PREFIX}${letter}`
              return (
                <section
                  key={letter}
                  aria-labelledby={headingId}
                  className="space-y-2"
                >
                  <HeadingSection
                    id={headingId}
                    name={letter}
                    className={SECTION_HEADING_ROW_CLASS_NAME}
                    headingClassName={SECTION_HEADING_CLASS_NAME}
                  />
                  <ul>{letterPersons.map(renderPerson)}</ul>
                </section>
              )
            }
          )}
        </div>
        <div role="status">
          {persons.length === 0 ? (
            <NoticeEmpty
              icon={Users}
              title="No people match these filters"
              description="Try fewer filters or a different spelling."
            />
          ) : (
            <p className="text-muted-foreground text-sm">
              {formatCount(persons.length, 'person', 'people')}
            </p>
          )}
        </div>
      </div>
      {!isPhone && (
        <ListPartyNotes notes={[...membershipToPartyNote.values()]} />
      )}
    </>
  )
}
