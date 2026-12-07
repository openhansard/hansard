import type { ReactNode } from 'react'

interface TextCoverageHoldingsProps {
  reportCount: ReactNode
  sittingCount: ReactNode
  speechCount: ReactNode
  personCount: ReactNode
  linkedSpeechShare: ReactNode
}

export function TextCoverageHoldings({
  reportCount,
  sittingCount,
  speechCount,
  personCount,
  linkedSpeechShare,
}: TextCoverageHoldingsProps) {
  return (
    <p className="max-w-prose">
      The archive includes {reportCount} reports from {sittingCount} sittings,{' '}
      {speechCount} paragraphs, and {personCount} people. It credits about{' '}
      {linkedSpeechShare} of these paragraphs to a named person.
    </p>
  )
}
