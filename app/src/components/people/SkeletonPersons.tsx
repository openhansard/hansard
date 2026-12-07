import { SkeletonInline } from '@/components/layout/SkeletonInline'
import type { FormFilterPersonsValues } from '@/components/people/FormFilterPersons'
import { FormFilterPersons } from '@/components/people/FormFilterPersons'
import { Skeleton } from '@/components/ui/skeleton'

const LETTER_GROUP_COUNT = 2

const PERSON_ROW_COUNT = 4

interface SkeletonPersonsProps {
  values: FormFilterPersonsValues
  onChange: (values: FormFilterPersonsValues) => void
}

export function SkeletonPersons({ values, onChange }: SkeletonPersonsProps) {
  return (
    <div className="space-y-6">
      <FormFilterPersons
        values={values}
        parliaments={[]}
        parliamentNumbers={[]}
        parties={[]}
        onChange={onChange}
      />
      <div className="space-y-2">
        <div className="space-y-8">
          {Array.from({ length: LETTER_GROUP_COUNT }, (_, groupIndex) => (
            <div key={groupIndex} className="space-y-2">
              <div className="border-separator border-b pb-1">
                <Skeleton className="h-7 w-8 lg:h-8" />
              </div>
              <ol>
                {Array.from({ length: PERSON_ROW_COUNT }, (_, index) => (
                  <li
                    key={index}
                    className="border-separator space-y-1 border-b py-2 last:border-b-0"
                  >
                    <Skeleton className="h-6 w-48" />
                    <Skeleton className="h-5 w-full max-w-md" />
                  </li>
                ))}
              </ol>
            </div>
          ))}
        </div>
        <p className="text-muted-foreground text-sm">
          <SkeletonInline className="h-3.5 w-10" /> people
        </p>
      </div>
    </div>
  )
}
