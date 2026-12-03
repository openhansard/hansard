import { Badge } from '@/components/ui/badge'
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
        ? 'Division'
        : formatCount(divisionCount, 'division', 'divisions')}
    </Badge>
  )
}
