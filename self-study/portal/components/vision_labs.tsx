import { useRef, useState, type PointerEvent } from "react"
import { max, sum } from "d3-array"
import { scaleLinear, scaleSqrt } from "d3-scale"
import { RotateCcw } from "lucide-react"
import scene from "../public/vision/scene.json"
import pose from "../public/vision/pose.json"
import { iou, parseBoxes, parsePose, type Box } from "../lib/annotations"
import { Download } from "./download"
import { InfoPopover } from "./tooltip"
import css from "./vision_labs.module.css"

const number = (n: number) => n.toLocaleString("ko-KR")
const pixels = scaleLinear().domain([0, 1]).range([0, 100]).clamp(true)
const colors = ["#e15252", "#14a759", "#4384ed", "#d79a00"]
const { boxes, cloud } = scene

function Import({
  skeleton = false,
  read,
}: {
  skeleton?: boolean
  read: (text: string, format: "json" | "txt") => void
}) {
  const [message, setMessage] = useState("")
  const [busy, setBusy] = useState(false)
  return (
    <div className={css.import}>
      <label>
        내 주석 비교
        <input
          type="file"
          disabled={busy}
          accept={skeleton ? ".json" : ".json,.txt"}
          onChange={async (e) => {
            const file = e.target.files?.[0]
            if (!file) return
            e.target.value = ""
            const ext = file.name.split(".").pop()?.toLowerCase()
            if (
              file.size > 1024 * 1024 ||
              (ext !== "json" && (skeleton || ext !== "txt"))
            ) {
              setMessage("압축을 풀고 1 MB 이하의 주석 파일을 선택하세요.")
              return
            }
            setBusy(true)
            try {
              read(await file.text(), ext)
              setMessage(file.name + " 파일을 적용했습니다.")
            } catch {
              setMessage(
                skeleton
                  ? "pose.png에 대응하는 person 한 명의 COCO 키포인트 17개를 확인하세요."
                  : "head_view.png에 대응하는 네 가지 색의 상자가 하나씩 있는지 확인하세요."
              )
            } finally {
              setBusy(false)
            }
          }}
        />
      </label>
      <span role="status">{message}</span>
      <p>
        선택한 파일은 이 탭에서만 읽습니다. 서버로 전송하거나 저장하지 않습니다.
      </p>
    </div>
  )
}

function Transfer({
  skeleton = false,
  read,
}: {
  skeleton?: boolean
  read: (text: string, format: "json" | "txt") => void
}) {
  return (
    <section className={css.files}>
      <h3>CVAT에서 직접 표시하기</h3>
      <div className={css.flex}>
        {skeleton ? (
          <>
            <Download file="pose.png">합성 인물 · PNG</Download>
            <Download file="pose_coco.zip">COCO Keypoints · ZIP</Download>
          </>
        ) : (
          <>
            <Download file="head_view.png">탁자 영상 · PNG</Download>
            <Download file="boxes_coco.zip">COCO · ZIP</Download>
            <Download file="boxes_yolo.zip">YOLO · ZIP</Download>
          </>
        )}
      </div>
      <p>
        ZIP에는 합성 영상 한 장과 기준 주석이 들어 있습니다. CVAT에서 새
        프로젝트를 만들고 <b>Import dataset</b>으로 ZIP을 가져옵니다. 주석을
        수정하고 같은 형식으로 내보낸 뒤 압축을 풉니다.
      </p>
      {skeleton ? (
        <p>
          <a href="https://docs.cvat.ai/docs/dataset_management/formats/format-coco-keypoints/">
            COCO Keypoints 1.0
          </a>
          의 person_keypoints_*.json을 선택합니다. 인물 한 명과 관절 이름을
          유지하세요.
        </p>
      ) : (
        <p>
          <a href="https://docs.cvat.ai/docs/dataset_management/formats/format-coco/">
            COCO 1.0
          </a>
          의 instances_*.json 또는{" "}
          <a href="https://docs.cvat.ai/docs/dataset_management/formats/format-yolo-ultralytics/">
            Ultralytics YOLO Detection
          </a>
          의 head_view.txt를 선택합니다. YOLO 클래스 순서는 0 red, 1 green, 2
          blue, 3 yellow입니다.
        </p>
      )}
      <Import skeleton={skeleton} read={read} />
    </section>
  )
}

