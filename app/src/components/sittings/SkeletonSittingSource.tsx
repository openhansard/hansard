import { SkeletonInline } from '@/components/layout/SkeletonInline'
import {
  CONTACT_EMAIL,
  SOURCE_NAME,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { formatSittingDate } from '@/lib/format'

interface SkeletonSittingSourceProps {
  sittingDate: string | undefined
}

export function SkeletonSittingSource({
  sittingDate,
}: SkeletonSittingSourceProps) {
  return (
    <div className="border-separator space-y-1 border-t pt-4">
      <p className="print-source text-muted-foreground text-sm">
        Source: {SOURCE_NAME},{' '}
        {sittingDate === undefined ? (
          <SkeletonInline className="h-3.5 w-28" />
        ) : (
          formatSittingDate(sittingDate)
        )}
      </p>
      {CONTACT_EMAIL && (
        <p className="text-sm print:hidden">
          <span className={UNDERLINED_LINK_CLASS_NAME}>Report an error</span>
        </p>
      )}
    </div>
  )
}
