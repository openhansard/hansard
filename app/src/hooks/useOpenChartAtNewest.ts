import { PHONE_MEDIA_QUERY } from '@/constants/constants'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import type { RefObject } from 'react'
import { useLayoutEffect, useRef } from 'react'

// On a phone the chart is wider than the screen, so it opens at its newest
// column. A linked person may have left long ago, so it opens at their last
// bar instead.
export function useOpenChartAtNewest(
  columnCount: number,
  linkedRowLabelRef?: RefObject<HTMLElement | null>
) {
  const scrollerRef = useRef<HTMLDivElement>(null)
  const { isMatching: isPhone } = useMediaQuery(PHONE_MEDIA_QUERY)

  useLayoutEffect(
    function openAtNewestOnPhone() {
      const scroller = scrollerRef.current
      if (!isPhone || scroller === null) return
      const linkedBar =
        linkedRowLabelRef?.current?.nextElementSibling?.lastElementChild
      const newestRight =
        linkedBar?.getBoundingClientRect().right ??
        scroller.getBoundingClientRect().left -
          scroller.scrollLeft +
          scroller.scrollWidth
      scroller.scrollLeft +=
        newestRight - scroller.getBoundingClientRect().right
    },
    [isPhone, columnCount, linkedRowLabelRef]
  )

  return { scrollerRef }
}
