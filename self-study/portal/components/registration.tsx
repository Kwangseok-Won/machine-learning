"use client"

import { scaleLinear } from "d3-scale"
import { line } from "d3-shape"
import { useState } from "react"
import scans from "../../robotics/ch11/page/widget_data.json"
import results from "../../robotics/ch11/page/icp_expected.json"
import { Download } from "./download"
import { InfoPopover } from "./tooltip"
import lab from "./experiments.module.css"
import css from "./registration.module.css"

const { icp } = scans
const { cases, max_iter, pair_limit } = results
type Run = (typeof cases)[number]

// Keep the same metres per pixel across axes, runs and both poses.
const x = scaleLinear([-8, 8], [38, 342])
const y = scaleLinear([-8, 8], [322, 18])
const ticks = x.ticks(4)

function Scans({ run, final }: { run: Run; final: boolean }) {
  const [tx, ty, heading] = icp.truth
  const angle = heading + (run.wrong_deg * Math.PI) / 180
  const [a, b] = final
    ? run.T
    : [
        [Math.cos(angle), -Math.sin(angle), tx],
        [Math.sin(angle), Math.cos(angle), ty],
      ]
  return (
    <figure>
      <figcaption className={css.legend}>
        <span>기준 스캔</span>
        <span>이동 스캔 · {final ? "ICP 결과" : "초기 추정"}</span>
      </figcaption>
      <svg
        viewBox="0 0 360 366"
        role="img"
        aria-label={`기준 스캔과 이동 스캔의 ${final ? "ICP 결과" : "초기 추정"} 비교. 방향 오차 ${final ? run.ang_err.toFixed(2) : run.wrong_deg}°`}
      >
        {ticks.map((t) => (
          <g key={t}>
            <path
              d={`M${x(t)},18V322 M38,${y(t)}H342`}
              stroke={t === 0 ? "var(--muted)" : "var(--border)"}
            />
            <text x={x(t)} y={341} textAnchor="middle">
              {t}
            </text>
            <text x={28} y={y(t) + 4} textAnchor="end">
              {t}
            </text>
          </g>
        ))}
        <text x={190} y={362} textAnchor="middle">
          x (m)
        </text>
        <text x={4} y={11}>
          y (m)
        </text>
        <g stroke="var(--teal)" strokeWidth={1.6} fill="none">
          {icp.target.map(([u, v], i) => (
            <circle key={i} cx={x(u)} cy={y(v)} r={3.1} />
          ))}
        </g>
        <g fill="var(--orange)">
          {icp.source.map(([u, v], i) => (
            <rect
              key={i}
              x={x(a[0] * u + a[1] * v + a[2]) - 2}
              y={y(b[0] * u + b[1] * v + b[2]) - 2}
              width={4}
              height={4}
            />
          ))}
        </g>
      </svg>
    </figure>
  )
}

// The reference implementation records each mean before updating the pose.
const iteration = scaleLinear([1, max_iter], [34, 338])
const distance = scaleLinear([0, pair_limit], [144, 12])
const trace = line<number>()
  .x((_, i) => iteration(i + 1))
  .y((d) => distance(d))

function Residuals({ run }: { run: Run }) {
  const last = run.history[run.history.length - 1]
  return (
    <figure>
      <figcaption>
        보정 전 평균 거리 (m)
        <InfoPopover label="평균 거리 계산 방법">
          이동 스캔의 각 점에서 가장 가까운 기준점까지 거리를 잽니다. 거리가{" "}
          {pair_limit} m 이상인 점은 자세를 보정할 때 제외하지만, 평균을 낼 때는{" "}
          {pair_limit} m로 계산합니다.
        </InfoPopover>
      </figcaption>
      <svg
        viewBox="0 0 356 192"
        role="img"
        aria-label={`보정 전 평균 거리. 첫 회 ${run.history[0].toFixed(3)} m, ${run.iterations}회째 ${last.toFixed(3)} m`}
      >
        {distance.ticks(5).map((t) => (
          <g key={t}>
            <path d={`M34,${distance(t)}H338`} stroke="var(--border)" />
            <text x={26} y={distance(t) + 4} textAnchor="end">
              {t.toFixed(1)}
            </text>
          </g>
        ))}
        {[1, ...iteration.ticks(6)].map((t) => (
          <text key={t} x={iteration(t)} y={162} textAnchor="middle">
            {t}
          </text>
        ))}
        <text x={186} y={186} textAnchor="middle">
          보정 순서 (회)
        </text>
        <path
          d={trace(run.history) ?? ""}
          stroke="var(--primary)"
          fill="none"
          strokeWidth={2.5}
        />
        <circle
          cx={iteration(run.iterations)}
          cy={distance(last)}
          r={4}
          fill="var(--primary)"
        />
      </svg>
    </figure>
  )
}

