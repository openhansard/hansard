import { LOST_CHARACTER } from '@/constants/reports/constants'
import type { LostCharacterReadings } from '@/types/reports/interfaces'
import { useQuery } from '@tanstack/react-query'

async function loadLostCharacterNoteTools() {
  const [{ buildLostCharacterNotesBySegment }, readingsModule] =
    await Promise.all([
      import('@/lib/lostCharacterNotes'),
      import('@/constants/lostCharacterNotes/readings.json'),
    ])
  return {
    buildLostCharacterNotesBySegment,
    readings: readingsModule.default as LostCharacterReadings,
  }
}

// NOTE: the note code and the readings load only when a report page shows a "�", so the first load stays under its size budget.
export function useLostCharacterNotes(
  reportSlug: string | undefined,
  transcript: string
) {
  const isNeeded =
    reportSlug !== undefined && transcript.includes(LOST_CHARACTER)
  const { data } = useQuery({
    queryKey: ['lost-character-notes'],
    queryFn: loadLostCharacterNoteTools,
    enabled: isNeeded,
    staleTime: Infinity,
  })

  function getLostCharacterNotesBySegment(
    segmentTexts: string[]
  ): (string | undefined)[][] | undefined {
    if (!isNeeded || data === undefined) return undefined
    return data.buildLostCharacterNotesBySegment(
      transcript,
      data.readings[reportSlug],
      segmentTexts
    )
  }

  return { getLostCharacterNotesBySegment }
}
