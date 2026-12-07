export enum ChamberSide {
  RIGHT = 'right',
  LEFT = 'left',
}

export interface ChamberPoint {
  x: number
  y: number
}

export interface ChamberBox extends ChamberPoint {
  width: number
  height: number
}

export interface ChamberSeat extends ChamberPoint {
  side: ChamberSide
  bench: number
}

export interface ChamberPlan {
  width: number
  height: number
  squareSize: number
  isOldChamber: boolean
  benchCount: number
  // In fill order: front benches first, each bench from its middle outward, both banks
  seats: ChamberSeat[]
  speakerChair: ChamberPoint | null
  floor: ChamberBox
  table: ChamberBox
  lecterns: ChamberBox[]
  mace: ChamberBox | null
  maceStands: ChamberBox[]
  rostrums: ChamberBox[]
}

export interface ChamberPlanOptions {
  sittingDate: string
  squareSize: number
  // A room other than the debating chamber, drawn as the old chamber's benches round a plain Table with no chair, lecterns, Mace or rostrums: The Arts House on 24 Aug 2020
  isPlainRoom?: boolean
}

// Each side's benches from the front bench back, as runs between gangways: Parliament's July 2026 seating plan
const BENCHES = [[18], [4, 4, 4, 4], [3, 5, 5, 3], [3, 3]]
// The gangways a rostrum stands beside, by bench (0 is the gap after a bench's first run), from Hansard and sitting photos
const GANGWAY_ROSTRUMS: Record<number, number[]> = { 1: [0, 1, 2], 2: [0, 2] }

// The old chamber, now The Arts House, held every sitting up to 6 September 1999. Its 15 and 3s are counted from photos; the 8s and 10 are worked back from its 93 seats and rounded up, because a sitting lists up to 93 members there
const LAST_OLD_CHAMBER_DATE = '1999-09-06'
const OLD_BENCHES = [[15], [8, 3], [8, 3], [10]]
// The old chamber before its late-1988 rebuild, of which no plan survives. A 1960 photograph shows about 11 on the Speaker's right front row, and report 37671 (5 Dec 1966) puts the Speaker's right at 42 seats at most. E. W. Barker, 28 Feb 1977 (report 34728), counted 14 empty seats for 69 Members with the Speaker in the chair: 68 on the benches plus 14 empty is 82, and 41 a side is the only split under the 1966 bound that gives it
const PRE_REBUILD_BENCHES = [[11], [8, 3], [8, 3], [8]]
const OLD_GANGWAY_ROSTRUMS: Record<number, number[]> = { 1: [0] }
// The 1988 rebuild brought the long Table and the bench rostrums; the original Table came back for the last sitting
const TABLE_1988_FIRST_DATE = '1989-01-09'
const TABLE_1988_LAST_DATE = '1999-08-18'
const OLD_ROSTRUMS_FIRST_DATE = TABLE_1988_FIRST_DATE
// Mr Speaker, 10 Sep 1958: "this is the first occasion on which a Mace has found a place in this House"
const MACE_FIRST_DATE = '1958-09-10'

// Lengths at an 8px square; buildChamberPlan scales every one by squareSize / SQUARE and rounds it, so the seat order is the same at every size
const SQUARE = 8
const SEAT_PITCH = 10
const GANGWAY_GAP = 4
const BENCH_PITCH = 12
const TABLE_CLEARANCE = 6
const TABLE_WIDTH = 72
const TABLE_HEIGHT = 12
const TABLE_WIDTH_SHARE = 0.45
const TABLE_1988_WIDTH_SHARE = 0.7
const TABLE_1988_BAR_GAP_SHARE = 0.08
const ORIGINAL_TABLE_WIDTH = 24
const ORIGINAL_TABLE_HEIGHT = 14
const ORIGINAL_TABLE_BOX_INSET = 11
const ORIGINAL_TABLE_SPEAKER_BOX_INSET = 3
const LECTERN_SIZE = 3
const LECTERN_INSET = 1
const CARPET_EDGE = 3
const MACE_BAR_INSET = 5
const MACE_END_INSET = 1
const MACE_WIDTH = 2
const MACE_STAND_WIDTH = 6
const MACE_STAND_HEIGHT = 2
const MACE_STAND_INSET = 3
const ROSTRUM_WIDTH = 6
const ROSTRUM_HEIGHT = 2
const UPPER_ROSTRUM_OFFSET = 9
const LOWER_ROSTRUM_OFFSET = 3
// The chair stands one seat pitch and a gangway left of the front bench, on the floor
const SPEAKER_CHAIR_OFFSET = SEAT_PITCH + GANGWAY_GAP

