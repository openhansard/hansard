import type { GetAllParliamentsResponse } from '@/api/parliaments/getAllParliaments'
import type { MembershipData, PersonData } from '@/api/people/getAllPersons'
import type { SittingData } from '@/api/sittings/getAllSittings'
import type { AttendanceData } from '@/api/sittings/getSitting'
import { LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER } from '@/constants/constants'
import { OfficeClass } from '@/constants/offices/enums'
import {
  ASSEMBLY_NOMINATED_SEAT,
  EX_OFFICIO_SEAT,
  FIRST_LEADER_OF_OPPOSITION_PARLIAMENT_NUMBER,
  FIRST_SHARED_FRONT_BENCH_PARLIAMENT_NUMBER,
  LEADER_OF_OPPOSITION_OFFICE,
  LEGISLATIVE_ASSEMBLY_KEY_PREFIX,
  NO_PARTY_STORED_PARTIES,
  NOMINATED_MEMBER_SEAT,
  PARLIAMENT_HOUSE_PLACE,
  PARLIAMENT_KEY_PREFIX,
  ROOM_HEADING_PREFIX,
  SEAT_SQUARE_SIZE,
} from '@/constants/seats/constants'
import { buildChamberPlan, type ChamberPlan } from '@/lib/chamberPlan'
import {
  buildChamberParties,
  type ChamberMember,
  type ChamberPlanSeating,
  compareChamberMembers,
  seatChamberPlan,
} from '@/lib/chamberPlanSeats'
import {
  formatLegislativeAssembly,
  formatParliament,
  formatParliamentOption,
} from '@/lib/format'

const FRONT_BENCH_OFFICE_CLASSES = new Set<OfficeClass>([
  OfficeClass.PRIME_MINISTER,
  OfficeClass.DEPUTY_PRIME_MINISTER,
  OfficeClass.MINISTER,
])

const SPEAKER_PATTERN = /speaker/i

const DEPUTY_SPEAKER_PATTERN = /deputy speaker/i

const CHIEF_MINISTER_PATTERN = /^chief minister/i

// One of the 18 legislatures: the three Legislative Assemblies, then the Parliaments
export interface Legislature {
  key: string
  label: string
  // The legislature as the site names it in a page title: "Parliament 4", or the Assembly with its years
  name: string
  openingDate: string
  // 0 for an Assembly, as the API files it
  parliamentNumber: number
  assemblyElectionYear: number | null
}

export interface SeatsRoom {
  heading: string | null
  plan: ChamberPlan
  seating: ChamberPlanSeating
}

export interface LegislatureSeating {
  openingDate: string
  parliamentNumber: number
  nominatedFrom: string | null
  nominatedCount: number
  rooms: SeatsRoom[]
}

export interface LegislatureSeatingAnswers {
  legislature: Legislature
  openingAttendance: AttendanceData[]
  // The attendance of the sitting after the opening, whose list adds any member the opening list leaves out
  nextAttendance: AttendanceData[]
  // GET /people for the Parliament, or for the Assemblies (parliament number 0)
  persons: PersonData[]
}

export function buildLegislatureKey(
  parliamentNumber: number,
  assemblyElectionYear: number | null
): string {
  return assemblyElectionYear === null
    ? `${PARLIAMENT_KEY_PREFIX}${parliamentNumber}`
    : `${LEGISLATIVE_ASSEMBLY_KEY_PREFIX}${assemblyElectionYear}`
}

export function listLegislatures(
  answer: GetAllParliamentsResponse
): Legislature[] {
  const assemblies = [...answer.legislative_assemblies]
    .sort((first, second) => first.election_year - second.election_year)
    .map((legislativeAssembly) => ({
      key: buildLegislatureKey(
        LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
        legislativeAssembly.election_year
      ),
      label: formatLegislativeAssembly(legislativeAssembly),
      name: formatLegislativeAssembly(legislativeAssembly),
      openingDate: legislativeAssembly.first_sitting_date,
      parliamentNumber: LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
      assemblyElectionYear: legislativeAssembly.election_year,
    }))
  const parliaments = answer.parliaments
    .filter(
      (parliament) =>
        parliament.parliament_number !== LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
    )
    .sort((first, second) => first.parliament_number - second.parliament_number)
    .map((parliament) => ({
      key: buildLegislatureKey(parliament.parliament_number, null),
      label: formatParliamentOption(parliament),
      name: formatParliament(parliament.parliament_number),
      openingDate: parliament.first_sitting_date,
      parliamentNumber: parliament.parliament_number,
      assemblyElectionYear: null,
    }))
  return [...assemblies, ...parliaments]
}

