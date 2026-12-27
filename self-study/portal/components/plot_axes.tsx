import type { ScaleLinear } from "d3-scale"

// All plots share a scale with their marks, including the equal-scale LiDAR scans.
export function PlotAxes({
  x,
  y,
  xTicks,
  yTicks,
  verticalGrid = false,
  formatY = String,
}: {
  x: ScaleLinear<number, number>
  y: ScaleLinear<number, number>
  xTicks: number[]
  yTicks: number[]
  verticalGrid?: boolean
  formatY?: (value: number) => string
}) {
  const [left, right] = x.range()
  const [bottom, top] = y.range()
  return (
    <g fill="var(--fg)">
      {yTicks.map((t) => (
        <g key={t} transform={`translate(${left} ${y(t)})`}>
          <path
            d={`M0 0H${right - left}`}
            stroke={t === 0 ? "var(--muted)" : "var(--plot-grid)"}
          />
          <path d="M-4 0H0" stroke="var(--muted)" />
          <text x={-8} y={4} textAnchor="end">
            {formatY(t)}
          </text>
        </g>
      ))}
      {xTicks.map((t) => (
        <g key={t} transform={`translate(${x(t)} ${bottom})`}>
          {verticalGrid && (
            <path
              d={`M0 0V${top - bottom}`}
              stroke={t === 0 ? "var(--muted)" : "var(--plot-grid)"}
            />
          )}
          <path d="M0 0V4" stroke="var(--muted)" />
          <text y={19} textAnchor="middle">
            {t}
          </text>
        </g>
      ))}
      <path
        d={`M${left} ${top}V${bottom}H${right}`}
        stroke="var(--muted)"
        fill="none"
      />
    </g>
  )
}