interface Room {
  benches: number[][]
  benchXs: number[][]
  benchOffsets: number[]
  width: number
  floorTop: number
  frontBottom: number
}

function buildBenchXs(runs: number[]): number[] {
  const xs: number[] = []
  let start = 0
  for (const run of runs) {
    for (let index = 0; index < run; index++) {
      xs.push(start + index * SEAT_PITCH)
    }
    start += run * SEAT_PITCH + GANGWAY_GAP
  }
  return xs
}

function listRunEnds(runs: number[]): number[] {
  let total = 0
  return runs.map((run) => (total += run))
}

function buildRoom(benches: number[][]): Room {
  const benchXs = benches.map(buildBenchXs)
  const width = Math.max(...benchXs.map((xs) => xs[xs.length - 1] + SQUARE))
  const floorTop = (benches.length - 1) * BENCH_PITCH + SQUARE
  return {
    benches,
    benchXs,
    benchOffsets: benchXs.map((xs) =>
      Math.floor((width - xs[xs.length - 1] - SQUARE) / 2)
    ),
    width,
    floorTop,
    frontBottom: floorTop + 2 * TABLE_CLEARANCE + TABLE_HEIGHT,
  }
}

function getUpperBenchY(room: Room, bench: number): number {
  return (room.benches.length - 1 - bench) * BENCH_PITCH
}

function getLowerBenchY(room: Room, bench: number): number {
  return room.frontBottom + bench * BENCH_PITCH
}

interface FillSeat extends ChamberSeat {
  bank: number
}

function compareSeatsByFillOrder(middle: number) {
  return (first: FillSeat, second: FillSeat) =>
    first.bench - second.bench ||
    Math.abs(first.x - middle) - Math.abs(second.x - middle) ||
    first.bank - second.bank ||
    first.x - second.x
}

// The drawing runs from the Speaker's end on the left, so the upper bank is the Speaker's left and the lower bank the Speaker's right
function buildSeatsInFillOrder(room: Room): ChamberSeat[] {
  const seats: FillSeat[] = room.benchXs.flatMap((xs, bench) =>
    [getUpperBenchY(room, bench), getLowerBenchY(room, bench)].flatMap(
      (y, bank) =>
        xs.map((x) => ({
          x: x + room.benchOffsets[bench],
          y,
          bench,
          bank,
          side: bank === 0 ? ChamberSide.LEFT : ChamberSide.RIGHT,
        }))
    )
  )
  seats.sort(compareSeatsByFillOrder((room.width - SQUARE) / 2))
  return seats.map(({ x, y, side, bench }) => ({ x, y, side, bench }))
}

function buildTable(
  room: Room,
  sittingDate: string,
  isOldChamber: boolean
): { table: ChamberBox; lecternXs: number[] } {
  const isTable1988 =
    isOldChamber &&
    sittingDate >= TABLE_1988_FIRST_DATE &&
    sittingDate <= TABLE_1988_LAST_DATE
  if (isOldChamber && !isTable1988) {
    const lecternXs = [ORIGINAL_TABLE_WIDTH - ORIGINAL_TABLE_BOX_INSET]
    if (sittingDate === LAST_OLD_CHAMBER_DATE) {
      lecternXs.push(ORIGINAL_TABLE_SPEAKER_BOX_INSET)
    }
    return { table: buildOriginalTable(room), lecternXs }
  }
  const { table, lecternXs } = buildCurrentTable(room)
  if (!isTable1988) return { table, lecternXs }
  const tableWidth = Math.round(room.width * TABLE_1988_WIDTH_SHARE)
  return {
    table: {
      ...table,
      x:
        room.width -
        tableWidth -
        Math.round(room.width * TABLE_1988_BAR_GAP_SHARE),
      width: tableWidth,
    },
    lecternXs: [Math.floor(tableWidth / 4), Math.floor((tableWidth * 2) / 3)],
  }
}

