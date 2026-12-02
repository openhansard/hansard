import type { OfficeChartLabelFit } from '@/lib/officeChart'
import { fitOfficeChartLabels } from '@/lib/officeChart'
import { useLayoutEffect, useRef, useState } from 'react'

function getTextMeasurer(element: HTMLElement): (text: string) => number {
  const context = document.createElement('canvas').getContext('2d')
  const style = getComputedStyle(element)
  if (context) {
    context.font = `${style.fontWeight} ${style.fontSize} ${style.fontFamily}`
  }
  return (text) => context?.measureText(text).width ?? 0
}

export function useFitChartAxisLabels(labels: string[]) {
  const trackRef = useRef<HTMLDivElement>(null)
  const [fits, setFits] = useState<OfficeChartLabelFit[] | undefined>(undefined)
  const [trackWidth, setTrackWidth] = useState<number>(0)

  useLayoutEffect(
    function fitAxisLabels() {
      const track = trackRef.current
      if (!track) return

      function fitLabels() {
        if (!track) return
        setTrackWidth(track.clientWidth)
        const measureLabel = getTextMeasurer(track)
        setFits(
          fitOfficeChartLabels(labels.map(measureLabel), track.clientWidth)
        )
      }

      fitLabels()
      void document.fonts.ready.then(fitLabels)
      const resizeObserver = new ResizeObserver(fitLabels)
      resizeObserver.observe(track)
      return () => resizeObserver.disconnect()
    },
    [labels]
  )

  return { trackRef, fits, trackWidth }
}
