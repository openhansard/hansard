import { useGetAllPersons } from '@/api/people/getAllPersons'
import { useGetAllSittings } from '@/api/sittings/getAllSittings'
import { useGetSitting } from '@/api/sittings/getSitting'
import {
  buildLegislatureSeating,
  findNextSittingDate,
  type Legislature,
} from '@/lib/legislatureSeating'

export function useLegislatureSeating(legislature: Legislature) {
  const sittings = useGetAllSittings(
    legislature.assemblyElectionYear === null
      ? { parliament_number: legislature.parliamentNumber }
      : { assembly_election_year: legislature.assemblyElectionYear }
  )
  const openingSitting = useGetSitting({
    sitting_date: legislature.openingDate,
  })
  const nextSittingDate =
    sittings.data === undefined
      ? null
      : findNextSittingDate(sittings.data.sittings, legislature.openingDate)
  // Until the next date is known this asks for the opening sitting again, which the cache already holds, so it sends no second request
  const nextSitting = useGetSitting({
    sitting_date: nextSittingDate ?? legislature.openingDate,
  })
  const persons = useGetAllPersons({
    parliament_number: legislature.parliamentNumber,
  })
  const isLoadingSeating =
    sittings.isLoading ||
    openingSitting.isLoading ||
    nextSitting.isLoading ||
    persons.isLoading
  const isLoadingSeatingError =
    sittings.isLoadingError ||
    openingSitting.isLoadingError ||
    nextSitting.isLoadingError ||
    persons.isLoadingError
  const seating =
    sittings.data === undefined ||
    openingSitting.data === undefined ||
    nextSitting.data === undefined ||
    persons.data === undefined
      ? undefined
      : buildLegislatureSeating({
          legislature,
          openingAttendance: openingSitting.data.attendance,
          nextAttendance:
            nextSittingDate === null ? [] : nextSitting.data.attendance,
          persons: persons.data.persons,
        })

  return { seating, isLoadingSeating, isLoadingSeatingError }
}
