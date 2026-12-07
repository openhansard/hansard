import { Badge } from '@/components/ui/badge'

interface BadgeSittingMemberProps {
  className?: string
}

export function BadgeSittingMember({ className }: BadgeSittingMemberProps) {
  return (
    <Badge variant="status" className={className}>
      Sitting MP
    </Badge>
  )
}
