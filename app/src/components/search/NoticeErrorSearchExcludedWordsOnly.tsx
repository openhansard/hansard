import { TriangleAlert } from 'lucide-react'

export function NoticeErrorSearchExcludedWordsOnly() {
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
          Add a word to search for
        </h2>
        <p className="text-muted-foreground max-w-100 text-sm">
          A minus sign, NOT, or % leaves out a word. On Paragraph matches, you
          can choose a person or constituency filter instead of adding a word.
        </p>
      </div>
    </div>
  )
}
