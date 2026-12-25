import type { BudgetHeadSpeakerData } from '@/api/budgets/getBudgetHead'
import { ENTITY_LINK_CLASS_NAME } from '@/constants/constants'
import { buildPersonSlug } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface TextBudgetSpeakerNameProps {
  speaker: BudgetHeadSpeakerData
}

export function TextBudgetSpeakerName({ speaker }: TextBudgetSpeakerNameProps) {
  if (speaker.person_id === null) return speaker.name
  return (
    <Link
      to="/people/$personSlug"
      params={{
        personSlug: buildPersonSlug(speaker.person_id, speaker.person_slug),
      }}
      className={ENTITY_LINK_CLASS_NAME}
    >
      {speaker.name}
    </Link>
  )
}
