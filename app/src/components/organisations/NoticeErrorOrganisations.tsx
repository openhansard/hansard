import { NoticeError } from '@/components/layout/NoticeError'
import {
  NOTICE_ERROR_ORGANISATIONS_DESCRIPTION,
  NOTICE_ERROR_ORGANISATIONS_TITLE,
} from '@/constants/organisations/constants'

interface NoticeErrorOrganisationsProps {
  onRetry: () => void
  isRetrying: boolean
}

export function NoticeErrorOrganisations({
  onRetry,
  isRetrying,
}: NoticeErrorOrganisationsProps) {
  return (
    <NoticeError
      title={NOTICE_ERROR_ORGANISATIONS_TITLE}
      description={NOTICE_ERROR_ORGANISATIONS_DESCRIPTION}
      onRetry={onRetry}
      isRetrying={isRetrying}
    />
  )
}
