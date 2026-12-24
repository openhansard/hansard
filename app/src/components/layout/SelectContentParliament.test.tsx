// @vitest-environment jsdom
import type { LegislativeAssemblyData } from '@/api/parliaments/getAllParliaments'
import { SelectContentParliament } from '@/components/layout/SelectContentParliament'
import { Select, SelectTrigger, SelectValue } from '@/components/ui/select'
import { FILTER_ALL } from '@/constants/constants'
import { act } from 'react'
import { createRoot, type Root } from 'react-dom/client'
import { afterEach, beforeAll, describe, expect, it } from 'vitest'

const FIRST_ASSEMBLY: LegislativeAssemblyData = {
  election_year: 1955,
  polling_day: '1955-04-02',
  first_sitting_date: '1955-04-22',
  last_sitting_date: '1959-03-26',
  sitting_count: 1,
  report_count: 1,
  text_report_count: 1,
}
const SECOND_ASSEMBLY: LegislativeAssemblyData = {
  ...FIRST_ASSEMBLY,
  election_year: 1959,
  polling_day: '1959-05-30',
  first_sitting_date: '1959-07-01',
  last_sitting_date: '1963-09-03',
}

let container: HTMLElement
let root: Root

beforeAll(() => {
  Object.assign(globalThis, { IS_REACT_ACT_ENVIRONMENT: true })
  globalThis.ResizeObserver = class {
    observe() {}
    unobserve() {}
    disconnect() {}
  }
  Element.prototype.scrollIntoView = () => {}
})

afterEach(() => {
  act(() => root.unmount())
  container.remove()
})

function getOptionLabels(
  parliamentNumbers: number[],
  legislativeAssemblies: LegislativeAssemblyData[]
): string[] {
  container = document.createElement('div')
  document.body.append(container)
  root = createRoot(container)
  act(() => {
    root.render(
      <Select open value={FILTER_ALL}>
        <SelectTrigger>
          <SelectValue />
        </SelectTrigger>
        <SelectContentParliament
          parliaments={[]}
          parliamentNumbers={parliamentNumbers}
          legislativeAssemblies={legislativeAssemblies}
        />
      </Select>
    )
  })
  return [...document.querySelectorAll('[role="option"]')].map(
    (option) => option.textContent
  )
}

describe('SelectContentParliament', () => {
  it('lists the newest first, with the Assembly and its terms last', () => {
    const options = getOptionLabels(
      [0, 1, 2, 15],
      [FIRST_ASSEMBLY, SECOND_ASSEMBLY]
    )
    expect(options).toEqual([
      'All Parliaments',
      'Parliament 15',
      'Parliament 2',
      'Parliament 1',
      'Legislative Assembly',
      'Legislative Assembly (1959 to 1963)',
      'Legislative Assembly (1955 to 1959)',
    ])
  })

  it('keeps the Assembly line above a term when no Assembly number is listed', () => {
    expect(getOptionLabels([15], [FIRST_ASSEMBLY])).toEqual([
      'All Parliaments',
      'Parliament 15',
      'Legislative Assembly',
      'Legislative Assembly (1955 to 1959)',
    ])
  })

  it('leaves the Assembly out when nothing in it is listed', () => {
    expect(getOptionLabels([15], [])).toEqual([
      'All Parliaments',
      'Parliament 15',
    ])
  })
})
