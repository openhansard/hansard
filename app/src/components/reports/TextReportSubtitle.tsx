export function TextReportSubtitle({ subtitle }: { subtitle: string }) {
  if (subtitle === '') return null
  return <span className="text-muted-foreground">{subtitle}</span>
}
