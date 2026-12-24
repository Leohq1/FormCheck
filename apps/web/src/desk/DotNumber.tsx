const GLYPHS: Record<string, string[]> = {
  '0': ['01110', '10001', '10001', '10001', '10001', '10001', '01110'],
  '1': ['00100', '01100', '00100', '00100', '00100', '00100', '01110'],
  '2': ['01110', '10001', '00001', '00110', '01000', '10000', '11111'],
  '3': ['11110', '00001', '00001', '01110', '00001', '00001', '11110'],
  '4': ['00010', '00110', '01010', '10010', '11111', '00010', '00010'],
  '5': ['11111', '10000', '11110', '00001', '00001', '10001', '01110'],
  '6': ['01110', '10000', '10000', '11110', '10001', '10001', '01110'],
  '7': ['11111', '00001', '00010', '00100', '00100', '01000', '01000'],
  '8': ['01110', '10001', '10001', '01110', '10001', '10001', '01110'],
  '9': ['01110', '10001', '10001', '01111', '00001', '00001', '01110'],
  '°': ['11', '11', '00', '00', '00', '00', '00'],
}

/** Scoreboard-style number. Decorative: the caller provides the readable text. */
export function DotNumber({ value, className }: { value: string; className?: string }) {
  let x = 0
  const cells: { x: number; y: number }[] = []
  for (const char of value) {
    const rows = GLYPHS[char]
    if (!rows) continue
    rows.forEach((row, y) => {
      ;[...row].forEach((bit, column) => {
        if (bit === '1') cells.push({ x: x + column, y })
      })
    })
    x += rows[0].length + 1
  }
  return (
    <svg className={className} viewBox={`0 0 ${Math.max(x - 1, 1)} 7`} aria-hidden="true">
      {cells.map((cell) => (
        <rect key={`${cell.x}-${cell.y}`} x={cell.x + 0.07} y={cell.y + 0.07} width="0.86" height="0.86" rx="0.14" />
      ))}
    </svg>
  )
}
