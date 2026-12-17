interface HeadingWhoSpokeProps {
  action: string
  onAction: () => void
}

// The list's name, with the link that moves the list
export function HeadingWhoSpoke({ action, onAction }: HeadingWhoSpokeProps) {
  return (
    <div className="flex items-baseline justify-between pl-3 text-sm">
      <span className="text-muted-foreground font-medium">Who spoke</span>
      <button
        type="button"
        data-who-spoke-move
        onClick={onAction}
        className="text-link focus-visible:outline-ring cursor-pointer text-xs outline-hidden hover:underline focus-visible:outline-1 focus-visible:outline-solid"
      >
        {action}
      </button>
    </div>
  )
}
