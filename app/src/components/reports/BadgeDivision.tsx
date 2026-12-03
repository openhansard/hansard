import { Badge } from '@/components/ui/badge'
import { formatCount } from '@/lib/utils'

interface BadgeDivisionProps {
  divisionCount: number
}

export function BadgeDivision({ divisionCount }: BadgeDivisionProps) {
  return (
    <Badge variant="warning">
      {divisionCount === 1
        ? 'Division'
        : formatCount(divisionCount, 'division', 'divisions')}
    </Badge>
  )
}
