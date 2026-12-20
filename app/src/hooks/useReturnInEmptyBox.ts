import type { KeyboardEvent } from 'react'
import { useState } from 'react'

// NOTE: these sit here, not in constants/, because constants/ loads with every first visit and the first-load budget (`pnpm size`) has no room for them.
const ENTER_KEY = 'Enter'
const LIST_MOVE_KEYS = ['ArrowDown', 'ArrowUp', 'Home', 'End']

// NOTE: a list filter highlights its first row as soon as it opens, so Return in an empty search box chose a row nobody pointed at ("A Nithiah Nandan", in a phone test of 20 Dec 2026). Royce's ruling of 20 Dec 2026: Return in an empty box picks nothing, unless the arrow keys moved the highlight first.
export function useReturnInEmptyBox(typedName: string) {
  const [isRowMovedTo, setIsRowMovedTo] = useState<boolean>(false)

  function ignoreReturnInEmptyBox(event: KeyboardEvent<HTMLDivElement>) {
    if (LIST_MOVE_KEYS.includes(event.key)) {
      setIsRowMovedTo(true)
      return
    }
    if (event.key !== ENTER_KEY || typedName.trim() !== '' || isRowMovedTo) {
      return
    }
    event.preventDefault()
  }

  function forgetRowMove() {
    setIsRowMovedTo(false)
  }

  return { ignoreReturnInEmptyBox, forgetRowMove }
}
