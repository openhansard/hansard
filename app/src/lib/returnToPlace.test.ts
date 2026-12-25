// @vitest-environment jsdom
import { listenForReturnToPlace } from '@/lib/returnToPlace'
import { beforeEach, describe, expect, it, vi } from 'vitest'

function goBackTo(state: unknown) {
  window.dispatchEvent(new PopStateEvent('popstate', { state }))
}

beforeEach(() => {
  window.scrollTo = vi.fn()
  vi.stubGlobal('requestAnimationFrame', (frame: () => void) => frame())
})

describe('listenForReturnToPlace', () => {
  it('scrolls back to the place a pick left', () => {
    const stopListening = listenForReturnToPlace()
    goBackTo({ whoSpokeReturnY: 500 })
    stopListening()
    expect(window.scrollTo).toHaveBeenCalledExactlyOnceWith(0, 500)
  })

  it('leaves any other entry to the router', () => {
    const stopListening = listenForReturnToPlace()
    goBackTo({ key: 'abc' })
    stopListening()
    expect(window.scrollTo).not.toHaveBeenCalled()
  })
})
