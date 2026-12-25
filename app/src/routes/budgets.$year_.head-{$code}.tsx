import { NoticeNotFoundBudget } from '@/components/budgets/NoticeNotFoundBudget'
import { PageBudgetHead } from '@/components/budgets/PageBudgetHead'
import {
  formatBudgetHeadPath,
  isBudgetHeadPathInOtherCase,
  parseBudgetHeadCode,
  parseBudgetYear,
} from '@/lib/budget'
import {
  createFileRoute,
  useLocation,
  useNavigate,
} from '@tanstack/react-router'
import { useEffect } from 'react'

export const Route = createFileRoute('/budgets/$year_/head-{$code}')({
  component: function PageBudgetHeadOfYear() {
    const { year, code } = Route.useParams()
    const pathname = useLocation({ select: (location) => location.pathname })
    const navigate = useNavigate()
    const financialYear = parseBudgetYear(year)
    const headCode = parseBudgetHeadCode(code)

    // NOTE: the router matches "head-" in any case, so the whole path is compared
    useEffect(
      function redirectToLowerCaseAddress() {
        if (financialYear === undefined || headCode === undefined) return
        const headPath = formatBudgetHeadPath(financialYear, headCode)
        if (!isBudgetHeadPathInOtherCase(pathname, headPath)) return
        void navigate({
          to: '/budgets/$year/head-{$code}',
          params: { year, code: headCode },
          search: true,
          hash: true,
          replace: true,
        })
      },
      [pathname, year, financialYear, headCode, navigate]
    )

    if (financialYear === undefined || headCode === undefined) {
      return <NoticeNotFoundBudget />
    }
    return <PageBudgetHead financialYear={financialYear} headCode={headCode} />
  },
})