function Overlap() {
  const [offset, setOffset] = useState(10)
  const [reset, setReset] = useState(0)
  const [active, setActive] = useState(0)
  const [loaded, setLoaded] = useState<Box[] | null>(null)
  const drag = useRef<{ x: number; start: number } | null>(null)
  const candidates = loaded ?? boxes.map((b) => ({ ...b, x: b.x + offset }))
  const scores = boxes.map((box, i) => iou(box, candidates[i]))
  function position(event: PointerEvent<SVGSVGElement>) {
    return new DOMPoint(event.clientX, event.clientY).matrixTransform(
      event.currentTarget.getScreenCTM()!.inverse()
    ).x
  }
  return (
    <>
      <section className={css.panel}>
        <div className={css.split}>
          <div>
            <svg
              className={loaded ? css.photo : css.drag}
              role="img"
              aria-label="탁자 위 네 물체의 기준 상자와 비교 상자"
              viewBox={loaded ? "0 0 640 480" : "155 110 330 242"}
              onPointerDown={(event) => {
                if (loaded || event.button !== 0 || !event.isPrimary) return
                event.currentTarget.setPointerCapture(event.pointerId)
                drag.current = { x: position(event), start: offset }
              }}
              onPointerMove={(event) => {
                if (
                  drag.current &&
                  event.currentTarget.hasPointerCapture(event.pointerId)
                )
                  setOffset(
                    Math.max(
                      0,
                      Math.min(
                        60,
                        Math.round(
                          drag.current.start + position(event) - drag.current.x
                        )
                      )
                    )
                  )
              }}
              onLostPointerCapture={() => {
                drag.current = null
              }}
            >
              <image
                href="/vision/head_view.png"
                width={scene.width}
                height={scene.height}
              />
              {boxes.map(({ x, y, w, h, label }, i) => {
                const b = candidates[i]
                return (
                  <g
                    key={label}
                    strokeWidth={active === i ? 2.2 : 1.4}
                    fill="none"
                    opacity={active === i ? 1 : 0.66}
                  >
                    <rect x={x} y={y} width={w} height={h} stroke="#14213a" />
                    <rect
                      x={b.x}
                      y={b.y}
                      width={b.w}
                      height={b.h}
                      stroke="#6736e3"
                      strokeDasharray="5 2"
                      fill="#6736e318"
                    />
                  </g>
                )
              })}
            </svg>
            <div className={css.legend}>
              <span>OpenCV 기준</span>
              <span>{loaded ? "내 주석" : "이동한 상자"}</span>
            </div>
          </div>
          <div className={css.controls}>
            <h3>
              상자별 IoU{" "}
              <InfoPopover label="IoU 계산 방법">
                IoU(Intersection over Union)는 두 상자의 교집합 넓이를 합집합
                넓이로 나눈 값입니다. 두 상자가 정확히 겹치면 1이고, 겹치는
                면적이 없으면 0입니다. 이 실습에서는 색마다 상자 한 쌍을
                비교합니다.
              </InfoPopover>
            </h3>
            {boxes.map(({ label }, i) => (
              <button
                className={css.score}
                key={label}
                aria-pressed={active === i}
                onClick={() => setActive(i)}
              >
                <b>{label}</b>
                <span>
                  <i
                    style={{
                      width: pixels(scores[i]) + "%",
                      background: colors[i],
                    }}
                  />
                </span>
                <strong>{scores[i].toFixed(3)}</strong>
              </button>
            ))}
            <p>
              {boxes[active].label}의 기준 상자는 {boxes[active].w} ×{" "}
              {boxes[active].h} px입니다.{" "}
              {loaded
                ? "내 상자는 " +
                  candidates[active].w.toFixed(1) +
                  " × " +
                  candidates[active].h.toFixed(1) +
                  " px입니다."
                : "가로로 " +
                  boxes[active].w +
                  " px 이상 옮기면 IoU가 0이 됩니다."}
            </p>
          </div>
        </div>
        <div className={css.control}>
          {loaded ? (
            <strong>내 주석과 비교 중</strong>
          ) : (
            <label>
              가로 이동{" "}
              <input
                type="range"
                min={0}
                max={60}
                value={offset}
                onChange={(e) => setOffset(e.target.valueAsNumber)}
              />
              <output>{offset} px</output>
            </label>
          )}
          <button
            className="chip"
            onClick={() => {
              setOffset(0)
              setReset((n) => n + 1)
              setActive(0)
              setLoaded(null)
            }}
          >
            <RotateCcw size={15} />
            초기화
          </button>
        </div>
        <p>
          {loaded
            ? "초기화를 누르면 다시 상자를 움직일 수 있습니다."
            : "영상이나 슬라이더를 좌우로 드래그합니다. 가로로 같은 거리만큼 옮기면 폭이 좁은 상자일수록 겹치는 비율이 작아집니다."}
        </p>
      </section>
      <Transfer
        key={reset}
        read={(text, format) => setLoaded(parseBoxes(text, format, scene))}
      />
    </>
  )
}
function Heights() {
  const [bin, select] = useState(1)
  const { bins } = cloud
  const threshold = bins[bin].x0
  const kept = sum(bins.slice(bin), (b) => b.count)
  const scale = scaleSqrt()
    .domain([0, max(bins, (b) => b.count)!])
    .range([0, 100])
  return (
    <>
      <section className={css.panel}>
        <div className={css.split}>
          <div>
            <h3>
              높이별 점 개수{" "}
              <InfoPopover label="높이 분포 읽기">
                한 구간의 폭은 1 cm입니다. 탁자 표면에 점이 많아서 막대 높이를
                개수의 제곱근에 비례하게 그렸습니다. 점 개수는 해당 구간을
                선택해서 확인하세요.
              </InfoPopover>
            </h3>
            <div className={css.histogram}>
              {bins.map(({ x0, x1, count }, i) => (
                <button
                  key={x0}
                  aria-label={
                    x0 + " m 이상 " + x1 + " m 구간, " + number(count) + "개"
                  }
                  aria-pressed={i === bin}
                  onClick={() => select(i)}
                >
                  <i
                    style={{
                      height: scale(count) + "%",
                      background: i < bin ? "var(--muted)" : "var(--primary)",
                    }}
                  />
                </button>
              ))}
            </div>
            <div className="row">
              <span>0.745 m</span>
              <span>0.875 m</span>
            </div>
            <p>막대 높이는 점 개수의 제곱근에 비례합니다.</p>
          </div>
          <div className={css.controls}>
            <h3>선택한 구간</h3>
            <p>
              {threshold.toFixed(3)} ~ {bins[bin].x1.toFixed(3)} m
            </p>
            <strong className={css.result}>{number(bins[bin].count)}개</strong>
            <p>
              탁자 영역에 있는 점 {number(cloud.tablePoints)}개의 높이 중앙값은{" "}
              {cloud.median.toFixed(4)} m, 최댓값은 {cloud.max.toFixed(3)}{" "}
              m입니다.
            </p>
            <p>
              탁자 표면보다 가장 높은 점이 약{" "}
              {Math.round((cloud.max - cloud.median) * 100)} cm 위에 있습니다.
            </p>
          </div>
        </div>
        <div className={css.control}>
          <label>
            최소 높이{" "}
            <input
              type="range"
              min={0}
              max={bins.length - 1}
              value={bin}
              aria-valuetext={threshold.toFixed(3) + " m"}
              onChange={(e) => select(e.target.valueAsNumber)}
            />
            <output>{threshold.toFixed(3)} m</output>
          </label>
        </div>
        <p aria-live="polite">
          월드 좌표계에서 z가 {threshold.toFixed(3)} m 이상인 점은{" "}
          <b>{number(kept)}개</b>입니다. 전체 탁자 영역의{" "}
          {((100 * kept) / cloud.tablePoints).toFixed(2)}%가 남습니다.
        </p>
      </section>
      <section className={css.files}>
        <h3>CloudCompare에서 높이 재기</h3>
        <div className={css.flex}>
          <Download file="table.ply">XYZ와 RGB · PLY</Download>
          <Download file="scene.json">구간별 개수 · JSON</Download>
        </div>
        <p>
          CloudCompare에서 PLY를 열고 탁자 표면과 물체 위쪽을 Point picking으로
          선택해 Z 좌표를 비교합니다. 파일에는 카메라 가까이의 점{" "}
          {number(cloud.points)}개가 들어 있습니다. 단위는 m입니다.
        </p>
        <p>
          같은 범위를 재려면{" "}
          <b>Edit → Scalar fields → Export coordinate(s) to SF</b>에서 X, Y, Z를
          선택합니다. Filter by value로 0.25 &lt; x &lt; 0.85, −0.40 &lt; y &lt;
          0.40 범위를 남기고 Z를 위와 같은 최소 높이로 거릅니다.
        </p>
      </section>
    </>
  )
}

