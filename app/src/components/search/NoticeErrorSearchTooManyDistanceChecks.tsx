import { TriangleAlert } from 'lucide-react'

export function NoticeErrorSearchTooManyDistanceChecks() {
  return (
    <div
      role="alert"
      className="flex w-full flex-col items-center justify-center gap-12 py-24"
    >
      <div className="flex flex-col items-center justify-center gap-3 text-center">
        <TriangleAlert
          size={40}
          aria-hidden="true"
          className="text-destructive"
        />
        <h2 className="text-foreground text-base font-semibold">
          ASTRA_COPY_PENDING: heading, too many distance checks
        </h2>
        <p className="text-muted-foreground max-w-100 text-sm">
          ASTRA_COPY_PENDING: body, remove a connector or an alternative
        </p>
      </div>
    </div>
  )
}
