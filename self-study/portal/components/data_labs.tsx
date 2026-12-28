"use client"

import dynamic from "next/dynamic"
import {
  ArrowUp,
  BookOpen,
  ChartSpline,
  ChevronLeft,
  ChevronRight,
  Focus,
  PersonStanding,
  Route,
  Scan,
  ChartScatter,
  TrendingUp,
  Waves,
} from "lucide-react"
import { dataLabs, labLink, type DataLab } from "../lib/data_labs"
import { readLink, type Lesson } from "../lib/model"
import { Tooltip } from "./tooltip"
import css from "./data_labs.module.css"

const icons = {
  noise: Waves,
  iou: Scan,
  cloud: ChartScatter,
  pose: PersonStanding,
  icp: Focus,
  pid: ChartSpline,
  path: Route,
  dagger: TrendingUp,
}
const loading = () => <p role="status">실습 자료를 불러오는 중입니다.</p>
const Experiments = dynamic(
  () => import("./experiments").then((m) => m.Experiments),
  { loading, ssr: false }
)
const Registration = dynamic(() => import("./registration"), {
  loading,
  ssr: false,
})
const Vision = dynamic(() => import("./vision_labs"), { loading, ssr: false })

function Exercise({ lab }: { lab: DataLab }) {
  switch (lab.chapter) {
    case 9:
    case 10:
      return <Vision id={lab.id} />
    case 11:
      return <Registration />
    default:
      return <Experiments chapter={lab.chapter} />
  }
}

export default function DataLabs({
  id,
  lessons,
}: {
  id?: string
  lessons: Lesson[]
}) {
  const available = dataLabs.filter((lab) =>
    lessons.some((item) => item.key === "ch" + lab.chapter)
  )
  const idx = available.findIndex((item) => item.id === id)
  const lab = available[idx]
  if (!lab)
    return (
      <div className={css.gallery}>
        {available.map(({ id, chapter, title, question, badge }) => {
          const Icon = icons[id]
          return (
            <a key={id} href={labLink(id)}>
              <div className={css.meta}>
                <Icon size={21} />
                {chapter}장 <span>{badge}</span>
                <ChevronRight size={18} />
              </div>
              <h2>{title}</h2>
              <p>{question}</p>
            </a>
          )
        })}
      </div>
    )
  const prev = available[idx - 1],
    next = available[idx + 1]
  return (
    <section className={css.lab} aria-labelledby="lab-name">
      <nav className={css.nav} aria-label="데이터 실습 탐색">
        {prev && (
          <Tooltip label={prev.title}>
            <a href={labLink(prev.id)}>
              <ChevronLeft size={16} />
              이전
            </a>
          </Tooltip>
        )}
        <a href="/?view=data">
          <ArrowUp size={16} />
          실습 목록
        </a>
        {next && (
          <Tooltip label={next.title}>
            <a href={labLink(next.id)}>
              다음
              <ChevronRight size={16} />
            </a>
          </Tooltip>
        )}
        <a
          className={css.lesson}
          href={readLink("ch" + lab.chapter, lab.anchor)}
        >
          <BookOpen size={16} />
          {lab.chapter}장 본문
        </a>
      </nav>
      <header>
        <h2 id="lab-name">{lab.title}</h2>
        {(lab.chapter === 9 || lab.chapter === 10 || lab.chapter === 11) && (
          <p>{lab.question}</p>
        )}
      </header>
      <Exercise lab={lab} />
    </section>
  )
}
