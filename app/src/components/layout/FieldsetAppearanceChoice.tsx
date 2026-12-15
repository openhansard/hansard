import { Label } from '@/components/ui/label'
import { RadioGroup, RadioGroupItem } from '@/components/ui/radio-group'
import { cn } from '@/lib/utils'
import { useId } from 'react'

interface ChoiceOption {
  value: string
  label: string
}

interface FieldsetAppearanceChoiceProps {
  legend: string
  value: string
  options: ChoiceOption[]
  isSegmented: boolean
  onChange: (value: string) => void
}

export function FieldsetAppearanceChoice({
  legend,
  value,
  options,
  isSegmented,
  onChange,
}: FieldsetAppearanceChoiceProps) {
  const legendId = useId()

  return (
    <div className={cn('flex flex-col', isSegmented ? 'gap-2' : 'gap-1')}>
      <span id={legendId} className="text-sm font-semibold">
        {legend}
      </span>
      <RadioGroup
        value={value}
        onValueChange={onChange}
        aria-labelledby={legendId}
        className={cn(
          'gap-0',
          isSegmented && 'border-input grid-cols-3 rounded-md border'
        )}
      >
        {options.map((option) =>
          isSegmented ? (
            <Label
              key={option.value}
              className="has-[[data-state=checked]]:bg-accent has-[[data-state=checked]]:text-accent-foreground has-focus-visible:outline-ring has-[[data-state=checked]]:inset-ring-primary-border -m-px h-11 cursor-pointer justify-center first:rounded-l-md last:rounded-r-md has-focus-visible:outline-1 has-focus-visible:-outline-offset-1 has-focus-visible:outline-solid has-[[data-state=checked]]:font-semibold has-[[data-state=checked]]:inset-ring-1"
            >
              <RadioGroupItem
                value={option.value}
                className="absolute size-0 opacity-0"
              />
              {option.label}
            </Label>
          ) : (
            <Label
              key={option.value}
              className="min-h-8 cursor-pointer font-normal"
            >
              <RadioGroupItem value={option.value} />
              {option.label}
            </Label>
          )
        )}
      </RadioGroup>
    </div>
  )
}