// The original Table, against the Speaker's end
function buildOriginalTable(room: Room): ChamberBox {
  return {
    x: 0,
    y:
      room.floorTop +
      Math.floor(
        (2 * TABLE_CLEARANCE + TABLE_HEIGHT - ORIGINAL_TABLE_HEIGHT) / 2
      ),
    width: ORIGINAL_TABLE_WIDTH,
    height: ORIGINAL_TABLE_HEIGHT,
  }
}

// Today's Table, centred on the floor
function buildCurrentTable(room: Room): {
  table: ChamberBox
  lecternXs: number[]
} {
  const tableWidth = Math.min(
    TABLE_WIDTH,
    Math.round(room.width * TABLE_WIDTH_SHARE)
  )
  return {
    table: {
      x: Math.floor((room.width - tableWidth) / 2),
      y: room.floorTop + TABLE_CLEARANCE,
      width: tableWidth,
      height: TABLE_HEIGHT,
    },
    lecternXs: [Math.floor(tableWidth / 4), Math.floor((tableWidth * 2) / 3)],
  }
}

function buildMace(table: ChamberBox): ChamberBox {
  return {
    x: table.x + table.width - MACE_BAR_INSET,
    y: table.y + MACE_END_INSET,
    width: MACE_WIDTH,
    height: table.height - 2 * MACE_END_INSET,
  }
}

function buildMaceStands(table: ChamberBox, mace: ChamberBox): ChamberBox[] {
  return [
    MACE_STAND_INSET,
    table.height - MACE_STAND_INSET - MACE_STAND_HEIGHT,
  ].map((standY) => ({
    x: mace.x - (MACE_STAND_WIDTH - MACE_WIDTH) / 2,
    y: table.y + standY,
    width: MACE_STAND_WIDTH,
    height: MACE_STAND_HEIGHT,
  }))
}

function buildRostrum(centre: number, y: number): ChamberBox {
  return {
    x: centre - ROSTRUM_WIDTH / 2,
    y,
    width: ROSTRUM_WIDTH,
    height: ROSTRUM_HEIGHT,
  }
}

function buildRostrums(room: Room, isOldChamber: boolean): ChamberBox[] {
  const rostrums: ChamberBox[] = []
  const gangwayRostrums = isOldChamber ? OLD_GANGWAY_ROSTRUMS : GANGWAY_ROSTRUMS
  for (const [benchKey, gangways] of Object.entries(gangwayRostrums)) {
    const bench = Number(benchKey)
    const xs = room.benchXs[bench]
    const offset = room.benchOffsets[bench]
    const runEnds = listRunEnds(room.benches[bench])
    const upperY = getUpperBenchY(room, bench) + UPPER_ROSTRUM_OFFSET
    const lowerY = getLowerBenchY(room, bench) - LOWER_ROSTRUM_OFFSET
    for (const gangway of gangways) {
      const centre =
        offset +
        Math.floor(
          (xs[runEnds[gangway] - 1] + SQUARE + xs[runEnds[gangway]]) / 2
        )
      rostrums.push(buildRostrum(centre, upperY), buildRostrum(centre, lowerY))
    }
    // The old chamber's second rostrum on the Speaker's left, toward the Speaker. No photo fixes its seat, so it sits mid-run
    if (isOldChamber) {
      const centre =
        offset + Math.floor((xs[0] + xs[runEnds[0] - 1] + SQUARE) / 2)
      rostrums.push(buildRostrum(centre, upperY))
    }
  }
  return rostrums
}

