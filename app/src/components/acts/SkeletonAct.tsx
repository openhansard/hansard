import { BreadcrumbAct } from '@/components/acts/BreadcrumbAct'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { SkeletonPageHeader } from '@/components/layout/SkeletonPageHeader'
import { Skeleton } from '@/components/ui/skeleton'
import { ACT_SOURCE_LINK_LABEL } from '@/constants/acts/constants'
import {
  CONTACT_EMAIL,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'

const EVENT_ROW_COUNT = 8

// More than half of Act titles take two lines on a phone, by the live list of 7 Dec 2026
const ACT_PHONE_TITLE_LINE_COUNT = 2

interface SkeletonActProps {
  ssoCode: string
}

export function SkeletonAct({ ssoCode }: SkeletonActProps) {
  return (
    <div className="space-y-8">
      <SkeletonPageHeader
        phoneTitleLineCount={ACT_PHONE_TITLE_LINE_COUNT}
        titleAction={
          <ButtonCopyLink path={`/acts/${encodeURIComponent(ssoCode)}`} />
        }
        descriptionLineCount={0}
        breadcrumb={<BreadcrumbAct name={<Skeleton className="h-4 w-40" />} />}
        belowDescription={
          <p className="print-source text-muted-foreground text-sm">
            Source:{' '}
            <span className={UNDERLINED_LINK_CLASS_NAME}>
              {ACT_SOURCE_LINK_LABEL}
            </span>
          </p>
        }
      />
      <div className="space-y-4">
        <div className="flex flex-wrap items-center justify-end gap-x-4 gap-y-2">
          <Skeleton className="mr-auto h-4 w-56 max-w-full" />
          <Skeleton className="h-8 w-56" />
        </div>
        <ol>
          {Array.from({ length: EVENT_ROW_COUNT }, (_, index) => (
            <li key={index} className="py-2 pl-8">
              <Skeleton className="h-6 w-full max-w-xl" />
            </li>
          ))}
        </ol>
      </div>
      <div className="border-separator border-t pt-4">
        {CONTACT_EMAIL && (
          <p className="text-sm print:hidden">
            <span className={UNDERLINED_LINK_CLASS_NAME}>Report an error</span>
          </p>
        )}
      </div>
    </div>
  )
}
