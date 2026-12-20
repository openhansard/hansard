// @vitest-environment jsdom
import { TooltipLeaveMember } from '@/components/sittings/TooltipLeaveMember'
import { TooltipProvider } from '@/components/ui/tooltip'
import { act } from 'react'
import { createRoot, type Root } from 'react-dom/client'
import { afterEach, beforeAll, describe, expect, it } from 'vitest'

const NOTE =
  'Leave granted. The record for this sitting says the member had permission to be absent on 4 November 2026.'

let container: HTMLElement
let root: Root
let rowToggleCount: number

beforeAll(() => {
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true })
  globalThis.ResizeObserver = class {
    observe() {}
    unobserve() {}
    disconnect() {}
  }
})

afterEach(() => {
  act(() => root.unmount())
  container.remove()
})

function countRowToggle() {
  rowToggleCount += 1
}

function tapSquare(leaveNoteText: string) {
  rowToggleCount = 0
  container = document.createElement('div')
  document.body.append(container)
  root = createRoot(container)
  act(() => {
    root.render(
      <TooltipProvider>
        <button type="button" onClick={countRowToggle}>
          <TooltipLeaveMember
            name="Goh Chok Tong"
            leaveNoteText={leaveNoteText}
          />
        </button>
      </TooltipProvider>
    )
  })
  act(() =>
    container
      .querySelector('button span')!
      .dispatchEvent(new MouseEvent('click', { bubbles: true }))
  )
  return document.querySelector('[data-slot="tooltip-content"]')
}

describe('TooltipLeaveMember', () => {
  it('opens the name and note on a tap without toggling the row', () => {
    const tooltip = tapSquare(NOTE)
    expect(
      [...tooltip!.querySelectorAll('p')].map((line) => line.textContent)
    ).toEqual(['Goh Chok Tong', NOTE])
    expect(rowToggleCount).toBe(0)
  })
})
