// On a phone, hides the column shades behind the pinned names where a row has
// gaps.
export function ChartPinnedBackdrop() {
  return (
    <div className="pointer-events-none absolute inset-0 -z-10 hidden @max-[480px]:block">
      <div className="bg-background sticky left-0 h-full w-48" />
    </div>
  )
}
