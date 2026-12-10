import type { HandAliasNote, SeatNote } from '@/types/people/interfaces'

// NOTE: SITTING_MP_DEFINITION in constants/constants.ts and its copy in api/middleware/page_text.py name this Parliament and its first sitting, so they change with it.
export const LATEST_MEMBERSHIP_PARLIAMENT_NUMBER = 15

// The Parliament select's value for the people the Sitting MP badge marks.
export const SITTING_MPS_FILTER = 'sitting'

export const SITTING_MPS_LABEL = 'Sitting MPs'

export const PERSON_TITLE_SUFFIX = 'speeches in Parliament'

export const LEGISLATIVE_ASSEMBLY_PERSON_TITLE_SUFFIX =
  'speeches in the Legislative Assembly'

export const SPELLING_NOTE_ID = 'spelling-note'

export const HAND_ALIAS_NOTE_ID = 'hand-alias-note'

export const SEAT_NOTE_ID = 'seat-note'

export const LEGISLATIVE_ASSEMBLY_FIRST_NOTE_ID = 'assembly-first-note'

export const LEGISLATIVE_ASSEMBLY_1963_NOTE_ID = 'assembly-1963-note'

export const LEGISLATIVE_ASSEMBLY_FIRST_NOTE =
  'The record prints "FIRST LEGISLATIVE ASSEMBLY" at the start of the 1955 and 1959 Assemblies. It also prints this at the first two sittings of the 1963 Assembly.'

export const LEGISLATIVE_ASSEMBLY_1963_NOTE =
  'The Assembly elected on 21 September 1963 became the First Parliament in December 1965. The record files its sittings from 8 December 1965 under Parliament 1.'

export const LEGISLATIVE_ASSEMBLY_1963_ELECTION_YEAR = 1963

export const FIRST_PARLIAMENT_NUMBER = 1

export const SPELLING_NOTE_NUMBER = 1

export const SUMMARY_NOTE_REF_LETTER = 'a'

export const RECORD_NOTE_REF_LETTER = 'b'

export const TWICE_MARKED_REF_LETTERS = [
  SUMMARY_NOTE_REF_LETTER,
  RECORD_NOTE_REF_LETTER,
]

export const OFFICE_CHART_ASSEMBLY_LABEL = 'Assembly'

export const OFFICE_CHART_MISREAD_NOTE_PRINTED_SLOT = '{printed}'

export const OFFICE_CHART_MISREAD_NOTE_READING_SLOT = '{reading}'

export const OFFICE_CHART_MISREAD_NOTE_BOTH_SIDES =
  'Parliament\'s copy reads "{printed}" here. The sittings before and after read "{reading}".'

export const OFFICE_CHART_MISREAD_NOTE_BEFORE =
  'Parliament\'s copy reads "{printed}" here. The sittings before read "{reading}".'

export const OFFICE_CHART_MISREAD_NOTE_AFTER =
  'Parliament\'s copy reads "{printed}" here. The sittings after read "{reading}".'

export const OFFICE_CHART_MINUTES_NOTE_OPENING =
  'Parliament\'s copy reads "{printed}" here.'

export const OFFICE_CHART_MINUTES_NOTE_SOME =
  'Parliament\'s minutes for {n} of these {m} sittings, the Votes and Proceedings, read "{minutes}".'

export const OFFICE_CHART_MINUTES_NOTE_ONE =
  'Parliament\'s minutes for this sitting, the Votes and Proceedings, read "{minutes}".'

export const OFFICE_CHART_MINUTES_NOTE_COUNT_SLOT = '{n}'

export const OFFICE_CHART_MINUTES_NOTE_TOTAL_SLOT = '{m}'

export const OFFICE_CHART_MINUTES_NOTE_MINUTES_SLOT = '{minutes}'

export const OFFICE_CHART_NOTE_SEPARATOR = ' '

export const OFFICE_CHART_MERGED_LABEL_TITLES_SLOT = '{titles}'

