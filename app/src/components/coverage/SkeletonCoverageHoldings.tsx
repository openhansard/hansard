import { TextCoverageHoldings } from '@/components/coverage/TextCoverageHoldings'
import { SkeletonInline } from '@/components/layout/SkeletonInline'
import {
  SECTION_HEADING_CLASS_NAME,
  SECTION_HEADING_ROW_CLASS_NAME,
} from '@/constants/constants'

export function SkeletonCoverageHoldings() {
  return (
    <div className="space-y-4">
      <div className={SECTION_HEADING_ROW_CLASS_NAME}>
        <h2 className={SECTION_HEADING_CLASS_NAME}>What the archive holds</h2>
      </div>
      <TextCoverageHoldings
        reportCount={<SkeletonInline className="h-4 w-12" />}
        sittingCount={<SkeletonInline className="h-4 w-10" />}
        speechCount={<SkeletonInline className="h-4 w-16" />}
        personCount={<SkeletonInline className="h-4 w-12" />}
        linkedSpeechShare={<SkeletonInline className="h-4 w-8" />}
      />
    </div>
  )
}
