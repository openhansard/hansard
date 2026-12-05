import { SkeletonCoverageParagraph } from '@/components/coverage/SkeletonCoverageSection'

const SUMMARY_WIDE_LINE_COUNT = 2
const SUMMARY_PHONE_LINE_COUNT = 5

export function SkeletonCoverageSummary() {
  return (
    <SkeletonCoverageParagraph
      wideLineCount={SUMMARY_WIDE_LINE_COUNT}
      phoneLineCount={SUMMARY_PHONE_LINE_COUNT}
    />
  )
}
