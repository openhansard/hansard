import type { ActSummaryData } from '@/api/acts/getAllActs'
import { useGetAllActs } from '@/api/acts/getAllActs'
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
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { isActCodeMatch, isEveryWordMatched, splitIntoWords } from '@/lib/utils'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'
import { useState } from 'react'
import { z } from 'zod'

const actsSearchSchema = z.object({
  title: z.string().optional(),
})

function filterActs(acts: ActSummaryData[], typedText: string): ActListItem[] {
  const typedWords = splitIntoWords(typedText)
  const items: ActListItem[] = []
  for (const act of acts) {
    if (isEveryWordMatched(typedWords, splitIntoWords(act.title))) {
      items.push({ act, isCodeMatch: false })
    } else if (isActCodeMatch(typedText, act.sso_code)) {
      items.push({ act, isCodeMatch: true })
    }
  }
  return items
}

export const Route = createFileRoute('/acts/')({
  validateSearch: actsSearchSchema,
  component: function PageActs() {
    useDocumentTitle('Acts')
    const { title } = Route.useSearch()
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

    // The title field stays mounted while the list loads, so a reader who
    // starts typing before it arrives keeps the field and what they typed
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
          {items === undefined ? <SkeletonActs /> : <ListActs items={items} />}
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
