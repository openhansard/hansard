import { Skeleton } from '@/components/ui/skeleton'
import { SECTION_HEADING_ROW_CLASS_NAME } from '@/constants/constants'
import { cn } from '@/lib/utils'

const SUBHEADING_ROW_CLASS_NAME = 'pt-4'
const FOLD_CLASS_NAME = 'border-separator border-t pt-3'
const PHONE_ONLY_CLASS_NAME = 'min-[32rem]:hidden'
const WIDE_ONLY_CLASS_NAME = 'hidden min-[32rem]:block'
const YEARS_COLUMN_COUNT = 5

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
  tableRowCount: number
  yearsRowCount: number
  paragraphs: readonly SkeletonParagraph[]
}

export function SkeletonCoverageSection({
  tableRowCount,
  yearsRowCount,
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
      {tableRowCount > 0 && (
        <div className="max-w-xl">
          <div className="bg-muted border-separator flex h-10 items-center justify-between border-b px-2">
            <Skeleton className="h-4 w-20" />
            <Skeleton className="h-4 w-12" />
          </div>
          {Array.from({ length: tableRowCount }, (_, index) => (
            <div
              key={index}
              className="border-separator flex h-12 items-center justify-between border-b last:border-b-0"
            >
              <Skeleton className="h-4 w-40" />
              <Skeleton className="h-4 w-16" />
            </div>
          ))}
        </div>
      )}
      {yearsRowCount > 0 && (
        <div>
          <div className={cn(FOLD_CLASS_NAME, PHONE_ONLY_CLASS_NAME)}>
            <Skeleton className="h-5 w-32" />
          </div>
          <div className={cn(WIDE_ONLY_CLASS_NAME, 'space-y-4')}>
            <div className={SUBHEADING_ROW_CLASS_NAME}>
              <Skeleton className="h-6 w-24" />
            </div>
            <div>
              <div className="bg-muted border-separator flex h-10 items-center justify-between border-b px-2">
                {Array.from({ length: YEARS_COLUMN_COUNT }, (_, index) => (
                  <Skeleton key={index} className="h-4 w-12" />
                ))}
              </div>
              {Array.from({ length: yearsRowCount }, (_, index) => (
                <div
                  key={index}
                  className="border-separator flex h-12 items-center justify-between border-b px-2 last:border-b-0"
                >
                  {Array.from(
                    { length: YEARS_COLUMN_COUNT },
                    (_, columnIndex) => (
                      <Skeleton key={columnIndex} className="h-4 w-12" />
                    )
                  )}
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  )
}
