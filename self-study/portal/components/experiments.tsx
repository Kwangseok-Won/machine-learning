"use client"

import { bisectCenter, max, minIndex } from "d3-array"
import { scaleLinear } from "d3-scale"
import { curveLinear, curveStepAfter, line } from "d3-shape"
import { ChevronLeft, ChevronRight } from "lucide-react"
import { type PointerEvent, useEffect, useRef, useState } from "react"
import {
  kalman,
  pid,
  tracking,
  dagger,
} from "../../app_tools/experiments/samples.json"
import { InfoPopover, Tooltip } from "./tooltip"
import css from "./experiments.module.css"

type Cursor = { at: number; setAt: (index: number) => void }
type Series = {
  label: string
  values: number[]
  style?: "dash" | "dot"
  step?: boolean
}

function Options({
  label,
  choices,
  at,
  setAt,
}: Cursor & {
  label: string
  choices: string[]
}) {
  return (
    <div className={css.options} role="group" aria-label={label}>
      <strong>{label}</strong>
      {choices.map((choice, i) => (
        <button
          key={choice}
          type="button"
          aria-pressed={at === i}
          onClick={() => setAt(i)}
        >
          {choice}
        </button>
      ))}
    </div>
  )
}

function Slider({
  label,
  value,
  count,
  at,
  setAt,
}: Cursor & {
  label: string
  value: string
  count: number
}) {
  return (
    <div className={css.control}>
      <strong>
        {label} <span>{value}</span>
      </strong>
      <Tooltip label="한 칸 이전">
        <button
          type="button"
          aria-label="한 칸 이전"
          disabled={at === 0}
          onClick={() => setAt(at - 1)}
        >
          <ChevronLeft size={18} />
        </button>
      </Tooltip>
      <input
        type="range"
        aria-label={label}
        aria-valuetext={value}
        min={0}
        max={count - 1}
        value={at}
        onChange={(event) => setAt(event.currentTarget.valueAsNumber)}
      />
      <Tooltip label="한 칸 다음">
        <button
          type="button"
          aria-label="한 칸 다음"
          disabled={at === count - 1}
          onClick={() => setAt(at + 1)}
        >
          <ChevronRight size={18} />
        </button>
      </Tooltip>
    </div>
  )
}

const dash = { dash: "7 4", dot: "2 4" }