function Keypoints() {
  const [selected, select] = useState(10)
  const [loaded, setLoaded] = useState<ReturnType<typeof parsePose> | null>(
    null
  )
  const [skeleton, toggle] = useState(true)
  const point = pose.points[selected]
  const match = loaded?.[selected]
  return (
    <>
      <section className={css.panel}>
        <div className={css.split}>
          <svg
            role="img"
            aria-label="정면 카메라의 합성 인물과 관절 위치"
            className={css.photo}
            viewBox={loaded ? "0 0 640 480" : "108 0 420 470"}
          >
            <image
              href="/vision/pose.png"
              width={pose.width}
              height={pose.height}
            />
            {skeleton &&
              pose.edges.map(([i, j]) => (
                <line
                  key={i + "-" + j}
                  x1={pose.points[i].x}
                  y1={pose.points[i].y}
                  x2={pose.points[j].x}
                  y2={pose.points[j].y}
                  stroke="#fff"
                  strokeWidth={2.5}
                />
              ))}
            {pose.points.map(({ x, y, name }, i) => (
              <circle
                key={name}
                cx={x}
                cy={y}
                r={4}
                fill="#fff"
                stroke="#1a2255"
                onClick={() => select(i)}
              />
            ))}
            {loaded?.map(
              (p, i) =>
                p && (
                  <circle
                    key={i}
                    cx={p.x}
                    cy={p.y}
                    r={6}
                    fill="none"
                    stroke="#ffb330"
                    strokeWidth={3}
                  />
                )
            )}
            <circle
              cx={point.x}
              cy={point.y}
              r={12}
              stroke="#7825ef"
              strokeWidth={4}
              fill="none"
              pointerEvents="none"
            />
            {match && (
              <line
                x1={point.x}
                y1={point.y}
                x2={match.x}
                y2={match.y}
                stroke="#ffb330"
                strokeWidth={3}
              />
            )}
          </svg>
          <div className={css.controls}>
            <h3>
              COCO 키포인트{" "}
              <InfoPopover label="영상 좌표 읽기">
                원점은 영상의 왼쪽 위입니다. x는 오른쪽으로, y는 아래로
                증가합니다. left와 right는 인물의 왼쪽과 오른쪽을 뜻합니다.
              </InfoPopover>
            </h3>
            <select
              aria-label="키포인트"
              value={selected}
              onChange={(event) => select(Number(event.target.value))}
            >
              {pose.points.map(({ name }, i) => (
                <option value={i} key={name}>
                  {i + 1} · {name}
                </option>
              ))}
            </select>
            <strong className={css.result}>
              ({point.x.toFixed(1)}, {point.y.toFixed(1)}) px
            </strong>
            <p>
              보라색 원은 선택한 기준점입니다. 정면에서 보면 인물의 오른손은
              영상의 왼쪽에 있습니다.
            </p>
            <label>
              <input
                type="checkbox"
                checked={skeleton}
                onChange={() => toggle(!skeleton)}
              />{" "}
              관절 연결선 표시
            </label>
            {loaded && (
              <p aria-live="polite">
                {match ? (
                  <>
                    내 주석(주황색)까지의 거리는{" "}
                    <b>
                      {Math.hypot(match.x - point.x, match.y - point.y).toFixed(
                        2
                      )}{" "}
                      px
                    </b>
                    입니다. {match.v === 1 ? "가려진 점으로 표시했습니다." : ""}
                  </>
                ) : (
                  "선택한 점은 주석에 표시되지 않았습니다."
                )}
              </p>
            )}
          </div>
        </div>
        <p>
          10장의 합성 인물에서 관절 17개를 640 × 480 영상에 투영했습니다. 기준
          주석은 모든 점을 보이는 상태로 가정합니다. 실제 검출 모델은 이 정면
          영상에서 사람을 찾지 못했습니다.
        </p>
      </section>
      <Transfer skeleton read={(text) => setLoaded(parsePose(text, pose))} />
    </>
  )
}

export default function Vision({ id }: { id: "iou" | "cloud" | "pose" }) {
  return id === "iou" ? (
    <Overlap />
  ) : id === "cloud" ? (
    <Heights />
  ) : (
    <Keypoints />
  )
}
