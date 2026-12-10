import { TriangleAlert } from 'lucide-react'

export function NoticeErrorSearchConnectorWithoutOperand() {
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
          Rewrite the linked words
        </h2>
        <p className="text-muted-foreground max-w-100 text-sm">
          Put a word or phrase on each side of connectors like /3 or /p. To
          leave out linked words, put NOT, %, or - before the first word only.
        </p>
      </div>
    </div>
  )
}
