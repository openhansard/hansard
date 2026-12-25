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
          Type the words in full
        </h2>
        <p className="text-muted-foreground max-w-100 text-sm">
          When you leave out words joined by a shortcut such as /3 (using NOT,
          %, or -), type each word in full without *, !, or ?.
        </p>
      </div>
    </div>
  )
}
