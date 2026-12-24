import { figureAt, type Point, type SwingKeys } from '@/desk/swing'

const line = (points: Point[]) => points.map((point) => point.join(',')).join(' ')

export function SwingFigure({ swing, t }: { swing: SwingKeys; t: number }) {
  const figure = figureAt(swing, t)
  const [rx, ry] = figure.racketHead
  const wrist = figure.racketArm[2]
  return (
    <svg viewBox="50 -16 166 264" preserveAspectRatio="xMaxYMin" className="desk-figure" aria-hidden="true">
      <g className="desk-figure__body">
        <circle cx={figure.head[0]} cy={figure.head[1]} r="10" />
        {figure.body.map((points, index) => (
          <polyline key={index} points={line(points)} />
        ))}
      </g>
      <g className="desk-figure__racket">
        <line x1={wrist[0]} y1={wrist[1]} x2={rx} y2={ry} />
        <ellipse
          cx={rx}
          cy={ry}
          rx="10"
          ry="14"
          transform={`rotate(${-figure.racketAngle} ${rx} ${ry})`}
        />
      </g>
      <polyline className="desk-figure__arm" points={line(figure.racketArm)} />
      {figure.racketArm.map(([x, y], index) => (
        <circle key={index} className="desk-figure__joint" cx={x} cy={y} r="4.5" />
      ))}
    </svg>
  )
}
