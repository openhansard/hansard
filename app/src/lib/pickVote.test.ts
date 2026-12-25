// @vitest-environment jsdom
import { pickVote } from '@/lib/pickVote'
import type { ReportVote } from '@/lib/reportVotes'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'

const VOTE: ReportVote = {
  ordinal: 4,
  anchor: 'the house divided',
  questionOrdinal: 2,
  label: 'Second reading',
}
const SCREEN_HEIGHT = 664
const BAR_CLEARANCE = 96
const REPORT_PATH = '/reports/bill-1'

interface Box {
  top: number
  bottom: number
}

function place(element: Element, { top, bottom }: Box) {
  vi.spyOn(element, 'getBoundingClientRect').mockReturnValue({
    top,
    bottom,
  } as DOMRect)
}

// Lays out paragraphs 2 to 4, with the vote card under 4
function layOut(boxes: Record<number, Box>, card?: Box) {
  document.body.innerHTML = [2, 3, 4]
    .map((ordinal) => `<article id="s${ordinal}" tabindex="-1"></article>`)
    .join('')
    .concat(card === undefined ? '' : '<div><section></section></div>')
  for (const [ordinal, box] of Object.entries(boxes)) {
    const paragraph = document.getElementById(`s${ordinal}`) as HTMLElement
    paragraph.style.scrollMarginTop = `${BAR_CLEARANCE}px`
    place(paragraph, box)
  }
  if (card !== undefined) place(document.querySelector('section')!, card)
}

function getScrolledIds(): string[] {
  return vi
    .mocked(Element.prototype.scrollIntoView)
    .mock.contexts.map((element) => (element as Element).id)
}

beforeEach(() => {
  window.innerHeight = SCREEN_HEIGHT
  window.history.replaceState({ __TSR_index: 0 }, '', REPORT_PATH)
  Element.prototype.scrollIntoView = vi.fn()
  Element.prototype.getAnimations = () => []
  const computedStyle = window.getComputedStyle.bind(window)
  vi.spyOn(window, 'getComputedStyle').mockImplementation((element) => {
    const style = computedStyle(element)
    return {
      ...style,
      scrollMarginTop: (element as HTMLElement).style.scrollMarginTop,
    } as CSSStyleDeclaration
  })
})

afterEach(() => {
  vi.restoreAllMocks()
})

describe('pickVote', () => {
  it('starts at the question when the count and the top of the card fit under it', () => {
    layOut(
      {
        2: { top: 1000, bottom: 1100 },
        3: { top: 1100, bottom: 1400 },
        4: { top: 1400, bottom: 1450 },
      },
      { top: 1450, bottom: 2400 }
    )
    pickVote(VOTE, 'bill-1', `${window.location.origin}${REPORT_PATH}`)
    expect(getScrolledIds()).toEqual(['s2'])
  })

  it('starts where the whole card fits when the question is too far above', () => {
    layOut(
      {
        2: { top: 400, bottom: 500 },
        3: { top: 1200, bottom: 1400 },
        4: { top: 1400, bottom: 1450 },
      },
      { top: 1450, bottom: 1700 }
    )
    pickVote(VOTE, 'bill-1', `${window.location.origin}${REPORT_PATH}`)
    expect(getScrolledIds()).toEqual(['s3'])
  })

  it('starts at the count when nothing above it fits', () => {
    layOut(
      {
        2: { top: 0, bottom: 100 },
        3: { top: 100, bottom: 1400 },
        4: { top: 1400, bottom: 1450 },
      },
      { top: 1450, bottom: 2400 }
    )
    pickVote(VOTE, 'bill-1', `${window.location.origin}${REPORT_PATH}`)
    expect(getScrolledIds()).toEqual(['s4'])
  })

  it('starts at the question of a vote that has no card', () => {
    layOut({
      2: { top: 1000, bottom: 1100 },
      3: { top: 1100, bottom: 1400 },
      4: { top: 1400, bottom: 1450 },
    })
    pickVote(VOTE, 'bill-1', `${window.location.origin}${REPORT_PATH}`)
    expect(getScrolledIds()).toEqual(['s2'])
  })

  it('moves keyboard focus to the count and marks it', () => {
    layOut({ 4: { top: 1400, bottom: 1450 } })
    pickVote(VOTE, 'bill-1', `${window.location.origin}${REPORT_PATH}`)
    const count = document.getElementById('s4') as HTMLElement
    expect(document.activeElement).toBe(count)
    expect(count.hasAttribute('data-picked')).toBe(true)
  })

  it('writes the link to the vote as a new entry that Back leaves', () => {
    layOut({ 4: { top: 1400, bottom: 1450 } })
    const lengthBefore = window.history.length
    pickVote(VOTE, 'bill-1', `${window.location.origin}${REPORT_PATH}`)
    expect(window.history.length).toBe(lengthBefore + 1)
    expect(window.location.search).toBe('?s=4&q=the+house+divided')
  })
})
