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
