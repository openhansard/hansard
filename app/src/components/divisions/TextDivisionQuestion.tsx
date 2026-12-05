import type { DivisionQuestionData } from '@/api/divisions/getAllDivisions'
import { cn } from '@/lib/utils'

interface TextDivisionQuestionProps {
  question: DivisionQuestionData
  className?: string
}

export function TextDivisionQuestion({
  question,
  className,
}: TextDivisionQuestionProps) {
  return (
    <div className={cn('text-sm leading-5 whitespace-pre-line', className)}>
      <p>{question.text}</p>
      {question.referred_text !== null && (
        <p className="text-muted-foreground">{question.referred_text}</p>
      )}
    </div>
  )
}
