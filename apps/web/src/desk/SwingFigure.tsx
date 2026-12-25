import type { Figure, Point } from '@/desk/swing'

const line = (points: Point[]) =>
  points.map((point) => point.map((value) => value.toFixed(1)).join(',')).join(' ')

export function SwingFigure({ figure }: { figure: Figure }) {
  const [rx, ry] = figure.racketHead
  const wrist = figure.racketArm[2]
  const shadow = 1 - figure.lift / 130
  return (
    <svg
      viewBox="26 -72 304 438"
      preserveAspectRatio="xMaxYMin"
      className="desk-figure"
      aria-hidden="true"
    >
      <ellipse
        className="desk-figure__shadow"
        cx={figure.hip[0]}
        cy="358"
        rx={46 * shadow}
        ry={5 * shadow}
      />
      <g className="desk-figure__body">
        <circle cx={figure.head[0]} cy={figure.head[1]} r="15" />
        {figure.body.map((points, index) => (
          <polyline key={index} points={line(points)} />
        ))}
      </g>
      <g className="desk-figure__racket">
        <line
          x1={wrist[0]}
          y1={wrist[1]}
          x2={wrist[0] + (rx - wrist[0]) * 0.68}
          y2={wrist[1] + (ry - wrist[1]) * 0.68}
        />
        <ellipse
          cx={rx}
          cy={ry}
          rx="14"
          ry={20 * Math.max(0.6, figure.racketLength)}
          transform={`rotate(${-figure.racketAngle} ${rx} ${ry})`}
        />
      </g>
      <polyline className="desk-figure__arm" points={line(figure.racketArm)} />
      {figure.racketArm.map(([x, y], index) => (
        <circle key={index} className="desk-figure__joint" cx={x} cy={y} r="6.5" />
      ))}
    </svg>
  )
}
