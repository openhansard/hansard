import { useRef } from 'react'

// NOTE: cmdk scrolls its highlighted row into view as the list opens, and the highlight starts on the chosen row. On the person list that row can sit a hundred rows down, out of sight of the first row that clears it (Royce's ruling of 20 Dec 2026), so the list goes back to its top. cmdk scrolls in a layout effect after the open renders, so the scroll back waits a frame.
export function useListOpenedAtTop() {
  const listRef = useRef<HTMLDivElement>(null)

  function scrollListToTop() {
    listRef.current?.scrollTo({ top: 0 })
  }

  function scrollListToTopOnOpen() {
    requestAnimationFrame(scrollListToTop)
  }

  return { listRef, scrollListToTopOnOpen }
}
