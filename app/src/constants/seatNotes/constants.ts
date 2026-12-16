import { SeatEventKind } from '@/constants/people/enums'
import type { SeatNote } from '@/types/people/interfaces'

const MUHAMMAD_FAISHAL_IBRAHIM_PERSON_ID = 309

export const PERSON_ID_TO_SEAT_NOTES: Partial<Record<number, SeatNote[]>> = {
  [MUHAMMAD_FAISHAL_IBRAHIM_PERSON_ID]: [
    {
      parliamentNumber: 15,
      legislativeAssemblyElectionYear: null,
      events: [
        {
          kind: SeatEventKind.VACATED,
          date: '2026-07-20',
          status: 'seat vacant',
          event:
            'Resigned the seat, as the Speaker told the House on 4 August 2026.',
          source: { reportSlug: 'speaker-3003' },
        },
      ],
    },
  ],
}
