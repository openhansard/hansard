import { useGetAllOpeningSittings } from '@/api/sittings/getAllOpeningSittings'
import {
  buildLegislatureSeating,
  findOpeningSitting,
  type Legislature,
} from '@/lib/legislatureSeating'
import { useMemo } from 'react'

// One request holds every legislature's opening, so choosing another legislature draws at once
export function useLegislatureSeating(legislature: Legislature | undefined) {
  const openingSittings = useGetAllOpeningSittings()
  const seating = useMemo(() => {
    if (legislature === undefined || openingSittings.data === undefined) {
      return undefined
    }
    const openingSitting = findOpeningSitting(
      openingSittings.data.opening_sittings,
      legislature
    )
    return openingSitting === undefined
      ? undefined
      : buildLegislatureSeating(legislature, openingSitting)
  }, [legislature, openingSittings.data])

  function retrySeating() {
    void openingSittings.refetch()
  }

  return {
    seating,
    isLoadingSeatingError: openingSittings.isLoadingError,
    isRetryingSeating: openingSittings.isRefetching,
    retrySeating,
  }
}
