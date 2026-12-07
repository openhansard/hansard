import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import { PageHeader } from '@/components/layout/PageHeader'
import { SkeletonInline } from '@/components/layout/SkeletonInline'
import { ChartSeats } from '@/components/seats/ChartSeats'
import { ListSeatsNotes } from '@/components/seats/ListSeatsNotes'
import { NoticeErrorSeats } from '@/components/seats/NoticeErrorSeats'
import { NoticeNotFoundSeats } from '@/components/seats/NoticeNotFoundSeats'
import { SelectLegislature } from '@/components/seats/SelectLegislature'
import { SkeletonSeats } from '@/components/seats/SkeletonSeats'
import { TextSeatsNoteMarker } from '@/components/seats/TextSeatsNoteMarker'
import { TextSeatsOpening } from '@/components/seats/TextSeatsOpening'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { SEATS_NOTES, SEATS_TITLE } from '@/constants/seats/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import { useLegislatureSeating } from '@/hooks/useLegislatureSeating'
import { findLegislature, listLegislatures } from '@/lib/legislatureSeating'
import { createFileRoute, Link, useNavigate } from '@tanstack/react-router'

export const Route = createFileRoute('/seats/{-$legislatureKey}')({
  component: function PageSeats() {
    const { legislatureKey } = Route.useParams()
    const navigate = useNavigate()
    const parliaments = useGetAllParliaments()
    const legislatures =
      parliaments.data === undefined ? [] : listLegislatures(parliaments.data)
    const legislature = findLegislature(legislatures, legislatureKey)
    const { seating, isLoadingSeatingError, isRetryingSeating, retrySeating } =
      useLegislatureSeating(legislature)
    useDocumentTitle(legislature?.name, SEATS_TITLE)
    const note =
      legislature === undefined ? undefined : SEATS_NOTES[legislature.key]

    function retrySeats() {
      if (parliaments.isLoadingError) void parliaments.refetch()
      retrySeating()
    }

    function selectLegislature(selectedLegislatureKey: string) {
      void navigate({
        to: '/seats/{-$legislatureKey}',
        params: { legislatureKey: selectedLegislatureKey },
      })
    }

    if (parliaments.isLoadingError || isLoadingSeatingError) {
      return (
        <NoticeErrorSeats
          onRetry={retrySeats}
          isRetrying={parliaments.isRefetching || isRetryingSeating}
        />
      )
    }
    if (parliaments.data !== undefined && legislature === undefined) {
      return <NoticeNotFoundSeats />
    }

    return (
      <div className="max-w-[70ch] space-y-8">
        <PageHeader
          title={
            <>
              {SEATS_TITLE}
              {note !== undefined && <TextSeatsNoteMarker />}
            </>
          }
          description={
            seating === undefined ? (
              <SkeletonInline className="h-5 w-56" />
            ) : (
              <TextSeatsOpening seating={seating} />
            )
          }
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
                  <BreadcrumbPage>{SEATS_TITLE}</BreadcrumbPage>
                </BreadcrumbItem>
              </BreadcrumbList>
            </Breadcrumb>
          }
        />
        <div className="space-y-4">
          <SelectLegislature
            legislatureKey={legislature?.key ?? ''}
            legislatures={legislatures}
            onSelectLegislature={selectLegislature}
          />
          {seating !== undefined ? (
            <ChartSeats seating={seating} />
          ) : (
            legislature !== undefined && (
              <SkeletonSeats legislature={legislature} />
            )
          )}
        </div>
        {note !== undefined && <ListSeatsNotes note={note} />}
      </div>
    )
  },
})