function scalePoint(point: ChamberPoint, shiftX: number, scale: number) {
  return {
    x: Math.round((point.x + shiftX) * scale),
    y: Math.round(point.y * scale),
  }
}

function scaleBox(box: ChamberBox, shiftX: number, scale: number): ChamberBox {
  return {
    ...scalePoint(box, shiftX, scale),
    width: Math.round(box.width * scale),
    height: Math.round(box.height * scale),
  }
}

function selectBenches(sittingDate: string, isPlainRoom: boolean) {
  if (isPlainRoom) return OLD_BENCHES
  if (sittingDate < TABLE_1988_FIRST_DATE) return PRE_REBUILD_BENCHES
  return sittingDate <= LAST_OLD_CHAMBER_DATE ? OLD_BENCHES : BENCHES
}

export function buildChamberPlan({
  sittingDate,
  squareSize,
  isPlainRoom = false,
}: ChamberPlanOptions): ChamberPlan {
  const scale = squareSize / SQUARE
  const isOldChamber = isPlainRoom || sittingDate <= LAST_OLD_CHAMBER_DATE
  const room = buildRoom(selectBenches(sittingDate, isPlainRoom))
  const { table, lecternXs } = isPlainRoom
    ? { table: buildOriginalTable(room), lecternXs: [] }
    : buildTable(room, sittingDate, isOldChamber)
  const hasMace =
    !isPlainRoom && (!isOldChamber || sittingDate >= MACE_FIRST_DATE)
  const mace = hasMace ? buildMace(table) : null
  const hasRostrums =
    !isPlainRoom && (!isOldChamber || sittingDate >= OLD_ROSTRUMS_FIRST_DATE)
  // The benches start right of the chair, so every bench x moves by benchLeft
  const benchLeft = isPlainRoom ? 0 : SPEAKER_CHAIR_OFFSET
  const lecterns = lecternXs.flatMap((lecternX) =>
    [LECTERN_INSET, table.height - LECTERN_INSET - LECTERN_SIZE].map(
      (lecternY) => ({
        x: table.x + lecternX,
        y: table.y + lecternY,
        width: LECTERN_SIZE,
        height: LECTERN_SIZE,
      })
    )
  )
  const tableAxis = table.y + table.height / 2
  return {
    width: Math.round((benchLeft + room.width) * scale),
    height: Math.round(
      (room.frontBottom + (room.benches.length - 1) * BENCH_PITCH + SQUARE) *
        scale
    ),
    squareSize,
    isOldChamber,
    benchCount: room.benches.length,
    seats: buildSeatsInFillOrder(room).map((seat) => ({
      ...seat,
      ...scalePoint(seat, benchLeft, scale),
    })),
    speakerChair: isPlainRoom
      ? null
      : scalePoint(
          { x: -benchLeft, y: Math.round(tableAxis - SQUARE / 2) },
          benchLeft,
          scale
        ),
    floor: scaleBox(
      {
        x: -benchLeft,
        y: room.floorTop + CARPET_EDGE,
        width: benchLeft + room.width,
        height: 2 * TABLE_CLEARANCE + TABLE_HEIGHT - 2 * CARPET_EDGE,
      },
      benchLeft,
      scale
    ),
    table: scaleBox(table, benchLeft, scale),
    lecterns: lecterns.map((box) => scaleBox(box, benchLeft, scale)),
    mace: mace === null ? null : scaleBox(mace, benchLeft, scale),
    maceStands:
      mace === null
        ? []
        : buildMaceStands(table, mace).map((box) =>
            scaleBox(box, benchLeft, scale)
          ),
    rostrums: hasRostrums
      ? buildRostrums(room, isOldChamber).map((box) =>
          scaleBox(box, benchLeft, scale)
        )
      : [],
  }
}
