import { useGetAllOrganisations } from '@/api/organisations/getAllOrganisations'
import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { PageHeader } from '@/components/layout/PageHeader'
import { FormFilterOrganisations } from '@/components/organisations/FormFilterOrganisations'
import { ListOrganisationGroups } from '@/components/organisations/ListOrganisationGroups'
import { NoticeEmptyOrganisations } from '@/components/organisations/NoticeEmptyOrganisations'
import { NoticeErrorOrganisations } from '@/components/organisations/NoticeErrorOrganisations'
import { SkeletonOrganisations } from '@/components/organisations/SkeletonOrganisations'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { ORGANISATIONS_TITLE } from '@/constants/organisations/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { filterOrganisationGroups } from '@/lib/organisations'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'
import { useState } from 'react'
import { z } from 'zod'

const organisationsSearchSchema = z.object({
  name: z.string().optional(),
})

export const Route = createFileRoute('/organisations/')({
  validateSearch: organisationsSearchSchema,
  component: function PageOrganisations() {
    useDocumentTitle(ORGANISATIONS_TITLE)
    const { name } = Route.useSearch()
    const navigate = useNavigate()
    const organisations = useGetAllOrganisations({})
    const [typedName, setTypedName] = useState<string>(name ?? '')

    function retryOrganisations() {
      void organisations.refetch()
    }

    function changeName(nextName: string) {
      setTypedName(nextName)
      void navigate({
        to: '/organisations',
        search: (previous) => ({
          ...previous,
          name: nextName.trim() === '' ? undefined : nextName,
        }),
        replace: true,
      })
    }

    // The name field stays mounted while the list loads, so a reader who
    // starts typing before it arrives keeps the field and what they typed
    function renderList() {
      if (organisations.isLoading) return <SkeletonOrganisations />
      const groups = filterOrganisationGroups(
        organisations.data?.groups ?? [],
        typedName
      )
      return (
        <div>
          <NoticeEmptyOrganisations isShown={groups.length === 0} />
          <ListOrganisationGroups groups={groups} />
        </div>
      )
    }

    function renderBody() {
      if (
        !organisations.isLoading &&
        (organisations.isLoadingError || !organisations.data)
      ) {
        return (
          <NoticeErrorOrganisations
            onRetry={retryOrganisations}
            isRetrying={organisations.isRefetching}
          />
        )
      }
      return (
        <div className="space-y-6">
          <FormFilterOrganisations value={typedName} onChange={changeName} />
          {renderList()}
        </div>
      )
    }

    return (
      <div className="space-y-8">
        <PageHeader
          title={ORGANISATIONS_TITLE}
          description="Public bodies and other organisations named in Parliament, past and present."
          titleAction={<ButtonCopyLink path="/organisations" />}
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
                  <BreadcrumbPage>{ORGANISATIONS_TITLE}</BreadcrumbPage>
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
