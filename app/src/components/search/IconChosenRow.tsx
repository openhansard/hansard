import { Check } from 'lucide-react'

export function IconChosenRow() {
  return (
    <span className="absolute top-1/2 right-2 flex size-3.5 -translate-y-1/2 items-center justify-center">
      <Check aria-hidden="true" className="size-4" />
    </span>
  )
}
