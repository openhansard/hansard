import { LinkExternal } from '@/components/layout/LinkExternal'
import { OFFICIAL_RECORD_SEARCH_URL } from '@/constants/constants'
import type { ReactNode } from 'react'

interface TextCoverageSummaryProps {
  id?: string
  firstSittingDate: ReactNode
  lastSittingDate: ReactNode
}

export function TextCoverageSummary({
  id,
  firstSittingDate,
  lastSittingDate,
}: TextCoverageSummaryProps) {
  return (
    <p id={id} className="max-w-prose">
      The archive covers debates of the Legislative Assembly and Parliament from{' '}
      {firstSittingDate} to {lastSittingDate}. It copies text from
      Parliament&apos;s{' '}
      <LinkExternal href={OFFICIAL_RECORD_SEARCH_URL}>
        Official Report
      </LinkExternal>
      , the written record Parliament publishes on its website.
    </p>
  )
}
