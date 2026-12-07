import { buildChamberPlan, ChamberSide } from '@/lib/chamberPlan'
import { describe, expect, it } from 'vitest'

function plan(sittingDate: string, squareSize = 8, isPlainRoom = false) {
  return buildChamberPlan({ sittingDate, squareSize, isPlainRoom })
}

describe('buildChamberPlan', () => {
  it('draws the old chamber up to 6 September 1999 and the new one after', () => {
    expect(plan('1999-09-06').isOldChamber).toBe(true)
    expect(plan('1999-10-04').isOldChamber).toBe(false)
  })

  it('keeps every seat of the room, whatever the size of the House', () => {
    expect(plan('1955-04-22').seats).toHaveLength(82)
    expect(plan('1989-01-09').seats).toHaveLength(94)
    expect(plan('2026-11-04').seats).toHaveLength(112)
  })

  it('gives every seat its own place, clear of the chair', () => {
    for (const date of ['1965-12-08', '1997-05-26', '2025-09-05']) {
      const { seats, speakerChair } = plan(date)
      const places = new Set(
        [...seats, speakerChair].map((seat) => `${seat?.x},${seat?.y}`)
      )
      expect(places.size).toBe(seats.length + 1)
    }
  })

  it('fills the front benches first, from the middle outward on both banks', () => {
    const { seats } = plan('2026-11-04')
    const middleSeats = seats.slice(0, 4)
    expect(new Set(middleSeats.map((seat) => seat.x)).size).toBe(2)
    expect(new Set(middleSeats.map((seat) => seat.y)).size).toBe(2)
    expect(seats.slice(0, 36).every((seat) => seat.bench === 0)).toBe(true)
    expect(seats.slice(36).every((seat) => seat.bench > 0)).toBe(true)
  })

  it('puts the Speaker left on the upper bank and right on the lower', () => {
    const { seats } = plan('2026-11-04')
    const leftY = Math.max(
      ...seats
        .filter((seat) => seat.side === ChamberSide.LEFT)
        .map((seat) => seat.y)
    )
    const rightY = Math.min(
      ...seats
        .filter((seat) => seat.side === ChamberSide.RIGHT)
        .map((seat) => seat.y)
    )
    expect(leftY).toBeLessThan(rightY)
  })

  it('scales every length with the square', () => {
    const small = plan('1997-05-26', 8)
    const large = plan('1997-05-26', 16)
    expect(large.width).toBe(small.width * 2)
    expect(large.height).toBe(small.height * 2)
    expect(large.seats.map((seat) => seat.x)).toEqual(
      small.seats.map((seat) => seat.x * 2)
    )
    expect(large.table).toEqual({
      x: small.table.x * 2,
      y: small.table.y * 2,
      width: small.table.width * 2,
      height: small.table.height * 2,
    })
  })

  it('sets the chair on the Table axis at the Speaker end of the floor', () => {
    for (const date of ['1965-12-08', '1997-05-26', '2025-09-05']) {
      const { speakerChair, table, floor, seats } = plan(date)
      expect(speakerChair).not.toBeNull()
      expect(speakerChair!.x).toBe(floor.x)
      expect(speakerChair!.y + 4).toBe(table.y + table.height / 2)
      expect(Math.min(...seats.map((seat) => seat.x))).toBeGreaterThan(
        speakerChair!.x + 8
      )
    }
  })

  it('lays the Mace on the Table from 10 September 1958', () => {
    expect(plan('1958-08-27').mace).toBeNull()
    expect(plan('1958-09-10').mace).not.toBeNull()
    expect(plan('2026-11-04').maceStands).toHaveLength(2)
  })

  it('stands the 1988 Table in the old chamber until 18 August 1999', () => {
    const original = plan('1985-03-20').table
    const rebuilt = plan('1999-08-18').table
    const lastSitting = plan('1999-09-06')
    expect(rebuilt.width).toBeGreaterThan(original.width)
    expect(lastSitting.table).toEqual(original)
    expect(plan('1985-03-20').lecterns).toHaveLength(2)
    expect(lastSitting.lecterns).toHaveLength(4)
  })

  it('puts rostrums on the benches from the 1988 rebuild', () => {
    expect(plan('1985-03-20').rostrums).toHaveLength(0)
    expect(plan('1999-08-18').rostrums).toHaveLength(3)
    expect(plan('2026-11-04').rostrums).toHaveLength(10)
  })

  it('draws a room other than the chamber as the old benches with a plain Table', () => {
    const plainRoom = plan('2020-08-24', 8, true)
    expect(plainRoom.isOldChamber).toBe(true)
    expect(plainRoom.seats).toHaveLength(94)
    expect(plainRoom.speakerChair).toBeNull()
    expect(plainRoom.mace).toBeNull()
    expect(plainRoom.maceStands).toHaveLength(0)
    expect(plainRoom.lecterns).toHaveLength(0)
    expect(plainRoom.rostrums).toHaveLength(0)
  })
})
