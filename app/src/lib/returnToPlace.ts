import { RETURN_SCROLL_STATE_KEY } from '@/constants/reports/constants'

// The router reads nothing new on Back, so the place is restored here, after its own scroll
function returnToPlace(event: PopStateEvent) {
  const scrollY = event.state?.[RETURN_SCROLL_STATE_KEY]
  if (typeof scrollY !== 'number') return
  requestAnimationFrame(() => window.scrollTo(0, scrollY))
}

// NOTE: for the whole report page, because a report with no Who spoke list has votes to pick too
export function listenForReturnToPlace(): () => void {
  window.addEventListener('popstate', returnToPlace)
  return () => window.removeEventListener('popstate', returnToPlace)
}
