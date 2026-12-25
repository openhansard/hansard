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
          Make this search simpler
        </h2>
        <p className="text-muted-foreground max-w-100 text-sm">
          Use smaller numbers in shortcuts such as /3, or fewer words joined by
          OR. You can also use /p to find words in the same paragraph.
        </p>
      </div>
    </div>
  )
}
