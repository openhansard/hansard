import { useGetCoverage } from '@/api/coverage/getCoverage'
import { NoticeErrorCoverage } from '@/components/coverage/NoticeErrorCoverage'
import { SkeletonCoverageSummary } from '@/components/coverage/SkeletonCoverageSummary'
import { PageHeader } from '@/components/layout/PageHeader'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import {
  CONTACT_EMAIL,
  LINK_CLASS_NAME,
  OFFICIAL_RECORD_SEARCH_URL,
  UNDERLINED_LINK_CLASS_NAME,
} from '@/constants/constants'
import { COVERAGE_SUMMARY_GRID_CLASS_NAME } from '@/constants/coverage/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { getCoverageSummaryParagraphs } from '@/lib/coverageSummary'
import { cn } from '@/lib/utils'
import { createFileRoute, Link } from '@tanstack/react-router'
import { ArrowUpRight } from 'lucide-react'

const LIST_LINK_CLASS_NAME = cn(
  LINK_CLASS_NAME,
  'inline-block py-1 any-pointer-coarse:py-2'
)

const LINK_GROUP_HEADING_CLASS_NAME =
  'text-foreground mb-1 text-sm font-semibold'

export const Route = createFileRoute('/about/coverage/')({
  component: function PageCoverage() {
    useDocumentTitle('Coverage')
    const coverage = useGetCoverage()

    function retryCoverage() {
      void coverage.refetch()
    }

    function renderSummary() {
      if (coverage.isLoading) return <SkeletonCoverageSummary />
      if (coverage.isLoadingError || !coverage.data) {
        return (
          <NoticeErrorCoverage
            onRetry={retryCoverage}
            isRetrying={coverage.isRefetching}
          />
        )
      }

      const coverageData = coverage.data
      if (
        coverageData.first_sitting_date === null ||
        coverageData.last_sitting_date === null
      )
        return null

      const paragraphs = getCoverageSummaryParagraphs({
        firstSittingDate: coverageData.first_sitting_date,
        lastSittingDate: coverageData.last_sitting_date,
        reportCount: coverageData.report_count,
        sittingCount: coverageData.sitting_count,
        paragraphCount: coverageData.speech_count,
        personCount: coverageData.person_count,
      })

      return (
        <div id="about-the-text" className={COVERAGE_SUMMARY_GRID_CLASS_NAME}>
          {paragraphs.map((paragraph) => (
            <p
              key={paragraph.language}
              lang={paragraph.language}
              className="min-w-0"
            >
              {paragraph.text}
            </p>
          ))}
        </div>
      )
    }

    return (
      <div className="space-y-8">
        <PageHeader
          title="What the archive covers"
          breadcrumb={
            <Breadcrumb>
              <BreadcrumbList>
                <BreadcrumbItem>
                  <BreadcrumbLink asChild>
                    <Link to="/">Home</Link>
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator />
                <BreadcrumbItem>
                  <BreadcrumbLink asChild>
                    <Link to="/about">About</Link>
                  </BreadcrumbLink>
                </BreadcrumbItem>
                <BreadcrumbSeparator />
                <BreadcrumbItem>
                  <BreadcrumbPage>Coverage</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          }
        />

        {renderSummary()}

        <div className="grid gap-6 lg:grid-cols-2 lg:gap-12">
          <section aria-labelledby="archive-links-heading">
            <h2
              id="archive-links-heading"
              className={LINK_GROUP_HEADING_CLASS_NAME}
            >
              The archive
            </h2>
            <ul>
              <li>
                <Link
                  to="/about/coverage/methods"
                  className={LIST_LINK_CLASS_NAME}
                >
                  Methods
                </Link>
              </li>
            </ul>
          </section>
          <section aria-labelledby="parliament-links-heading">
            <h2
              id="parliament-links-heading"
              className={LINK_GROUP_HEADING_CLASS_NAME}
            >
              Parliament
            </h2>
            <ul>
              <li>
                <a
                  href={OFFICIAL_RECORD_SEARCH_URL}
                  className={LIST_LINK_CLASS_NAME}
                  target="_blank"
                  rel="noreferrer"
                >
                  Official Report
                  <ArrowUpRight
                    aria-hidden
                    className="text-muted-foreground ml-1 inline size-3 align-[-1px]"
                  />
                  <span className="sr-only"> (opens in a new tab)</span>
                </a>
              </li>
            </ul>
          </section>
        </div>

        <div className="border-separator text-muted-foreground space-y-2 border-t pt-6 text-sm">
          {CONTACT_EMAIL && (
            <p>
              To report an error, email{' '}
              <a
                href={`mailto:${CONTACT_EMAIL}`}
                className={UNDERLINED_LINK_CLASS_NAME}
              >
                {CONTACT_EMAIL}
              </a>
              .
            </p>
          )}
          <p>
            <Link to="/support" className={UNDERLINED_LINK_CLASS_NAME}>
              Support the site
            </Link>
          </p>
        </div>
      </div>
    )
  },
})
