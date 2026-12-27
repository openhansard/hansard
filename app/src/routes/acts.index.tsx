import type { ActSummaryData } from '@/api/acts/getAllActs'
import { useGetAllActs } from '@/api/acts/getAllActs'
import { FormFilterActStatus } from '@/components/acts/FormFilterActStatus'
import { FormFilterActs } from '@/components/acts/FormFilterActs'
import { ListActs, type ActListItem } from '@/components/acts/ListActs'
import { NoticeErrorActs } from '@/components/acts/NoticeErrorActs'
import { SkeletonActs } from '@/components/acts/SkeletonActs'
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
import { REPEALED_ACTS_NOTE } from '@/constants/acts/constants'
import { ActStatus } from '@/constants/acts/enums'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { isActCodeMatch, isEveryWordMatched, splitIntoWords } from '@/lib/utils'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'
import { useState } from 'react'
import { z } from 'zod'

const actsSearchSchema = z.object({
  title: z.string().optional(),
  status: z.enum(ActStatus).optional().catch(undefined),
})

function getActStatus(act: ActSummaryData): ActStatus {
  return act.repeal_status === null ? ActStatus.CURRENT : ActStatus.REPEALED
}

// NOTE: two Acts can share a title, such as the two old Accountants Acts, so those rows also show their codes.
function getSharedTitles(acts: ActSummaryData[]): Set<string> {
  const seenTitles = new Set<string>()
  const sharedTitles = new Set<string>()
  for (const act of acts) {
    if (seenTitles.has(act.title)) sharedTitles.add(act.title)
    seenTitles.add(act.title)
  }
  return sharedTitles
}

function filterActs(acts: ActSummaryData[], typedText: string): ActListItem[] {
  const typedWords = splitIntoWords(typedText)
  const sharedTitles = getSharedTitles(acts)
  const items: ActListItem[] = []
  for (const act of acts) {
    const isTitleShared = sharedTitles.has(act.title)
    if (isEveryWordMatched(typedWords, splitIntoWords(act.title))) {
      items.push({ act, isCodeMatch: false, isTitleShared })
    } else if (isActCodeMatch(typedText, act.sso_code)) {
      items.push({ act, isCodeMatch: true, isTitleShared })
    }
  }
  return items
}

function countActsByStatus(items: ActListItem[]): Record<ActStatus, number> {
  const counts = { [ActStatus.CURRENT]: 0, [ActStatus.REPEALED]: 0 }
  for (const { act } of items) counts[getActStatus(act)] += 1
  return counts
}

export const Route = createFileRoute('/acts/')({
  validateSearch: actsSearchSchema,
  component: function PageActs() {
    useDocumentTitle('Acts')
    const { title, status } = Route.useSearch()
    const activeTab = status ?? ActStatus.CURRENT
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
          status:
            nextTab === ActStatus.CURRENT ? undefined : (nextTab as ActStatus),
        }),
        replace: true,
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
      const counts = items && countActsByStatus(items)
      const tabItems = items?.filter(
        ({ act }) => getActStatus(act) === activeTab
      )
      return (
        <div className="space-y-6">
          <FormFilterActs value={typedTitle} onChange={changeTitle} />
          <Tabs value={activeTab} onValueChange={changeTab} className="gap-4">
            <FormFilterActStatus counts={counts} />
            <TabsContent value={activeTab}>
              {tabItems === undefined ? (
                <SkeletonActs />
              ) : (
                <ListActs
                  items={tabItems}
                  typedTitle={typedTitle}
                  repealedCount={
                    activeTab === ActStatus.CURRENT
                      ? counts?.[ActStatus.REPEALED]
                      : undefined
                  }
                  note={
                    activeTab === ActStatus.REPEALED
                      ? REPEALED_ACTS_NOTE
                      : undefined
                  }
                />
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
          description="Singapore laws and their parliamentary record."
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
