// @vitest-environment jsdom
import { TooltipAbsentMember } from '@/components/sittings/TooltipAbsentMember'
import { TooltipProvider } from '@/components/ui/tooltip'
import { act } from 'react'
import { createRoot, type Root } from 'react-dom/client'
import { afterEach, beforeAll, describe, expect, it } from 'vitest'

const NOTE =
  'The record of this sitting prints permission to be absent on 4 November 2026.'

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

function tapSquare(leaveNoteText: string | null) {
  rowToggleCount = 0
  container = document.createElement('div')
  document.body.append(container)
  root = createRoot(container)
  act(() => {
    root.render(
      <TooltipProvider>
        <button type="button" onClick={countRowToggle}>
          <TooltipAbsentMember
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

describe('TooltipAbsentMember', () => {
  it('opens the name and note on a tap without toggling the row', () => {
    const tooltip = tapSquare(NOTE)
    expect(
      [...tooltip!.querySelectorAll('p')].map((line) => line.textContent)
    ).toEqual(['Goh Chok Tong', NOTE])
    expect(rowToggleCount).toBe(0)
  })

  it('opens the name alone when no permission is printed', () => {
    const tooltip = tapSquare(null)
    expect(tooltip!.textContent).toBe('Goh Chok Tong')
    expect(rowToggleCount).toBe(0)
  })
})