export default function Registration() {
  const [degrees, setDegrees] = useState(30)
  const [final, setFinal] = useState(true)
  const run = cases[degrees / 5]
  return (
    <div className={lab.experiment}>
      <p>
        로봇이 0.5 m 전진하기 전후의 LiDAR 스캔을 겹쳐 봅니다. 처음에 추정한
        이동량은 고정하고 방향 오차만 바꿉니다.
      </p>
      <div className={lab.options}>
        <strong>초기 방향 오차 {degrees}°</strong>
        <input
          className={css.range}
          type="range"
          aria-label="초기 방향 오차"
          aria-valuetext={degrees + "°"}
          min={0}
          max={90}
          step={5}
          value={degrees}
          onChange={(e) => setDegrees(e.currentTarget.valueAsNumber)}
        />
        {[30, 90].map((n) => (
          <button
            key={n}
            type="button"
            aria-pressed={degrees === n}
            onClick={() => setDegrees(n)}
          >
            {n}°
          </button>
        ))}
      </div>
      <div className={css.charts}>
        <div>
          <div className={lab.options} role="group" aria-label="스캔 비교">
            <button
              type="button"
              aria-pressed={!final}
              onClick={() => setFinal(false)}
            >
              초기 추정
            </button>
            <button
              type="button"
              aria-pressed={final}
              onClick={() => setFinal(true)}
            >
              ICP 결과
            </button>
          </div>
          <Scans run={run} final={final} />
        </div>
        <div>
          <strong>ICP 최종 결과</strong>
          <dl aria-live="polite">
            <div>
              <dt>반복 횟수</dt>
              <dd>{run.iterations}회</dd>
            </div>
            <div>
              <dt>위치 오차</dt>
              <dd>{run.pos_err.toFixed(3)} m</dd>
            </div>
            <div>
              <dt>방향 오차</dt>
              <dd>{run.ang_err.toFixed(2)}°</dd>
            </div>
          </dl>
          <Residuals run={run} />
          <p>
            {run.iterations === max_iter
              ? "최대 반복 횟수에 도달했습니다."
              : "한 번에 보정하는 양이 작아져 반복을 멈췄습니다."}
          </p>
        </div>
      </div>
      <div className={lab.insight}>
        <strong>30°와 90°를 번갈아 눌러 보세요.</strong>
        <p>
          30°에서 시작하면 33회 만에 방향 오차가 0.32°까지 줄어듭니다. 90°에서는
          7회 만에 멈추지만 오차가 92.89°로 커집니다. ICP는 가까운 점끼리 짝을
          짓습니다. 서로 다른 벽을 같은 벽으로 잘못 짝지어도 보정량이 작아지면
          반복을 멈춥니다.
        </p>
      </div>
      <div className={css.cloud}>
        <strong>CloudCompare에서 두 스캔 정합하기</strong>
        <p>
          각 파일에는 원래 센서 좌표계의 점 180개가 들어 있습니다. 높이 z는 모두
          0 m입니다.
        </p>
        <div className={lab.options}>
          <Download file="scan_target.ply">기준 스캔 · PLY</Download>
          <Download file="scan_source.ply">이동 스캔 · PLY</Download>
        </div>
        <ol>
          <li>
            두 파일을 열고 위에서 내려다보는 뷰로 바꿉니다. 두 점군을 선택하고{" "}
            <a href="https://www.cloudcompare.org/doc/wiki/index.php/ICP">
              Fine registration (ICP)
            </a>
            를 실행합니다.
          </li>
          <li>
            scan_target을 기준(Model), scan_source를 이동할 점군(Data)으로
            지정합니다. 크기 조정(Adjust scale)은 끈 채 실행합니다.
          </li>
          <li>
            결과 행렬의 첫 번째 행, 마지막 열에 있는 x축 이동량을 실제 이동량
            +0.5 m와 비교합니다. 이 파일에는 위에서 설정한 초기 추정이 적용되지
            않았습니다. CloudCompare의 RMS와 그래프의 평균 거리는 계산 방식이
            다릅니다.
          </li>
        </ol>
      </div>
      <p className={lab.source}>
        11장 b10_icp_init.py의 두 번째 실험에서 기록한 19가지 초기 조건의
        결과입니다.
      </p>
    </div>
  )
}
