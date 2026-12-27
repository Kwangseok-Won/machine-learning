import {
  Activity,
  Bot,
  Boxes,
  Camera,
  CircuitBoard,
  Map,
  Network,
  Route,
  Scan,
  SlidersHorizontal,
  Waypoints,
  Workflow,
} from "lucide-react"

function Rover() {
  return (
    <>
      <path
        fill="none"
        stroke="#8677ed"
        strokeWidth="1.7"
        strokeDasharray="5 6"
        d="M-5 129 C66 81 73 156 157 83 S270 65 330 14"
      />
      <circle
        cx="266"
        cy="35"
        r="5"
        fill="#6657e6"
        stroke="#fff"
        strokeWidth="2"
      />
      <g stroke="#7961fa" fill="none" strokeLinecap="round" strokeWidth="2.5">
        <path d="M200 38q11 4 11 14M205 28q16 5 17 21M210 18q22 7 24 27" />
      </g>
      <ellipse cx="150" cy="112" rx="65" ry="13" fill="#7d6cda" opacity=".24" />
      <g transform="rotate(-13 150 80)">
        <rect x="111" y="75" width="78" height="39" rx="14" fill="#353155" />
        <circle cx="180" cy="100" r="21" fill="#21203a" />
        <rect
          x="93"
          y="59"
          width="111"
          height="42"
          rx="13"
          fill="url(#shell)"
        />
        <path
          d="M94 89q3 9 15 9h81q12 0 14-10v5q-2 12-16 12h-79q-13 0-15-12"
          fill="#7661df"
        />
        <path
          d="M101 61l26-15q7-4 19-3l48 9q10 2 10 11l-110 9q1-7 7-11"
          fill="white"
        />
        <rect x="128" y="32" width="45" height="22" rx="9" fill="#302c58" />
        <ellipse cx="150.5" cy="34" rx="22.5" ry="7" fill="#9e89f9" />
        <ellipse cx="150.5" cy="33" rx="15" ry="4" fill="#e7e2ff" />
        <rect x="149" y="42" width="17" height="4" rx="2" fill="#70e7db" />
        <rect x="157" y="65" width="42" height="21" rx="8" fill="#2a274d" />
        <circle cx="167" cy="75" r="4" fill="#9d94fd" />
        <circle cx="188" cy="75" r="4" fill="#9d94fd" />
        <rect x="94" y="76" width="43" height="45" rx="20" fill="#24243f" />
        <circle cx="112" cy="98" r="22" fill="#474568" />
        <circle cx="112" cy="98" r="14" fill="#ccc7ff" />
        <circle cx="112" cy="98" r="8" fill="#6b5cd2" />
      </g>
    </>
  )
}
function Axes() {
  return (
    <g strokeLinejoin="round">
      <path
        d="M151 15l57 28v56l-57 29-57-29V43zM94 43l57 28 57-28M151 71v57"
        fill="var(--axis-z)"
        fillOpacity=".12"
        stroke="var(--muted)"
        strokeWidth="1.3"
        strokeDasharray="4 3"
      />
      <path d="M151 71l-35-17 34-17 36 17z" fill="var(--surface)" />
      <path
        d="M151 71l-35-17v35l35 18z"
        fill="var(--axis-z)"
        fillOpacity=".15"
      />
      <path
        d="M151 71l35-17v35l-35 18z"
        fill="var(--axis-z)"
        fillOpacity=".28"
      />
      <g strokeWidth="3.4" strokeLinecap="round">
        <path d="M151 71V12" stroke="var(--axis-z)" />
        <path d="M151 7l-6 13h12z" fill="var(--axis-z)" />
        <path d="M151 71l-76 38" stroke="var(--axis-x)" />
        <path d="M69 112l15-1-5-10z" fill="var(--axis-x)" />
        <path d="M151 71l76 38" stroke="var(--axis-y)" />
        <path d="M233 112l-15-1 5-10z" fill="var(--axis-y)" />
      </g>
      <circle cx="151" cy="71" r="6" fill="var(--ink)" />
      <path
        d="M109 40c-68 13-42 49 107 30"
        fill="none"
        stroke="var(--axis-z)"
        strokeWidth="2"
      />
      <path d="M222 69l-12-4 2 11z" fill="var(--axis-z)" />
      <g fontSize="14" fontWeight="700">
        <text x="159" y="15" fill="var(--axis-z)">
          Z
        </text>
        <text x="58" y="117" fill="var(--axis-x)">
          X
        </text>
        <text x="236" y="118" fill="var(--axis-y)">
          Y
        </text>
      </g>
    </g>
  )
}
function Linkage() {
  return (
    <>
      <ellipse cx="145" cy="121" rx="73" ry="8" fill="#71bcae" opacity=".22" />
      <path
        d="M101 107V20M101 107H246M217 65v42M101 30h32"
        stroke="#66aea0"
        strokeDasharray="4 5"
        fill="none"
      />
      <path
        d="M93 105a117 117 0 0 1 165-67M217 65a87 87 0 0 1 7-60"
        stroke="#41baaa"
        strokeDasharray="5 4"
        strokeWidth="1.5"
        fill="none"
      />
      <path d="M74 118v-8l12-9h30l12 9v8z" fill="#2a485d" />
      <path d="M81 109l9-12h22l9 12z" fill="#82d2c6" />
      <g strokeLinecap="round" strokeLinejoin="round" fill="none">
        <path d="M103 95l31-64 84 34" stroke="#2d5866" strokeWidth="22" />
        <path d="M100 94l31-65 84 34" stroke="#55c6b0" strokeWidth="20" />
        <path d="M100 91l29-65 86 34" stroke="#bcfff3" strokeWidth="6" />
        <path
          d="M217 60l13 7m13-7-13 7 5 14"
          stroke="#263953"
          strokeWidth="6"
        />
      </g>
      {[
        [100, 94],
        [131, 29],
        [215, 63],
      ].map(([x, y]) => (
        <g key={x}>
          <circle cx={x} cy={y} r="15" fill="#2d475c" />
          <circle cx={x} cy={y} r="11" fill="#ebfaff" />
          <circle cx={x} cy={y} r="5" fill="#319987" />
        </g>
      ))}
      <path
        d="M78 80A27 27 0 0 1 102 67M152 21q10 4 14 13"
        fill="none"
        stroke="#23a68d"
        strokeWidth="2"
      />
    </>
  )
}

