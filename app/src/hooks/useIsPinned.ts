import { useEffect, useRef, useState } from 'react'

// The root starts 1px down, so an element stuck at the top is no longer wholly inside it
const BELOW_TOP_EDGE_MARGIN = '-1px 0px 0px 0px'

export function useIsPinned<T extends HTMLElement>() {
  const pinnableRef = useRef<T>(null)
  const [isPinned, setIsPinned] = useState<boolean>(false)

  useEffect(function observeTopEdge() {
    const element = pinnableRef.current
    if (element === null) return
    const observer = new IntersectionObserver(
      ([entry]) => {
        setIsPinned(
          entry.intersectionRatio < 1 && entry.boundingClientRect.top < 1
        )
      },
      { rootMargin: BELOW_TOP_EDGE_MARGIN, threshold: 1 }
    )
    observer.observe(element)
    return () => observer.disconnect()
  }, [])

  return { pinnableRef, isPinned }
}
