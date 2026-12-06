import { Skeleton } from '@/components/ui/skeleton'
import { SECTION_HEADING_ROW_CLASS_NAME } from '@/constants/constants'
import { cn } from '@/lib/utils'

const PHONE_ONLY_CLASS_NAME = 'min-[32rem]:hidden'

export interface SkeletonParagraph {
  wideLineCount: number
  phoneLineCount: number
}

export function SkeletonCoverageParagraph({
  wideLineCount,
  phoneLineCount,
}: SkeletonParagraph) {
  return (
    <div className="max-w-prose">
      {Array.from({ length: phoneLineCount }, (_, index) => (
        <Skeleton
          key={index}
          className={cn(
            'h-6 w-full',
            index >= wideLineCount && PHONE_ONLY_CLASS_NAME
          )}
        />
      ))}
    </div>
  )
}

interface SkeletonCoverageSectionProps {
  paragraphs: readonly SkeletonParagraph[]
}

export function SkeletonCoverageSection({
  paragraphs,
}: SkeletonCoverageSectionProps) {
  return (
    <div className="space-y-4">
      <div className={SECTION_HEADING_ROW_CLASS_NAME}>
        <Skeleton className="h-7 w-64 lg:h-8" />
      </div>
      {paragraphs.map((paragraph, index) => (
        <SkeletonCoverageParagraph key={index} {...paragraph} />
      ))}
    </div>
  )
}
