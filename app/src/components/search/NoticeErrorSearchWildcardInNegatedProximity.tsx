import { TriangleAlert } from 'lucide-react'

export function NoticeErrorSearchWildcardInNegatedProximity() {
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
          Write out the wildcard words
        </h2>
        <p className="text-muted-foreground max-w-100 text-sm">
          Use whole words instead of wildcards in linked words with NOT, %, or
          -.
        </p>
      </div>
    </div>
  )
}
