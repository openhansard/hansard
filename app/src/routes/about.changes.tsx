import { RowSiteChange } from '@/components/changes/RowSiteChange'
import { LinkExternal } from '@/components/layout/LinkExternal'
import { PageHeader } from '@/components/layout/PageHeader'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { SITE_CHANGES } from '@/constants/changes/constants'
import { CORRECTIONS_LOG_URL } from '@/constants/coverage/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { createFileRoute, Link } from '@tanstack/react-router'

const PAGE_TITLE = "What's new"

export const Route = createFileRoute('/about/changes')({
  component: function PageChanges() {
    useDocumentTitle(PAGE_TITLE)

    return (
      <div className="space-y-8">
        <PageHeader
          title={PAGE_TITLE}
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
                  <BreadcrumbPage>{PAGE_TITLE}</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          }
        />

        <p className="max-w-prose">
          New features and improvements to Open Hansard, newest first.
          Corrections to the text of the record and to the person credited with
          a speech are listed in the{' '}
          <LinkExternal href={CORRECTIONS_LOG_URL}>
            corrections log
          </LinkExternal>
          .
        </p>

        <ol>
          {SITE_CHANGES.map((change) => (
            <RowSiteChange key={change.heading} change={change} />
          ))}
        </ol>
      </div>
    )
  },
})
