import { useSyncExternalStore } from 'react'

function subscribeToVisualViewport(onChange: () => void) {
  window.visualViewport?.addEventListener('resize', onChange)
  window.visualViewport?.addEventListener('scroll', onChange)
  return function unsubscribeFromVisualViewport() {
    window.visualViewport?.removeEventListener('resize', onChange)
    window.visualViewport?.removeEventListener('scroll', onChange)
  }
}

function getVisualViewportTop() {
  return window.visualViewport?.offsetTop ?? 0
}

function getVisualViewportHeight() {
  return window.visualViewport?.height ?? window.innerHeight
}

export function useVisualViewport() {
  const top = useSyncExternalStore(
    subscribeToVisualViewport,
    getVisualViewportTop
  )
  const height = useSyncExternalStore(
    subscribeToVisualViewport,
    getVisualViewportHeight
  )

  return { top, height }
}
