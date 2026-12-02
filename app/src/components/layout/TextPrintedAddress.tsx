export function TextPrintedAddress() {
  return (
    <p className="hidden text-sm print:block">
      {window.location.origin}
      {window.location.pathname}
    </p>
  )
}