// No key is the address /seats, which shows the latest legislature
export function findLegislature(
  legislatures: Legislature[],
  legislatureKey: string | undefined
): Legislature | undefined {
  if (legislatureKey === undefined) return legislatures[legislatures.length - 1]
  return legislatures.find((legislature) => legislature.key === legislatureKey)
}

export function findNextSittingDate(
  sittings: SittingData[],
  openingDate: string
): string | null {
  const laterDates = sittings
    .map((sitting) => sitting.sitting_date)
    .filter((sittingDate) => sittingDate > openingDate)
    .sort()
  return laterDates.length > 0 ? laterDates[0] : null
}

function findLegislatureMembership(
  person: PersonData | undefined,
  legislature: Legislature
): MembershipData | undefined {
  return person?.memberships.find(
    (membership) =>
      membership.is_member &&
      membership.parliament_number === legislature.parliamentNumber &&
      membership.legislative_assembly_election_year ===
        legislature.assemblyElectionYear
  )
}

// A Parliament: the latest dated affiliation started on or before the opening, else the stored party. An Assembly term's party is already the one on its first list, and an official's or an appointed member's names no party
function getPartyOnDay(
  membership: MembershipData | undefined,
  legislature: Legislature
): string {
  if (membership === undefined) return ''
  if (legislature.assemblyElectionYear !== null) {
    return NO_PARTY_STORED_PARTIES.includes(membership.party)
      ? ''
      : membership.party
  }
  const started = membership.party_affiliations
    .filter((affiliation) => affiliation.started_on <= legislature.openingDate)
    .sort((first, second) => first.started_on.localeCompare(second.started_on))
  return started.length > 0
    ? started[started.length - 1].party
    : membership.party
}

function buildListMember(
  row: AttendanceData,
  personsById: Map<number, PersonData>,
  legislature: Legislature
): ChamberMember {
  const isLinked = row.person_id !== null
  const isAssembly = legislature.assemblyElectionYear !== null
  const partyOnDay = getPartyOnDay(
    findLegislatureMembership(
      row.person_id === null ? undefined : personsById.get(row.person_id),
      legislature
    ),
    legislature
  )
  return {
    name: isLinked ? row.person_name : row.name,
    personId: row.person_id,
    personSlug: isLinked ? row.person_slug : null,
    seat: row.constituency,
    partyOnDay,
    isSpeaker: row.offices.some(
      (office) =>
        SPEAKER_PATTERN.test(office.office_printed) &&
        !DEPUTY_SPEAKER_PATTERN.test(office.office_printed)
    ),
    isFrontBench: row.offices.some((office) =>
      FRONT_BENCH_OFFICE_CLASSES.has(office.office_class)
    ),
    isPrimeMinister: row.offices.some(
      (office) =>
        office.office_class === OfficeClass.PRIME_MINISTER ||
        CHIEF_MINISTER_PATTERN.test(office.office_printed)
    ),
    isLeaderOfOpposition:
      legislature.parliamentNumber >=
        FIRST_LEADER_OF_OPPOSITION_PARLIAMENT_NUMBER &&
      row.offices.some(
        (office) => office.office_printed === LEADER_OF_OPPOSITION_OFFICE
      ),
    nominatedFrom: null,
    isExOfficio: isAssembly && row.constituency === EX_OFFICIO_SEAT,
    isNominatedOnList:
      isAssembly &&
      row.constituency === ASSEMBLY_NOMINATED_SEAT &&
      partyOnDay === '',
  }
}

// The opening list plus any member the next list adds. The list prints absent members last, so one alphabetical order keeps a seat from saying who attended
function listSeatedRows(answers: LegislatureSeatingAnswers): AttendanceData[] {
  const openingPersonIds = new Set(
    answers.openingAttendance.map((row) => row.person_id)
  )
  return [
    ...answers.openingAttendance,
    ...answers.nextAttendance.filter(
      (row) => row.person_id !== null && !openingPersonIds.has(row.person_id)
    ),
  ]
}

