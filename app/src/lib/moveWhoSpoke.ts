import { setIsWhoSpokeHidden } from '@/hooks/useWhoSpoke'
import { flushSync } from 'react-dom'

// The text is narrower beside the list, so its lines wrap again. The first paragraph that starts on screen stays where it was.
function holdReadingPlace(change: () => void) {
  const held = [...document.querySelectorAll('article[id]')].find(
    (paragraph) => paragraph.getBoundingClientRect().top >= 0
  )
  const heldTop = held?.getBoundingClientRect().top ?? 0
  flushSync(change)
  if (held) window.scrollBy(0, held.getBoundingClientRect().top - heldTop)
}

// The link pressed leaves the screen, so focus goes to what took its place
function focusFirst(...selectors: string[]) {
  const element = selectors
    .flatMap((selector) => [
      ...document.querySelectorAll<HTMLElement>(selector),
    ])
    .find((candidate) => candidate.offsetParent !== null)
  element?.focus({ preventScroll: true })
}

export function hideWhoSpoke() {
  holdReadingPlace(() => setIsWhoSpokeHidden(true))
  focusFirst('[data-who-spoke-icon]', '[data-who-spoke-trigger]')
}

export function showWhoSpoke() {
  holdReadingPlace(() => setIsWhoSpokeHidden(false))
  focusFirst('[data-who-spoke-move]')
}
