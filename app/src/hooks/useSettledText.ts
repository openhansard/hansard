import { useEffect, useState } from 'react'

export function useSettledText(text: string, delayMs: number) {
  const [settledText, setSettledText] = useState<string>(text)

  useEffect(
    function settleTextAfterDelay() {
      const settleTimer = setTimeout(() => setSettledText(text), delayMs)
      return function cancelSettling() {
        clearTimeout(settleTimer)
      }
    },
    [text, delayMs]
  )

  return { settledText }
}