interface NominatedBatch {
  firstSittingDate: string
  members: ChamberMember[]
}

// The Nominated Members who first sat on the earliest date any did, drawn at the opening they were not at
function findNominatedBatch(
  persons: PersonData[],
  legislature: Legislature,
  seatedPersonIds: Set<number>
): NominatedBatch | null {
  const nominated = persons.flatMap((person) => {
    const membership = findLegislatureMembership(person, legislature)
    if (
      membership === undefined ||
      membership.first_sitting_date === null ||
      !membership.constituencies.includes(NOMINATED_MEMBER_SEAT) ||
      seatedPersonIds.has(person.person_id)
    ) {
      return []
    }
    return [{ person, firstSittingDate: membership.first_sitting_date }]
  })
  if (nominated.length === 0) return null
  const firstSittingDate = nominated
    .map((entry) => entry.firstSittingDate)
    .sort()[0]
  return {
    firstSittingDate,
    members: nominated
      .filter((entry) => entry.firstSittingDate === firstSittingDate)
      .map(({ person }) => ({
        name: person.canonical_name,
        personId: person.person_id,
        personSlug: person.person_slug,
        seat: NOMINATED_MEMBER_SEAT,
        partyOnDay: '',
        isSpeaker: false,
        isFrontBench: false,
        isPrimeMinister: false,
        isLeaderOfOpposition: false,
        nominatedFrom: firstSittingDate,
        isExOfficio: false,
        isNominatedOnList: false,
      }))
      .sort(compareChamberMembers),
  }
}

interface RoomMembers {
  place: string | null
  members: ChamberMember[]
}

// The House opened in one room unless the oath record puts members in more than one place. Then Parliament House, where a member on no oath list sits, comes first, and the other places follow in the order the list first names them
function groupMembersByPlace(
  rows: AttendanceData[],
  members: ChamberMember[]
): RoomMembers[] {
  if (rows.every((row) => row.oath_place === null)) {
    return [{ place: null, members }]
  }
  const places = [
    PARLIAMENT_HOUSE_PLACE,
    ...new Set(
      rows
        .map((row) => row.oath_place)
        .filter((place) => place !== null && place !== PARLIAMENT_HOUSE_PLACE)
    ),
  ]
  return places.map((place) => ({
    place,
    members: members.filter(
      (_, index) => (rows[index].oath_place ?? PARLIAMENT_HOUSE_PLACE) === place
    ),
  }))
}

export function buildLegislatureSeating(
  answers: LegislatureSeatingAnswers
): LegislatureSeating {
  const { legislature } = answers
  const personsById = new Map(
    answers.persons.map((person) => [person.person_id, person])
  )
  const rows = listSeatedRows(answers)
  const members = rows.map((row) =>
    buildListMember(row, personsById, legislature)
  )
  const batch = findNominatedBatch(
    answers.persons,
    legislature,
    new Set(
      rows.flatMap((row) => (row.person_id === null ? [] : [row.person_id]))
    )
  )
  const parties = buildChamberParties(members)
  const isFrontRowKept =
    legislature.parliamentNumber < FIRST_SHARED_FRONT_BENCH_PARLIAMENT_NUMBER
  const rooms = groupMembersByPlace(rows, members).map((room, roomIndex) => {
    const isFirstRoom = roomIndex === 0
    const plan = buildChamberPlan({
      sittingDate: legislature.openingDate,
      squareSize: SEAT_SQUARE_SIZE,
      isPlainRoom: room.place !== null && room.place !== PARLIAMENT_HOUSE_PLACE,
    })
    return {
      heading:
        room.place === null ? null : `${ROOM_HEADING_PREFIX}${room.place}`,
      plan,
      seating: seatChamberPlan(
        plan,
        [...room.members].sort(compareChamberMembers),
        isFirstRoom && batch !== null ? batch.members : [],
        parties,
        isFrontRowKept
      ),
    }
  })
  return {
    openingDate: legislature.openingDate,
    parliamentNumber: legislature.parliamentNumber,
    nominatedFrom: batch?.firstSittingDate ?? null,
    nominatedCount: batch?.members.length ?? 0,
    rooms,
  }
}