const extra = [
  Boxes,
  Network,
  Workflow,
  CircuitBoard,
  Activity,
  Camera,
  Scan,
  Map,
  SlidersHorizontal,
  Route,
  Waypoints,
  Bot,
]
export function ChapterArt({ chapter }: { chapter: number }) {
  const Icon = extra[(chapter - 4) % extra.length] ?? Bot
  return (
    <div
      className={chapter === 2 ? "art axes" : "art tone-" + ((chapter - 1) % 4)}
      aria-hidden="true"
    >
      <svg viewBox="0 0 300 140" height="100%" width="100%">
        {chapter === 1 && (
          <defs>
            <linearGradient id="shell" x2=".3" y2="1">
              <stop stopColor="#fff" />
              <stop offset="1" stopColor="#bcbfe8" />
            </linearGradient>
          </defs>
        )}
        {chapter === 1 ? (
          <Rover />
        ) : chapter === 2 ? (
          <Axes />
        ) : chapter === 3 ? (
          <Linkage />
        ) : (
          <g fill="none" stroke="currentColor">
            <ellipse
              cx="150"
              cy="70"
              rx="105"
              ry="41"
              strokeDasharray="4 6"
              opacity=".45"
              transform="rotate(-19 150 70)"
            />
            <circle
              cx="150"
              cy="70"
              r="52"
              fill="white"
              fillOpacity=".6"
              strokeOpacity=".4"
            />
            <circle cx="225" cy="16" r="4" fill="currentColor" />
            <Icon x="120" y="40" width="60" height="60" strokeWidth={1.4} />
          </g>
        )}
      </svg>
    </div>
  )
}
