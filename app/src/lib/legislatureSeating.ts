import type { GetAllParliamentsResponse } from '@/api/parliaments/getAllParliaments'
import type {
  OpeningSittingData,
  OpeningSittingMemberData,
  OpeningSittingNominatedMemberData,
} from '@/api/sittings/getAllOpeningSittings'
import { LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER } from '@/constants/constants'
import { OfficeClass } from '@/constants/offices/enums'
import {
  ASSEMBLY_NOMINATED_SEAT,
  EX_OFFICIO_SEAT,
  FIRST_LEADER_OF_OPPOSITION_PARLIAMENT_NUMBER,
  LEADER_OF_OPPOSITION_OFFICE,
  LEGISLATIVE_ASSEMBLY_KEY_PREFIX,
  NO_PARTY_STORED_PARTIES,
  NOMINATED_MEMBER_SEAT,
  PARLIAMENT_HOUSE_PLACE,
  PARLIAMENT_KEY_PREFIX,
  ROOM_HEADING_PREFIX,
} from '@/constants/seats/constants'
import {
  buildChamberParties,
  buildChamberRows,
  type ChamberMember,
  type ChamberRow,
  compareChamberMembers,
} from '@/lib/chamberRows'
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
  rows: ChamberRow[]
}

export interface LegislatureSeating {
  openingDate: string
  parliamentNumber: number
  nominatedFrom: string | null
  nominatedCount: number
  rooms: SeatsRoom[]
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

// The Parliaments, then the Legislative Assemblies, each newest first, as the Sittings year column orders its years
export function groupLegislaturesNewestFirst(
  legislatures: Legislature[]
): Legislature[][] {
  const newestFirst = [...legislatures].reverse()
  return [
    newestFirst.filter(
      (legislature) => legislature.assemblyElectionYear === null
    ),
    newestFirst.filter(
      (legislature) => legislature.assemblyElectionYear !== null
    ),
  ].filter((group) => group.length > 0)
}

// No key is the address /seats, which shows the latest legislature
export function findLegislature(
  legislatures: Legislature[],
  legislatureKey: string | undefined
): Legislature | undefined {
  if (legislatureKey === undefined) return legislatures[legislatures.length - 1]
  return legislatures.find((legislature) => legislature.key === legislatureKey)
}

export function findOpeningSitting(
  openingSittings: OpeningSittingData[],
  legislature: Legislature
): OpeningSittingData | undefined {
  return openingSittings.find(
    (openingSitting) =>
      openingSitting.parliament_number === legislature.parliamentNumber &&
      openingSitting.legislative_assembly_election_year ===
        legislature.assemblyElectionYear
  )
}

// An official's or an appointed member's stored party in an Assembly names no party
function getPartyOnDay(
  row: OpeningSittingMemberData,
  legislature: Legislature
): string {
  if (
    legislature.assemblyElectionYear !== null &&
    NO_PARTY_STORED_PARTIES.includes(row.party)
  ) {
    return ''
  }
  return row.party
}

function buildListMember(
  row: OpeningSittingMemberData,
  legislature: Legislature
): ChamberMember {
  const isLinked = row.person_id !== null
  const isAssembly = legislature.assemblyElectionYear !== null
  const partyOnDay = getPartyOnDay(row, legislature)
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

interface NominatedBatch {
  firstSittingDate: string
  members: ChamberMember[]
}

// The Nominated Members who first sat on the earliest date any did, drawn at the opening they were not at
function findNominatedBatch(
  nominatedMembers: OpeningSittingNominatedMemberData[],
  seatedPersonIds: Set<number>
): NominatedBatch | null {
  const nominated = nominatedMembers.filter(
    (nominatedMember) => !seatedPersonIds.has(nominatedMember.person_id)
  )
  if (nominated.length === 0) return null
  const firstSittingDate = nominated
    .map((nominatedMember) => nominatedMember.first_sitting_date)
    .sort()[0]
  return {
    firstSittingDate,
    members: nominated
      .filter(
        (nominatedMember) =>
          nominatedMember.first_sitting_date === firstSittingDate
      )
      .map((nominatedMember) => ({
        name: nominatedMember.person_name,
        personId: nominatedMember.person_id,
        personSlug: nominatedMember.person_slug,
        seat: NOMINATED_MEMBER_SEAT,
        partyOnDay: '',
        isSpeaker: false,
        isFrontBench: false,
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
  rows: OpeningSittingMemberData[],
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
  legislature: Legislature,
  openingSitting: OpeningSittingData
): LegislatureSeating {
  const rows = openingSitting.members
  const members = rows.map((row) => buildListMember(row, legislature))
  const batch = findNominatedBatch(
    openingSitting.nominated_members,
    new Set(
      rows.flatMap((row) => (row.person_id === null ? [] : [row.person_id]))
    )
  )
  const partyBlocks = buildChamberParties(members)
  const rooms = groupMembersByPlace(rows, members).map((room, roomIndex) => ({
    heading: room.place === null ? null : `${ROOM_HEADING_PREFIX}${room.place}`,
    rows: buildChamberRows(
      room.members,
      roomIndex === 0 && batch !== null ? batch.members : [],
      partyBlocks
    ),
  }))
  return {
    openingDate: legislature.openingDate,
    parliamentNumber: legislature.parliamentNumber,
    nominatedFrom: batch?.firstSittingDate ?? null,
    nominatedCount: batch?.members.length ?? 0,
    rooms,
  }
}
