import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import {
  ORGANISATIONS_FILTER_NAME,
  ORGANISATIONS_NAME_INPUT_ID,
  ORGANISATIONS_NAME_LABEL,
} from '@/constants/organisations/constants'
import type { ChangeEvent } from 'react'

interface FormFilterOrganisationsProps {
  value: string
  onChange: (value: string) => void
}

export function FormFilterOrganisations({
  value,
  onChange,
}: FormFilterOrganisationsProps) {
  function changeName(event: ChangeEvent<HTMLInputElement>) {
    onChange(event.target.value)
  }

  return (
    <div
      role="search"
      aria-label={ORGANISATIONS_FILTER_NAME}
      className="flex max-w-md flex-col gap-2"
    >
      <Label htmlFor={ORGANISATIONS_NAME_INPUT_ID}>
        {ORGANISATIONS_NAME_LABEL}
      </Label>
      <Input
        id={ORGANISATIONS_NAME_INPUT_ID}
        value={value}
        onChange={changeName}
      />
    </div>
  )
}