function Plot({
  title,
  horizontal,
  domain,
  xs,
  series,
  unit,
  digits,
  at,
  setAt,
  compact = false,
}: Cursor & {
  title: string
  horizontal: string
  domain: [number, number]
  xs: number[]
  series: Series[]
  unit: string
  digits: number
  compact?: boolean
}) {
  const svg = useRef<SVGSVGElement>(null)
  const [width, setWidth] = useState(660)
  useEffect(() => {
    const observer = new ResizeObserver(([entry]) =>
      setWidth(entry.contentRect.width)
    )
    observer.observe(svg.current!)
    return () => observer.disconnect()
  }, [])

  const bottom = compact ? 138 : 220
  const x = scaleLinear([xs[0], xs[xs.length - 1]], [38, width - 17]).clamp(
    true
  )
  const y = scaleLinear(domain, [bottom, 12])
  const ticks = xs.length <= 5 ? xs : x.ticks(width < 500 ? 4 : 8)
  function select(event: PointerEvent<SVGSVGElement>) {
    const px = event.clientX - event.currentTarget.getBoundingClientRect().left
    setAt(bisectCenter(xs, x.invert(px)))
  }

  return (
    <figure className={css.plot}>
      <figcaption>
        <strong>{title}</strong>
        <span>{horizontal}</span>
      </figcaption>
      <svg
        ref={svg}
        width="100%"
        height={bottom + 31}
        role="img"
        aria-label={`${horizontal}에 따른 ${title}`}
        onPointerDown={(event) => {
          event.currentTarget.setPointerCapture(event.pointerId)
          select(event)
        }}
        onPointerMove={(event) => {
          if (event.currentTarget.hasPointerCapture(event.pointerId))
            select(event)
        }}
      >
        {y.ticks(compact ? 4 : 6).map((value) => (
          <g key={value} transform={`translate(0,${y(value)})`}>
            <line x1={38} x2={width - 17} stroke="var(--border)" />
            <text x={30} y={4} textAnchor="end">
              {value}
            </text>
          </g>
        ))}
        {ticks.map((value) => (
          <text key={value} x={x(value)} y={bottom + 21} textAnchor="middle">
            {value}
          </text>
        ))}
        <line
          x1={x(xs[at])}
          x2={x(xs[at])}
          y1="8"
          y2={bottom + 3}
          stroke="var(--muted)"
          strokeDasharray="3 3"
        />
        {series.map(({ values, label, style, step }) => {
          const path = line<number>()
            .x((_, i) => x(xs[i]))
            .y((value) => y(value))
            .curve(step ? curveStepAfter : curveLinear)
          return (
            <g key={label} className={style && css[style]}>
              <path
                d={path(values) ?? undefined}
                fill="none"
                stroke="currentColor"
                strokeWidth={style ? 2 : 2.6}
                strokeDasharray={style && dash[style]}
                strokeLinejoin="round"
              />
              {xs.length <= 5 &&
                values.map((v, i) => (
                  <circle
                    key={i}
                    cx={x(xs[i])}
                    cy={y(v)}
                    r={style ? 3 : 5}
                    fill="currentColor"
                  />
                ))}
              <circle
                cx={x(xs[at])}
                cy={y(values[at])}
                r={style ? 4 : 6}
                stroke="var(--surface)"
                strokeWidth={1.5}
                fill="currentColor"
              />
            </g>
          )
        })}
      </svg>
      <dl>
        {series.map(({ label, values, style }) => (
          <div key={label} className={style && css[style]}>
            <dt>{label}</dt>
            <dd>
              {values[at].toFixed(digits)}
              {unit}
            </dd>
          </div>
        ))}
      </dl>
    </figure>
  )
}

function Kalman() {
  const [choice, setChoice] = useState(3)
  const [at, setAt] = useState(105)
  const { meas, truth, runs, noise } = kalman
  const run = runs[choice]
  return (
    <>
      <p>
        100번째 측정을 마치면 벽이 20cm 다가옵니다. 과정 잡음의 분산을 키우면
        추정값이 새 거리를 얼마나 빨리 따라갈까요?
      </p>
      <Options
        label="과정 잡음 분산 Q (m²)"
        choices={runs.map(({ q }) => (q ? q.toExponential() : "0"))}
        at={choice}
        setAt={setChoice}
      />
      <Plot
        title="벽까지 거리 (m)"
        horizontal="측정 순서"
        domain={[0.72, 1.08]}
        xs={truth.map((_, i) => i + 1)}
        series={[
          { label: "추정값", values: run.est },
          { label: "참값", values: truth, style: "dash", step: true },
          { label: "측정값", values: meas, style: "dot" },
        ]}
        unit="m"
        digits={3}
        at={at}
        setAt={setAt}
      />
      <Slider
        label="측정 순서"
        value={`${at + 1}번째`}
        count={truth.length}
        at={at}
        setAt={setAt}
      />
      <p className={css.insight}>
        {run.catchUp === null ? (
          "벽이 움직인 뒤 100번을 더 측정해도 추정 오차가 1cm 안으로 줄지 않습니다."
        ) : (
          <>
            벽이 움직인 뒤 <b>{run.catchUp}번</b> 만에 추정 오차가 처음으로 1cm
            미만이 됩니다. 마지막 40개 추정값의 표준편차는{" "}
            <b>{run.jitterMm?.toFixed(1)}mm</b>입니다.
          </>
        )}{" "}
        마지막 칼만 이득은 {run.K.toFixed(3)}입니다.
      </p>
      <p className={css.source}>
        8장 2차시의 b09_q_effect.py와 같은 난수 200개를 사용합니다. 측정 잡음의
        표준편차는 {noise}m입니다.
      </p>
    </>
  )
}

