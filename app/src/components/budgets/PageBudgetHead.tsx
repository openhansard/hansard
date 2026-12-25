import { useGetBudgetHead } from '@/api/budgets/useGetBudgetHead'
import { BreadcrumbBudget } from '@/components/budgets/BreadcrumbBudget'
import { ListBudgetMembers } from '@/components/budgets/ListBudgetMembers'
import { ListBudgetOfficeHolders } from '@/components/budgets/ListBudgetOfficeHolders'
import { ListBudgetSubjectRaisers } from '@/components/budgets/ListBudgetSubjectRaisers'
import { ListBudgetVotes } from '@/components/budgets/ListBudgetVotes'
import { NoticeErrorBudget } from '@/components/budgets/NoticeErrorBudget'
import { NoticeNotFoundBudget } from '@/components/budgets/NoticeNotFoundBudget'
import { SkeletonBudgetHead } from '@/components/budgets/SkeletonBudgetHead'
import { TextBudgetDebateLinks } from '@/components/budgets/TextBudgetDebateLinks'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { PageHeader } from '@/components/layout/PageHeader'
import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import { SkeletonInline } from '@/components/layout/SkeletonInline'
import { TextReportProblem } from '@/components/reports/TextReportProblem'
import { Badge } from '@/components/ui/badge'
import { Skeleton } from '@/components/ui/skeleton'
import {
  BUDGET_DATE_SLOT,
  BUDGET_HEAD_DEBATED_TEMPLATE,
  BUDGET_HEAD_DEFINITION,
} from '@/constants/budgets/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import {
  formatBudgetHeadDocumentTitle,
  formatBudgetHeadPath,
  formatBudgetHeads,
  getBudgetHeadName,
  isBudgetNotFoundError,
} from '@/lib/budget'

interface PageBudgetHeadProps {
  financialYear: number
  headCode: string
}

export function PageBudgetHead({
  financialYear,
  headCode,
}: PageBudgetHeadProps) {
  const head = useGetBudgetHead({ financialYear, headCode })
  const name = head.data && getBudgetHeadName(head.data)
  const documentTitle = head.data && formatBudgetHeadDocumentTitle(head.data)
  useDocumentTitle(documentTitle)

  function retryHead() {
    void head.refetch()
  }

  if (head.isLoadingError && isBudgetNotFoundError(head.error)) {
    return <NoticeNotFoundBudget />
  }
  if (head.isLoadingError) {
    return (
      <NoticeErrorBudget onRetry={retryHead} isRetrying={head.isRefetching} />
    )
  }

  function renderDebates() {
    if (head.data === undefined) return <Skeleton className="h-5 w-64" />
    const [beforeDates, afterDates] =
      BUDGET_HEAD_DEBATED_TEMPLATE.split(BUDGET_DATE_SLOT)
    return (
      <p className="text-muted-foreground text-sm">
        {beforeDates}
        <TextBudgetDebateLinks
          debates={head.data.debates}
          rowName={`${name}, ${formatBudgetHeads([head.data.head_printed])}`}
        />
        {afterDates}
      </p>
    )
  }

  function renderHeadBadge() {
    if (head.data === undefined) {
      return <SkeletonInline className="h-5.5 w-14" />
    }
    return (
      <PopoverDefinition definition={BUDGET_HEAD_DEFINITION}>
        <Badge variant="tag-quiet" className={DEFINED_TERM_CLASS_NAME}>
          {formatBudgetHeads([head.data.head_printed])}
        </Badge>
      </PopoverDefinition>
    )
  }

  function renderHead() {
    if (head.data === undefined) {
      return <SkeletonBudgetHead financialYear={financialYear} />
    }
    return (
      <div className="space-y-8">
        <ListBudgetSubjectRaisers raisers={head.data.subject_raisers} />
        <ListBudgetMembers members={head.data.members} />
        <ListBudgetOfficeHolders officeHolders={head.data.office_holders} />
        <ListBudgetVotes votes={head.data.votes} />
      </div>
    )
  }

  return (
    <div className="space-y-8">
      <PageHeader
        title={name ?? <SkeletonInline className="h-8 w-64 align-top lg:h-9" />}
        titleAction={
          <ButtonCopyLink
            path={formatBudgetHeadPath(financialYear, headCode)}
          />
        }
        badge={renderHeadBadge()}
        breadcrumb={<BreadcrumbBudget name={name} year={financialYear} />}
        belowDescription={renderDebates()}
      />
      {renderHead()}
      <div className="border-separator border-t pt-4">
        {documentTitle !== undefined && (
          <TextReportProblem title={documentTitle} />
        )}
      </div>
    </div>
  )
}
