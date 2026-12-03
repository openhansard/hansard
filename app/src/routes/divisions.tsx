import { useGetAllDivisions } from '@/api/divisions/getAllDivisions'
import { ListDivisionsByParliament } from '@/components/divisions/ListDivisionsByParliament'
import { NoticeErrorDivisions } from '@/components/divisions/NoticeErrorDivisions'
import { SkeletonDivisions } from '@/components/divisions/SkeletonDivisions'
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
import { createFileRoute, Link } from '@tanstack/react-router'

export const Route = createFileRoute('/divisions')({
  component: function PageDivisions() {
    useDocumentTitle('Divisions')
    const divisions = useGetAllDivisions()

    function retryDivisions() {
      void divisions.refetch()
    }

    function renderBody() {
      if (divisions.isLoading) return <SkeletonDivisions />
      if (divisions.isLoadingError || !divisions.data) {
        return (
          <NoticeErrorDivisions
            onRetry={retryDivisions}
            isRetrying={divisions.isRefetching}
          />
        )
      }
      return <ListDivisionsByParliament divisions={divisions.data} />
    }

    return (
      <div className="space-y-8">
        <PageHeader
          title="Divisions"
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
                  <BreadcrumbPage>Divisions</BreadcrumbPage>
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
