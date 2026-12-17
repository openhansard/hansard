import { WHO_SPOKE_RETURN_STATE_KEY } from '@/constants/reports/constants'

export function replaceAddressWithLink(link: string): void {
  const { pathname, search, hash } = new URL(link)
  const linkAddress = `${pathname}${search}${hash}`
  const { location, history } = window
  const currentAddress = `${location.pathname}${location.search}${location.hash}`
  if (currentAddress === linkAddress) return
  // The router wraps history.replaceState and reloads the page when it hears
  // of a change, so this calls the browser's own method. Keeping history.state
  // keeps the router's entry key, which scroll restoration reads.
  try {
    History.prototype.replaceState.call(history, history.state, '', linkAddress)
  } catch {
    /* Safari throws when the address is replaced too often: keep the last one */
  }
}

// Adds a history entry for `link`, so Back returns to where the reader was. The entry left behind goes back to `returnAddress`, the address the router loaded, so Back changes nothing the router reads.
export function pushAddressWithReturn(
  link: string,
  returnAddress: string
): void {
  const { pathname, search, hash } = new URL(link)
  const { history } = window
  const entryKey = crypto.randomUUID()
  try {
    History.prototype.replaceState.call(
      history,
      { ...history.state, [WHO_SPOKE_RETURN_STATE_KEY]: window.scrollY },
      '',
      returnAddress
    )
    History.prototype.pushState.call(
      history,
      {
        ...history.state,
        [WHO_SPOKE_RETURN_STATE_KEY]: undefined,
        key: entryKey,
        __TSR_key: entryKey,
        __TSR_index: (history.state?.__TSR_index ?? 0) + 1,
      },
      '',
      `${pathname}${search}${hash}`
    )
  } catch {
    /* Safari throws when the address changes too often: keep the last one */
  }
}
