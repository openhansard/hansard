import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import { BadgeReportType } from '@/components/reports/BadgeReportType'
import {
  REPORT_TYPE_DESCRIPTIONS,
  REPORT_TYPES_LINK_LABEL,
} from '@/constants/reports/constants'
import type { ReportType } from '@/constants/reports/enums'
import { cn } from '@/lib/utils'

interface PopoverReportTypeProps {
  reportType: ReportType
  variant?: 'tag' | 'tag-quiet'
}

export function PopoverReportType({
  reportType,
  variant,
}: PopoverReportTypeProps) {
  const definition = REPORT_TYPE_DESCRIPTIONS[reportType]
  const badge = (
    <BadgeReportType
      reportType={reportType}
      variant={variant}
      className={cn(definition && DEFINED_TERM_CLASS_NAME)}
    />
  )
  return definition ? (
    <PopoverDefinition
      definition={definition}
      termsLink={{ label: REPORT_TYPES_LINK_LABEL, hash: reportType }}
    >
      {badge}
    </PopoverDefinition>
  ) : (
    badge
  )
}
