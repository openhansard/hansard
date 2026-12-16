import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import {
  NOTICE_EMPTY_ORGANISATIONS_DESCRIPTION,
  NOTICE_EMPTY_ORGANISATIONS_TITLE,
} from '@/constants/organisations/constants'
import { SearchX } from 'lucide-react'

interface NoticeEmptyOrganisationsProps {
  isShown: boolean
}

// NOTE: the status region is there before the notice, so a screen reader hears the notice arrive when the typed words stop matching.
export function NoticeEmptyOrganisations({
  isShown,
}: NoticeEmptyOrganisationsProps) {
  return (
    <div role="status">
      {isShown && (
        <NoticeEmpty
          icon={SearchX}
          title={NOTICE_EMPTY_ORGANISATIONS_TITLE}
          description={NOTICE_EMPTY_ORGANISATIONS_DESCRIPTION}
        />
      )}
    </div>
  )
}
