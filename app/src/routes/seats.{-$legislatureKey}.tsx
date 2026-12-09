import { useGetAllParliaments } from '@/api/parliaments/getAllParliaments'
import { PageHeader } from '@/components/layout/PageHeader'
import { SkeletonInline } from '@/components/layout/SkeletonInline'
import { ChartSeats } from '@/components/seats/ChartSeats'
import { FormLegislatureBar } from '@/components/seats/FormLegislatureBar'
import { ListLegislatureNumbers } from '@/components/seats/ListLegislatureNumbers'
import { ListSeatsNotes } from '@/components/seats/ListSeatsNotes'
import { NoticeErrorSeats } from '@/components/seats/NoticeErrorSeats'
import { NoticeNotFoundSeats } from '@/components/seats/NoticeNotFoundSeats'
import { SkeletonLegislatureBar } from '@/components/seats/SkeletonLegislatureBar'
import { SkeletonLegislatureNumbers } from '@/components/seats/SkeletonLegislatureNumbers'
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
import { useMemo } from 'react'

export const Route = createFileRoute('/seats/{-$legislatureKey}')({
  component: function PageSeats() {
    const { legislatureKey } = Route.useParams()
    const navigate = useNavigate()
    const parliaments = useGetAllParliaments()
    const legislatures = useMemo(
      () =>
        parliaments.data === undefined
          ? []
          : listLegislatures(parliaments.data),
      [parliaments.data]
    )
    const legislaturesNewestFirst = useMemo(
      () => [...legislatures].reverse(),
      [legislatures]
    )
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
      <div className="space-y-8">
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
          hasRule={false}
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
        {legislature !== undefined ? (
          <FormLegislatureBar
            legislatureKey={legislature.key}
            legislatures={legislaturesNewestFirst}
            onSelectLegislature={selectLegislature}
          />
        ) : (
          <SkeletonLegislatureBar />
        )}
        <div className="max-w-[70ch] space-y-8">
          {legislature !== undefined ? (
            <ListLegislatureNumbers
              legislatures={legislatures}
              legislatureKey={legislature.key}
            />
          ) : (
            <SkeletonLegislatureNumbers />
          )}
          {seating !== undefined ? (
            <ChartSeats seating={seating} />
          ) : (
            <SkeletonSeats />
          )}
          {note !== undefined && <ListSeatsNotes note={note} />}
        </div>
      </div>
    )
  },
})
