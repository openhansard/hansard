export function TextPrintedAddress() {
  return (
    <p className="hidden text-sm print:mt-8 print:block">
      {window.location.origin}
      {window.location.pathname}
    </p>
  )
}