function PID() {
  const [choice, setChoice] = useState(2)
  const [at, setAt] = useState(2)
  const { runs, targetDeg, torqueLimit, period, ki, kd } = pid
  const { angle, request } = runs[choice]
  const torque = request.map((u) =>
    Math.max(-torqueLimit, Math.min(torqueLimit, u))
  )
  const saturated = request.filter((u, i) => u !== torque[i]).length
  const common = {
    xs: angle.map((_, i) => i * period),
    at,
    setAt,
    compact: true,
    horizontal: "시간 (초)",
    digits: 1,
  }
  return (
    <>
      <p>
        진자를 0°에서 {targetDeg}°로 움직입니다. 모터의 토크 한계는 ±
        {torqueLimit}N·m입니다. 비례 이득을 키우면 제어기가 요구한 토크와 실제
        토크가 언제 달라질까요?
      </p>
      <Options
        label="비례 이득 Kp"
        choices={runs.map((r) => String(r.kp))}
        at={choice}
        setAt={setChoice}
      />
      <Plot
        {...common}
        title="관절 각도 (°)"
        domain={[0, 90]}
        series={[
          { label: "각도", values: angle },
          { label: "목표", values: angle.map(() => targetDeg), style: "dash" },
        ]}
        unit="°"
      />
      <Plot
        {...common}
        title="모터 토크 (N·m)"
        domain={[-50, 110]}
        series={[
          { label: "실제 토크", values: torque, step: true },
          { label: "요구 토크", values: request, style: "dash", step: true },
        ]}
        unit=" N·m"
      />
      <Slider
        label="경과 시간"
        value={`${(at * period).toFixed(2)}초`}
        count={angle.length}
        at={at}
        setAt={setAt}
      />
      <p className={css.insight}>
        토크가{" "}
        {saturated ? (
          <>
            <b>{Math.round(saturated * period * 1000)}ms</b> 동안 포화됩니다.
          </>
        ) : (
          "포화되지 않습니다."
        )}{" "}
        최대 각도는 <b>{max(angle)?.toFixed(1)}°</b>입니다.
      </p>
      <p className={css.source}>
        12장 12.4절의 진자 모델을 사용합니다. 적분 이득은 {ki}, 미분 이득은 {kd}
        , 제어 주기는 {period * 1000}ms로 고정합니다.
      </p>
    </>
  )
}

function Tracking() {
  const [at, setAt] = useState(3)
  const [mode, setMode] = useState(0)
  const key = mode === 0 ? "most" : "mean"
  const { distances, speeds, lag } = tracking
  const metric = mode === 0 ? "최대" : "평균"
  return (
    <>
      <p>
        순수 추종으로 같은 경로를 세 가지 속도로 달립니다. 로봇이 빨라지면 어느
        정도 앞을 봐야 경로를 덜 벗어날까요?
      </p>
      <Options
        label="경로 오차"
        choices={["최대", "평균"]}
        at={mode}
        setAt={setMode}
      />
      <Plot
        title={`${metric} 횡방향 오차 (m)`}
        horizontal="앞을 보는 거리 (m)"
        domain={[0, mode === 0 ? 0.8 : 0.3]}
        xs={distances}
        series={speeds.map((s, i) => ({
          label: `${s.speed.toFixed(1)}m/s`,
          values: s[key],
          style: i === 1 ? "dash" : i === 2 ? "dot" : undefined,
        }))}
        unit="m"
        digits={3}
        at={at}
        setAt={setAt}
      />
      <Slider
        label="앞을 보는 거리"
        value={`${distances[at].toFixed(2)}m`}
        count={distances.length}
        at={at}
        setAt={setAt}
      />
      {speeds.some((s) => !s.reached[at]) && (
        <p>
          이 거리에서{" "}
          {speeds
            .filter((s) => !s.reached[at])
            .map((s) => s.speed.toFixed(1))
            .join(", ")}
          m/s로 달린 로봇은 도착점을 비켜 지나갔습니다.
        </p>
      )}
      <div className={css.insight}>
        속도별로 {metric} 오차가 가장 작은 거리를 선택해 보세요. 아래 추천값은
        목적지에 도착한 주행에서만 골랐습니다.
        <div className={css.options}>
          {speeds.map((s) => {
            const i = minIndex(s[key], (v, i) => (s.reached[i] ? v : Infinity))
            return (
              <button
                type="button"
                key={s.speed}
                aria-pressed={at === i}
                onClick={() => setAt(i)}
              >
                {s.speed.toFixed(1)}m/s에서 {distances[i].toFixed(2)}m
              </button>
            )
          })}
        </div>
      </div>
      <p className={css.source}>
        14장 순수 추종 실습에서 0.01초마다 로봇과 가장 가까운 경로 점 사이의
        거리를 잽니다. 바퀴의 응답 지연은 {lag}초입니다.
      </p>
    </>
  )
}

