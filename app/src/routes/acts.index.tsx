import type { ActSummaryData } from '@/api/acts/getAllActs'
import { useGetAllActs } from '@/api/acts/getAllActs'
import { FormFilterActs } from '@/components/acts/FormFilterActs'
import { ListActs, type ActListItem } from '@/components/acts/ListActs'
import { NoticeErrorActs } from '@/components/acts/NoticeErrorActs'
import { SkeletonActs } from '@/components/acts/SkeletonActs'
import { TableActsYears } from '@/components/acts/TableActsYears'
import { PageHeader } from '@/components/layout/PageHeader'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { ACTS_INDEX_TAB_LABELS } from '@/constants/acts/constants'
import { ActsIndexTab } from '@/constants/acts/enums'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { getCodeLetters, isEveryWordMatched, splitIntoWords } from '@/lib/utils'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'
import { useState } from 'react'
import { z } from 'zod'

const actsSearchSchema = z.object({
  title: z.string().optional(),
  view: z.enum(ActsIndexTab).optional().catch(undefined),
})

function filterActs(acts: ActSummaryData[], typedText: string): ActListItem[] {
  const typedWords = splitIntoWords(typedText)
  const typedCode = typedText.trim().toLowerCase()
  const items: ActListItem[] = []
  for (const act of acts) {
    if (isEveryWordMatched(typedWords, splitIntoWords(act.title))) {
      items.push({ act, isCodeMatch: false })
    } else if (typedCode === getCodeLetters(act.sso_code)) {
      items.push({ act, isCodeMatch: true })
    }
  }
  return items
}

export const Route = createFileRoute('/acts/')({
  validateSearch: actsSearchSchema,
  component: function PageActs() {
    useDocumentTitle('Acts')
    const { title, view } = Route.useSearch()
    const activeTab = view ?? ActsIndexTab.A_TO_Z
    const navigate = useNavigate()
    const acts = useGetAllActs({})
    const [typedTitle, setTypedTitle] = useState<string>(title ?? '')

    function retryActs() {
      void acts.refetch()
    }

    function changeTitle(nextTitle: string) {
      setTypedTitle(nextTitle)
      void navigate({
        to: '/acts',
        search: (previous) => ({
          ...previous,
          title: nextTitle.trim() === '' ? undefined : nextTitle,
        }),
        replace: true,
      })
    }

    function changeTab(nextTab: string) {
      void navigate({
        to: '/acts',
        search: (previous) => ({
          ...previous,
          view:
            nextTab === ActsIndexTab.A_TO_Z
              ? undefined
              : (nextTab as ActsIndexTab),
        }),
        resetScroll: false,
      })
    }

    // The title field and tabs stay mounted while the list loads, so a reader
    // who starts typing before it arrives keeps the field and what they typed
    function renderBody() {
      if (!acts.isLoading && (acts.isLoadingError || !acts.data)) {
        return (
          <NoticeErrorActs onRetry={retryActs} isRetrying={acts.isRefetching} />
        )
      }
      const items = acts.data
        ? filterActs(acts.data.acts, typedTitle)
        : undefined
      return (
        <div className="space-y-6">
          <FormFilterActs value={typedTitle} onChange={changeTitle} />
          <Tabs value={activeTab} onValueChange={changeTab} className="gap-4">
            <TabsList
              variant="line"
              className="flex-wrap group-data-[orientation=horizontal]/tabs:h-auto"
            >
              <TabsTrigger value={ActsIndexTab.A_TO_Z}>
                {ACTS_INDEX_TAB_LABELS[ActsIndexTab.A_TO_Z]}
              </TabsTrigger>
              <TabsTrigger value={ActsIndexTab.BY_YEAR}>
                {ACTS_INDEX_TAB_LABELS[ActsIndexTab.BY_YEAR]}
              </TabsTrigger>
            </TabsList>
            <TabsContent value={ActsIndexTab.A_TO_Z}>
              {items === undefined ? (
                <SkeletonActs tab={ActsIndexTab.A_TO_Z} />
              ) : (
                <ListActs items={items} />
              )}
            </TabsContent>
            <TabsContent value={ActsIndexTab.BY_YEAR}>
              {items === undefined ? (
                <SkeletonActs tab={ActsIndexTab.BY_YEAR} />
              ) : (
                <TableActsYears items={items} />
              )}
            </TabsContent>
          </Tabs>
        </div>
      )
    }

    return (
      <div className="space-y-8">
        <PageHeader
          title="Acts"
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
                  <BreadcrumbPage>Acts</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          }
        />
        {renderBody()}
      </div>
    )
  },
})
