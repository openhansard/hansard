import { SEARCH_MIN_WILDCARD_ROOT_LETTER_COUNT } from '@/constants/search/constants'
import { TriangleAlert } from 'lucide-react'

export function NoticeErrorSearchWildcardRootTooShort() {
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
          ASTRA_COPY_PENDING: heading, a wildcard word is too short
        </h2>
        <p className="text-muted-foreground max-w-100 text-sm">
          ASTRA_COPY_PENDING: body, a wildcard word needs at least{' '}
          {SEARCH_MIN_WILDCARD_ROOT_LETTER_COUNT} letters before its first mark
        </p>
      </div>
    </div>
  )
}
