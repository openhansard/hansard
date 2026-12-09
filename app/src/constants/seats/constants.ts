import type { SeatsNote } from '@/types/seats/interfaces'

// Every room is drawn at this square size, at every width: the 1999 chamber is then 288px wide and fits a phone
export const SEAT_SQUARE_SIZE = 12

export const SEATS_TITLE = 'Seats'

export const PARLIAMENT_KEY_PREFIX = 'parliament-'

export const LEGISLATIVE_ASSEMBLY_KEY_PREFIX = 'legislative-assembly-'

export const SPEAKER_LABEL = 'Speaker'

export const NOMINATED_MEMBERS_LABEL = 'Nominated Members'

export const EX_OFFICIO_MEMBERS_LABEL = 'Ex officio Members'

export const INDEPENDENT_PARTY = 'Independent'

export const NOMINATED_MEMBER_SEAT = 'Nominated Member'

// The seats the 1955 opening list prints for the three officials and the appointed members
export const EX_OFFICIO_SEAT = 'ex-officio'

export const ASSEMBLY_NOMINATED_SEAT = 'Nominated'

// The stored party of an official or an appointed member of 1955, which names no party
export const NO_PARTY_STORED_PARTIES = ['Colonial Government', 'Non-partisan']

export const LEADER_OF_OPPOSITION_OFFICE = 'Leader of the Opposition'

// The seat opposite the Prime Minister is named from the 14th, the first list to print the office
export const FIRST_LEADER_OF_OPPOSITION_PARLIAMENT_NUMBER = 14

// From the 7th, government members who don't fit on the Speaker's right take the front bench opposite first. Report 31492 (17 Mar 1987): "All GPC chairmen are given seats in the front row, a row traditionally reserved for the Opposition." Up to the 6th, and in the Assemblies, that bench fills last: it stood empty in the all-PAP House of 1977 (report 34728)
export const FIRST_SHARED_FRONT_BENCH_PARLIAMENT_NUMBER = 7

// The Proclamation of 24 Aug 2020 appointed Parliament House for the opening (report 11296), so a member on no oath list sits there
export const PARLIAMENT_HOUSE_PLACE = 'Parliament House'

export const ROOM_HEADING_PREFIX = 'At '

export const LEGISLATURE_SELECT_LABEL = 'Parliament'

export const SEATS_NOTE_NUMBER = 1

const NO_OPPOSITION_NOTE_TEXT =
  'No opposition member was elected at the general election.'

// A note only where the drawing shows something a reader would not expect: an empty front bench opposite, or the House in two rooms
export const SEATS_NOTES: Record<string, SeatsNote> = {
  'parliament-1': {
    text: 'The 13 Barisan Sosialis members shown here boycotted Parliament.',
    reportSlug:
      '00069131-ZZ.00052103-ZZ_1#id003_19651214_S0004_T00042-yang-di-message',
  },
  'parliament-2': {
    text: NO_OPPOSITION_NOTE_TEXT,
    reportSlug:
      '00069181-ZZ.00053326-ZZ_1#id003_19680506_S0001_T00011-admin-oaths',
  },
  'parliament-3': {
    text: NO_OPPOSITION_NOTE_TEXT,
    reportSlug:
      '00069264-ZZ.00055151-ZZ_1#id006_19721016_S0006_T00071-president-address',
  },
  'parliament-4': {
    text: NO_OPPOSITION_NOTE_TEXT,
    reportSlug:
      '00069342-ZZ.00056530-ZZ_1#id012_19770228_S0005_T00181-oral-answer',
  },
  'parliament-5': {
    text: NO_OPPOSITION_NOTE_TEXT,
    reportSlug:
      '00069410-ZZ.00057920-ZZ_1#id003_19810218_S0004_T00042-president-address',
  },
  'parliament-14': {
    text: 'Parliament opened in two rooms as a COVID-19 precaution.',
    reportSlug: 'speaker-1451',
  },
}

// Each class is written whole so Tailwind finds it. A two-colour party's square splits on the diagonal from the top left corner, its second colour in the bottom left half. The two colours blend across one pixel at the diagonal, because Chrome paints a hard stop with no smoothing and the edge steps unevenly
export const PARTY_SQUARE_CLASS_NAMES: Record<string, string> = {
  "People's Action Party":
    'bg-linear-to-tr from-party-pap-bottom-left from-[calc(50%-0.5px)] to-party-pap to-[calc(50%+0.5px)]',
  "Workers' Party": 'bg-party-wp',
  'Barisan Sosialis':
    'bg-linear-to-tr from-party-barisan-bottom-left from-[calc(50%-0.5px)] to-party-barisan to-[calc(50%+0.5px)]',
  'Singapore Democratic Party':
    'bg-linear-to-tr from-party-sdp-bottom-left from-[calc(50%-0.5px)] to-party-sdp to-[calc(50%+0.5px)]',
  "Singapore People's Party":
    'bg-linear-to-tr from-party-spp-bottom-left from-[calc(50%-0.5px)] to-party-spp to-[calc(50%+0.5px)]',
  'Singapore Democratic Alliance':
    'bg-linear-to-tr from-party-sda-bottom-left from-[calc(50%-0.5px)] to-party-sda to-[calc(50%+0.5px)]',
  'Progress Singapore Party': 'bg-party-psp',
  "Singapore People's Alliance": 'bg-party-spa',
  'United Malays National Organisation':
    'bg-linear-to-tr from-party-umno-bottom-left from-[calc(50%-0.5px)] to-party-umno to-[calc(50%+0.5px)]',
  'Labour Front': 'bg-party-labour-front',
  'Singapore Alliance': 'bg-party-singapore-alliance',
  'Singapore Progressive Party': 'bg-party-progressive-party',
  'Democratic Party': 'bg-party-democratic-party',
  "United People's Party": 'bg-party-upp',
}
