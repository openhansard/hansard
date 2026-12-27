import type { ReactNode } from 'react'

interface TextCoverageHoldingsProps {
  reportCount: ReactNode
  sittingCount: ReactNode
  speechCount: ReactNode
  personCount: ReactNode
}

export function TextCoverageHoldings({
  reportCount,
  sittingCount,
  speechCount,
  personCount,
}: TextCoverageHoldingsProps) {
  return (
    <p className="max-w-prose">
      The archive includes {reportCount} reports from {sittingCount} sittings,{' '}
      {speechCount} paragraphs, and {personCount} people.
    </p>
  )
}
