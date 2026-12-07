import { HeadingSection } from '@/components/layout/HeadingSection'
import { ChartSeatsRoom } from '@/components/seats/ChartSeatsRoom'
import type { LegislatureSeating } from '@/lib/legislatureSeating'

interface ChartSeatsProps {
  seating: LegislatureSeating
}

export function ChartSeats({ seating }: ChartSeatsProps) {
  return (
    <div className="space-y-4">
      {seating.rooms.map((room, roomIndex) => (
        <div key={roomIndex} className="space-y-2">
          {room.heading !== null && (
            <HeadingSection
              id={`room-${roomIndex}`}
              name={room.heading}
              headingClassName="font-serif text-lg lg:text-xl"
              level="h3"
            />
          )}
          <ChartSeatsRoom
            room={room}
            openingDate={seating.openingDate}
            parliamentNumber={seating.parliamentNumber}
          />
        </div>
      ))}
    </div>
  )
}
