import { useGetAllPersons } from '@/api/people/getAllPersons'
import { useGetAllSittings } from '@/api/sittings/getAllSittings'
import { useGetSitting } from '@/api/sittings/getSitting'
import {
  buildLegislatureSeating,
  findNextSittingDate,
  type Legislature,
} from '@/lib/legislatureSeating'

export function useLegislatureSeating(legislature: Legislature | undefined) {
  const sittings = useGetAllSittings(
    legislature === undefined
      ? undefined
      : legislature.assemblyElectionYear === null
        ? { parliament_number: legislature.parliamentNumber }
        : { assembly_election_year: legislature.assemblyElectionYear }
  )
  const openingSitting = useGetSitting(
    legislature === undefined
      ? undefined
      : { sitting_date: legislature.openingDate }
  )
  const nextSittingDate =
    legislature === undefined || sittings.data === undefined
      ? null
      : findNextSittingDate(sittings.data.sittings, legislature.openingDate)
  // Until the next date is known this asks for the opening sitting again, which the cache already holds, so it sends no second request
  const nextSitting = useGetSitting(
    legislature === undefined
      ? undefined
      : { sitting_date: nextSittingDate ?? legislature.openingDate }
  )
  const persons = useGetAllPersons(
    legislature === undefined
      ? undefined
      : { parliament_number: legislature.parliamentNumber }
  )
  const isLoadingSeatingError =
    sittings.isLoadingError ||
    openingSitting.isLoadingError ||
    nextSitting.isLoadingError ||
    persons.isLoadingError
  const isRetryingSeating =
    sittings.isRefetching ||
    openingSitting.isRefetching ||
    nextSitting.isRefetching ||
    persons.isRefetching
  const seating =
    legislature === undefined ||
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

  function retrySeating() {
    if (sittings.isLoadingError) void sittings.refetch()
    if (openingSitting.isLoadingError) void openingSitting.refetch()
    if (nextSitting.isLoadingError) void nextSitting.refetch()
    if (persons.isLoadingError) void persons.refetch()
  }

  return {
    seating,
    isLoadingSeatingError,
    isRetryingSeating,
    retrySeating,
  }
}
