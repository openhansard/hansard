import { FormFilterSiteChanges } from '@/components/changes/FormFilterSiteChanges'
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
import { Tabs, TabsContent } from '@/components/ui/tabs'
import { SITE_CHANGES } from '@/constants/changes/constants'
import { SiteChangeTierFilterValue } from '@/constants/changes/enums'
import { CORRECTIONS_LOG_URL } from '@/constants/coverage/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { filterSiteChanges } from '@/lib/siteChanges'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'
import { z } from 'zod'

const PAGE_TITLE = "What's new"

const changesSearchSchema = z.object({
  tier: z.enum(SiteChangeTierFilterValue).optional().catch(undefined),
})

export const Route = createFileRoute('/about/changes')({
  validateSearch: changesSearchSchema,
  component: function PageChanges() {
    const { tier = SiteChangeTierFilterValue.MAJOR } = Route.useSearch()
    const navigate = useNavigate()
    useDocumentTitle(PAGE_TITLE)

    function changeTier(nextTier: string) {
      void navigate({
        to: '/about/changes',
        search: {
          tier:
            nextTier === SiteChangeTierFilterValue.MAJOR
              ? undefined
              : (nextTier as SiteChangeTierFilterValue),
        },
        replace: true,
        resetScroll: false,
      })
    }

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
          New features, improvements, and fixes to Open Hansard, newest first.
          Corrections to the text of the record and to the person credited with
          a speech are listed in the{' '}
          <LinkExternal href={CORRECTIONS_LOG_URL}>
            corrections log
          </LinkExternal>
          .
        </p>

        <Tabs value={tier} onValueChange={changeTier} className="gap-4">
          <FormFilterSiteChanges />
          <TabsContent value={tier}>
            <ol>
              {filterSiteChanges(SITE_CHANGES, tier).map((change) => (
                <RowSiteChange
                  key={change.heading}
                  change={change}
                  isTierShown={tier === SiteChangeTierFilterValue.ALL}
                />
              ))}
            </ol>
          </TabsContent>
        </Tabs>
      </div>
    )
  },
})
