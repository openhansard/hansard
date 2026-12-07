import type { FormSearchValues } from '@/components/search/FormSearch'
import { FormSearch } from '@/components/search/FormSearch'

interface SkeletonFormSearchProps {
  defaultValues: FormSearchValues
  onSubmit: (values: FormSearchValues) => void
}

export function SkeletonFormSearch({
  defaultValues,
  onSubmit,
}: SkeletonFormSearchProps) {
  return (
    <FormSearch
      defaultValues={defaultValues}
      parliaments={[]}
      onSubmit={onSubmit}
    />
  )
}
