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
  BUDGET_HEAD_MINISTRY_LINK_TEMPLATE,
  BUDGET_MINISTRY_SLOT,
} from '@/constants/budgets/constants'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { MINISTRY_REPORTS_SECTION_ID } from '@/constants/ministries/constants'
import { MinistryList } from '@/constants/ministries/enums'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import {
  formatBudgetHeadDocumentTitle,
  formatBudgetHeadPath,
  formatBudgetHeads,
  getBudgetHeadName,
  isBudgetNotFoundError,
} from '@/lib/budget'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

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

  // The row of a report's header, which holds its Debate overview link
  function renderDebates() {
    if (head.data === undefined) {
      return (
        <div className="flex flex-wrap gap-x-5">
          <Skeleton className="h-5 w-48" />
          <Skeleton className="h-5 w-64" />
        </div>
      )
    }
    const [beforeDates, afterDates] =
      BUDGET_HEAD_DEBATED_TEMPLATE.split(BUDGET_DATE_SLOT)
    // NOTE: API answers are cached for an hour, so just after a release one can arrive without ministries
    const ministries = head.data.ministries ?? []
    return (
      <div className="text-muted-foreground flex flex-wrap gap-x-5 text-sm">
        <p>
          {beforeDates}
          <TextBudgetDebateLinks
            debates={head.data.debates}
            rowName={`${name}, ${formatBudgetHeads([head.data.head_printed])}`}
          />
          {afterDates}
        </p>
        {ministries.map((ministry) => (
          <Link
            key={ministry.slug}
            to="/ministries/$ministrySlug"
            params={{ ministrySlug: ministry.slug }}
            search={{ list: MinistryList.BUDGET_DEBATES }}
            hash={MINISTRY_REPORTS_SECTION_ID}
            className={cn(UNDERLINED_LINK_CLASS_NAME, 'print:hidden')}
          >
            {BUDGET_HEAD_MINISTRY_LINK_TEMPLATE.replace(
              BUDGET_MINISTRY_SLOT,
              ministry.name
            )}
          </Link>
        ))}
      </div>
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