export const OFFICE_CHART_MERGED_LABEL_DATES_SLOT = '{dates}'

export const OFFICE_CHART_MERGED_LABEL = 'Office titles: {titles}; {dates}'

export const OFFICE_CHART_MERGED_LABEL_SEPARATOR = '; '

export const OFFICE_CHART_PRINTING_LINE_DATES_SLOT = '{dates}'

export const OFFICE_CHART_PRINTING_LINE_SITTINGS_SLOT = '{sittings}'

export const OFFICE_CHART_PRINTING_LINE = '{dates}, {sittings}'

export const OFFICE_CHART_MERGED_NOTE =
  "Each title stays as Parliament's copy reads it. The site does not correct misspellings."

export const OFFICE_CHART_NOT_A_MEMBER_SUFFIX = ' (not a member)'

export const OFFICE_CHART_SEAT_SEPARATOR = ', '

export const OFFICE_CHART_ATTENDANCE_PRESENT_SLOT = '{present}'

export const OFFICE_CHART_ATTENDANCE_SITTINGS_SLOT = '{sittings}'

export const OFFICE_CHART_ATTENDANCE = 'Present at {present} of {sittings}'

export const OFFICE_CHART_ADDRESSES_SLOT = '{addresses}'

export const OFFICE_CHART_ADDRESSES = 'Addresses: {addresses}'

export const BILL_DEFINITION =
  'A Bill the member spoke on, at one of its readings or in the Budget debate. Speaking from the chair does not count.'

export const MEMBERSHIP_PARLIAMENT_NUMBERS = Array.from(
  { length: LATEST_MEMBERSHIP_PARLIAMENT_NUMBER + 1 },
  (_, parliamentNumber) => parliamentNumber
)

// The scraper stores constituency names without the "GRC" or "SMC" suffix
// that readers often type, so a typed suffix would match nothing.
export const CONSTITUENCY_SUFFIX_WORDS = new Set(['grc', 'smc'])

export const POSTAL_CODE_ENQUIRY_URL =
  'https://app.eservice.eld.gov.sg/voter/postalcodeenquiry.aspx'

const FONG_SIP_CHEE_PERSON_ID = 18

const MOHAMED_SIDIK_PERSON_ID = 549

export const PERSON_ID_TO_HAND_ALIAS_NOTE: Partial<
  Record<number, HandAliasNote>
> = {
  [FONG_SIP_CHEE_PERSON_ID]: {
    sittingDate: '1963-10-22',
    printedName: 'Mr Andrew Fong (Stamford)',
    sources: [
      {
        url: 'https://en.wikipedia.org/wiki/Fong_Sip_Chee',
        title: 'Fong Sip Chee',
      },
      {
        url: 'https://en.wikipedia.org/wiki/3rd_Legislative_Assembly_of_Singapore',
        title: '3rd Legislative Assembly of Singapore',
      },
    ],
  },
  [MOHAMED_SIDIK_PERSON_ID]: {
    sittingDate: '1955-06-29',
    printedName: 'Inche Mohamed Sidik Bin H. A. Hamid',
    sources: [],
    question: {
      reportSlug:
        '00068857-ZZ.00047100-ZZ_1#id014_19550629_S0007_T00181-oral-answer',
      identification:
        "The Minister's reply identifies the asker as the Member for the Southern Islands.",
    },
  },
}

const MUHAMMAD_FAISHAL_IBRAHIM_PERSON_ID = 309

export const PERSON_ID_TO_SEAT_NOTE: Partial<Record<number, SeatNote>> = {
  [MUHAMMAD_FAISHAL_IBRAHIM_PERSON_ID]: {
    parliamentNumber: 15,
    vacatedOn: '2026-07-20',
    status: 'seat vacant',
    event: 'Resigned the seat, as the Speaker told the House on 4 August 2026.',
    sourceReportSlug: 'speaker-3003',
  },
}
