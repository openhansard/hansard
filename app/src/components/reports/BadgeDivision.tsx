import { Badge } from '@/components/ui/badge'
import { RECORDED_VOTE_LABEL } from '@/constants/constants'
import { formatCount } from '@/lib/utils'

interface BadgeDivisionProps {
  divisionCount: number
  className?: string
}

export function BadgeDivision({
  divisionCount,
  className,
}: BadgeDivisionProps) {
  return (
    <Badge variant="warning" className={className}>
      {divisionCount === 1
        ? RECORDED_VOTE_LABEL
        : formatCount(divisionCount, 'recorded vote', 'recorded votes')}
    </Badge>
  )
}