function Dagger() {
  const [at, setAt] = useState(2)
  const [mode, setMode] = useState(0)
  const { rounds, trials, course, replay } = dagger
  const ratio = mode === 0
  const transform = (values: number[]) =>
    ratio ? values.map((n) => (n * 100) / trials) : values
  const difference = Math.round(((replay[at] - course[at]) * 100) / trials)
  return (
    <>
      <p>
        DAgger는 매 회차에 직전 정책으로 로봇 팔을 {trials}번 움직입니다. 로봇이
        거쳐 간 상태에서 전문가가 할 행동을 학습하면 다음 회차의 성공률은 항상
        높아질까요?
      </p>
      <Options
        label="비교 기준"
        choices={["성공률", "성공 횟수"]}
        at={mode}
        setAt={setMode}
      />
      <Plot
        title={ratio ? "성공률 (%)" : "성공 횟수 (회)"}
        horizontal="수집 회차"
        domain={[0, ratio ? 100 : trials]}
        xs={rounds}
        series={[
          { label: "수업 기록", values: transform(course) },
          { label: "재현 기록", values: transform(replay), style: "dash" },
        ]}
        unit={ratio ? "%" : "회"}
        digits={0}
        at={at}
        setAt={setAt}
      />
      <Slider
        label="데이터 수집"
        value={`${rounds[at]}회차`}
        count={rounds.length}
        at={at}
        setAt={setAt}
      />
      <p className={css.insight}>
        {rounds[at]}회차에 수업에서는 {course[at]}번, 재현 실험에서는{" "}
        {replay[at]}번 성공했습니다.{" "}
        {difference === 0 ? (
          "성공률이 같습니다."
        ) : (
          <>
            재현 실험의 성공률이 <b>{Math.abs(difference)}%p</b>{" "}
            {difference > 0 ? "높습니다." : "낮습니다."}
          </>
        )}
      </p>
      <p className={css.source}>
        18장 17차시의 b09_dagger.py 실행 기록입니다. 최종 정책은 별도로 처음
        보는 상자 위치 50곳에서 평가합니다.{" "}
        <a href="/read/deck-learn4#p24">교안 24쪽</a>
      </p>
    </>
  )
}

const panels = { 8: Kalman, 12: PID, 14: Tracking, 18: Dagger }

export function Experiments({ chapter }: { chapter: keyof typeof panels }) {
  const Panel = panels[chapter]
  return (
    <section className={css.experiment} aria-label={`${chapter}장 그래프 실습`}>
      <div className={css.help}>
        <span>그래프에서 비교할 지점을 선택하세요.</span>
        <InfoPopover label="그래프 조작 방법">
          그래프를 누르거나 좌우로 드래그하면 선택한 지점의 값이 표시됩니다.
          슬라이더에서 방향키로 한 칸씩 이동할 수도 있습니다.
        </InfoPopover>
      </div>
      <Panel />
    </section>
  )
}
