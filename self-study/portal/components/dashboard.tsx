"use client"

import dynamic from "next/dynamic"
import { useEffect, useState } from "react"
import {
  ArrowRight,
  BookOpen,
  Bookmark,
  Box,
  Braces,
  ChartNoAxesCombined,
  ChevronRight,
  CircleCheck,
  ClipboardCheck,
  CodeXml,
  FlaskConical,
  FolderOpen,
  GraduationCap,
  History,
  House,
  LibraryBig,
  ListTree,
  Menu,
  NotebookPen,
  Palette,
  Presentation,
  Rotate3d,
  RotateCcw,
  Sun,
  X,
  type LucideIcon,
} from "lucide-react"
import {
  chapterTitle,
  nextUp,
  readLink,
  resumeLink,
  type Lesson,
  type Activity,
} from "../lib/model"
import { SaveAlert, Star, type Study, useStudy } from "./study"
import { ChapterArt } from "./art"
import { SearchBox } from "./search"
import { themes, useTheme } from "./theme"
import { Tooltip } from "./tooltip"

const DataLabs = dynamic(() => import("./data_labs"), {
  loading: () => <p role="status">데이터 실습을 여는 중입니다.</p>,
})
const Arm = dynamic(() => import("./arm"), {
  ssr: false,
  loading: () => <div className="arm-poster" />,
})
const Records = dynamic(() => import("./records"), {
  loading: () => <p role="status">학습 기록을 여는 중입니다.</p>,
})
type NavItem = [string, string, LucideIcon]
const groups: { title: string; items: NavItem[] }[] = [
  {
    title: "학습",
    items: [
      ["home", "학습 홈", House],
      ["chapters", "장별 자습", BookOpen],
      ["decks", "강의 교안", Presentation],
      ["labs", "실습실", FlaskConical],
      ["data", "데이터 실습", ChartNoAxesCombined],
    ],
  },
  {
    title: "자료실",
    items: [
      ["read/index", "수업 색인", ListTree],
      ["read/glossary", "용어집", LibraryBig],
      ["resources", "참고 자료", FolderOpen],
      ["exams", "시험 대비", GraduationCap],
    ],
  },
  {
    title: "내 학습",
    items: [
      ["recent", "최근 학습", History],
      ["saved", "북마크", Bookmark],
      ["notes", "학습 노트", NotebookPen],
    ],
  },
]
const nav = groups.flatMap((g) => g.items)
const pad = (n: number) => String(n).padStart(2, "0")
const viewLink = (key: string) =>
  key.startsWith("read/") ? "/" + key : key === "home" ? "/" : "/?view=" + key

function Hero({ lessons, study }: { lessons: Lesson[]; study: Study }) {
  const item = nextUp(lessons, study.entries)
  const record = study.records.get(item.key)
  const [angle, setAngle] = useState(0)
  const [active, setActive] = useState(false)
  return (
    <section className="hero">
      <div className="hero-copy">
        <div className="eyebrow">
          {item.chapter ? "CHAPTER " + pad(item.chapter) : item.group}
        </div>
        <h2>{chapterTitle(item)}</h2>
        <p>{item.summary.split(/(?<=다\.) /)[0]}</p>
        <a className="primary" href={resumeLink(item, record)}>
          {record ? "이어서 학습하기" : "학습 시작하기"}
          <ArrowRight size={18} />
        </a>
      </div>
      <div className="stage">
        <div className="model">
          <Arm angle={angle} onAngle={setAngle} onReady={setActive} />
        </div>
        {active && (
          <div className="dial">
            <Rotate3d size={17} aria-hidden="true" />
            <div className="angle-scale">
              <input
                type="range"
                min={-60}
                max={60}
                step={1}
                aria-label="로봇 팔 회전각"
                value={angle}
                onChange={(e) => setAngle(Number(e.target.value))}
              />
              <div className="angle-ticks" aria-hidden="true">
                <span>−60°</span>
                <span>0°</span>
                <span>60°</span>
              </div>
            </div>
            <output>{angle}°</output>
            <Tooltip label="회전각 초기화">
              <button
                className="icon"
                aria-label="회전각 초기화"
                onClick={() => setAngle(0)}
              >
                <RotateCcw size={15} />
              </button>
            </Tooltip>
          </div>
        )}
      </div>
    </section>
  )
}

function SectionTitle({ view }: { view: string }) {
  return (
    <div className="row section-title">
      <h2>{nav.find((item) => item[0] === view)?.[1]}</h2>
      <a href={viewLink(view)}>
        전체 보기
        <ChevronRight size={16} />
      </a>
    </div>
  )
}

function Chapters({ items, study }: { items: Lesson[]; study: Study }) {
  return (
    <div className="chapters">
      {items.map((item) => {
        const entry = study.records.get(item.key)
        return (
          <article key={item.key} className="chapter">
            <a href={resumeLink(item, entry)}>
              <ChapterArt chapter={item.chapter!} />
              <div className="caption">
                <div className="eyebrow">CHAPTER {pad(item.chapter!)}</div>
                <h3>{chapterTitle(item)}</h3>
                <div className="meter">
                  <div
                    style={{
                      width:
                        (entry?.completed ? 100 : (entry?.progress ?? 0)) + "%",
                    }}
                  />
                </div>
                <small>
                  {entry?.completed
                    ? "학습 완료"
                    : entry?.progress
                      ? entry.progress + "% 읽음"
                      : "시작 전"}
                </small>
              </div>
            </a>
            <Star item={item} study={study} />
          </article>
        )
      })}
    </div>
  )
}

function List({
  items,
  study,
  notes = false,
  practice = false,
}: {
  items: Lesson[]
  study: Study
  notes?: boolean
  practice?: boolean
}) {
  return (
    <div className="list">
      {items.map((item) => {
        const entry = study.records.get(item.key)
        const Icon = practice
          ? CodeXml
          : item.pages
            ? Presentation
            : item.key === "runner"
              ? Braces
              : item.key === "labcopy"
                ? Box
                : item.group === "시험 대비"
                  ? ClipboardCheck
                  : item.group === "연습"
                    ? CodeXml
                    : BookOpen
        return (
          <article key={item.key}>
            <a
              href={
                practice
                  ? readLink(item.key, "python-practice")
                  : resumeLink(item, entry)
              }
            >
              <div className="badge">
                <Icon size={22} />
              </div>
              <div>
                <h3>
                  {practice
                    ? item.chapter + "장 " + chapterTitle(item)
                    : item.title}
                  {entry?.completed && (
                    <CircleCheck size={18} aria-label="학습 완료" />
                  )}
                </h3>
                <p>{notes ? entry?.note : item.summary}</p>
              </div>
            </a>
            <Star item={item} study={study} />
          </article>
        )
      })}
    </div>
  )
}

function Collection({
  view,
  lessons,
  study,
  activities,
}: {
  view: string
  lessons: Lesson[]
  study: Study
  activities: Activity[]
}) {
  const [chip, setChip] = useState(view === "labs" ? "실습 자료" : "전체")
  const chapters = lessons.filter((item) => item.chapter)
  const labs = ["runner", "labcopy", "guide", "trainer", "notebooks"]
    .map((key) => lessons.find((l) => l.key === key))
    .filter((item) => !!item)
  if (view === "home")
    return (
      <>
        <Hero study={study} lessons={lessons} />
        <SectionTitle view="chapters" />
        <Chapters items={chapters.slice(0, 3)} study={study} />
        <SectionTitle view="labs" />
        <List items={labs.slice(0, 3)} study={study} />
      </>
    )
  if (view === "chapters")
    return (
      <>
        <Chapters items={chapters} study={study} />
        <h2 className="section-title">그림 풀이</h2>
        <List
          items={lessons.filter(
            (item) => !item.chapter && item.group === "장별 자습"
          )}
          study={study}
        />
      </>
    )
  let items: Lesson[]
  let filters: string[] = []
  if (view === "decks") {
    filters = ["전체", "3D 실습", "코드 예제"]
    items = lessons.filter(
      (item) =>
        item.pages &&
        (chip === "전체" || (chip === "3D 실습" ? item.scenes : item.examples))
    )
  } else if (view === "labs") {
    filters = ["실습 자료", "장별 Python 실습", "3D 실습", "코드 예제"]
    items =
      chip === "장별 Python 실습"
        ? chapters
        : labs.concat(
            lessons.filter(
              (item) => item.group === "연습" && !labs.includes(item)
            )
          )
  } else if (view === "resources") {
    filters = ["전체", "참고 자료", "수학 기초", "팀프로젝트"]
    items = lessons.filter(
      (item) =>
        filters.includes(item.group) && (chip === "전체" || chip === item.group)
    )
  } else if (view === "exams") {
    items = lessons.filter((item) => item.group === "시험 대비")
  } else {
    if (!study.ready) return null
    items = study.entries
      .filter((e) =>
        view === "saved"
          ? e.bookmarked
          : view === "notes"
            ? e.note.trim()
            : true
      )
      .map((e) => lessons.find((item) => item.key === e.key))
      .filter((item) => !!item)
  }
  const selected = activities.filter((a) =>
    chip === "3D 실습" ? a.kind === "3D" : a.kind !== "3D"
  )
  const exercises =
    view === "labs" && (chip === "3D 실습" || chip === "코드 예제")
  if (!items.length)
    return (
      <div className="empty">
        <BookOpen size={34} />
        <h2>
          {view === "notes"
            ? "작성한 노트가 없습니다."
            : view === "saved"
              ? "북마크한 자료가 없습니다."
              : "최근 학습 기록이 없습니다."}
        </h2>
        <p>
          {view === "notes"
            ? "교재 상단의 노트 버튼을 눌러 기록을 남겨 보세요."
            : view === "saved"
              ? "다시 볼 자료의 북마크 아이콘을 눌러 보세요."
              : "공부한 자료가 여기에 표시됩니다."}
        </p>
        <a className="primary" href={viewLink("chapters")}>
          장별 자습
          <ArrowRight size={17} />
        </a>
      </div>
    )
  if (view === "recent")
    return <Records chapters={chapters} items={items} study={study} />
  return (
    <>
      {filters.length > 0 && (
        <div className="filters">
          {filters.map((filter) => (
            <button
              key={filter}
              className="chip"
              onClick={() => setChip(filter)}
              aria-pressed={chip === filter}
            >
              {filter}
            </button>
          ))}
          {view === "labs" && (
            <a className="chip" href={viewLink("data")}>
              데이터 실습 <ChevronRight size={15} />
            </a>
          )}
          <span>{exercises ? selected.length : items.length}개</span>
        </div>
      )}
      {exercises ? (
        <div className="list">
          {selected.map((activity) => {
            const figure = activity.kind === "3D"
            return (
              <article key={activity.key + activity.page}>
                <a
                  href={
                    "/read/" +
                    activity.key +
                    (figure ? "" : "?code=1") +
                    "#p" +
                    activity.page
                  }
                >
                  <div className="badge">{figure ? <Box /> : <CodeXml />}</div>
                  <div>
                    <h3>{activity.label}</h3>
                    <p>
                      {activity.kind} · {activity.deck} · {activity.page}쪽
                    </p>
                  </div>
                </a>
                <ChevronRight size={18} />
              </article>
            )
          })}
        </div>
      ) : (
        <List
          items={items}
          study={study}
          notes={view === "notes"}
          practice={chip === "장별 Python 실습"}
        />
      )}
    </>
  )
}

export function Dashboard({
  lab,
  lessons,
  view,
  activities,
}: {
  lessons: Lesson[]
  lab?: string
  view: string
  activities: Activity[]
}) {
  const study = useStudy()
  const [menu, setMenu] = useState(false)
  const { theme, dark, palette, choose, brightness, adjustBrightness } =
    useTheme()
  const current =
    nav.find(([id]) => id === view && !id.startsWith("read/")) ?? nav[0]
  const chapters = lessons.filter((item) => item.chapter)
  const completed = chapters.filter(
    (item) => study.records.get(item.key)?.completed
  ).length
  useEffect(() => {
    function close(event: KeyboardEvent) {
      if (event.key === "Escape") setMenu(false)
    }
    document.addEventListener("keydown", close)
    return () => document.removeEventListener("keydown", close)
  }, [])
  return (
    <div
      className={"portal" + (dark ? " dark" : "") + (menu ? " open" : "")}
      data-palette={palette}
    >
      {menu && (
        <button
          className="scrim"
          aria-label="메뉴 닫기"
          onClick={() => setMenu(false)}
        />
      )}
      <aside className="sidebar">
        <div className="row">
          <a className="brand" href="/">
            <img src="/icon.svg" width={36} height={36} alt="" />
            로봇 자습서
          </a>
          <button
            className="mobile icon"
            aria-label="닫기"
            onClick={() => setMenu(false)}
          >
            <X />
          </button>
        </div>
        <nav aria-label="학습 메뉴">
          {groups.map((group) => (
            <div key={group.title}>
              <h2>{group.title}</h2>
              {group.items.map(([key, title, Icon]) => (
                <a
                  key={key}
                  href={viewLink(key)}
                  aria-current={current[0] === key ? "page" : undefined}
                >
                  <Icon />
                  {title}
                </a>
              ))}
            </div>
          ))}
        </nav>
        <div className="total">
          <div className="row">
            학습 진행률<b>{Math.round((100 * completed) / chapters.length)}%</b>
          </div>
          <div className="meter">
            <div style={{ width: (100 * completed) / chapters.length + "%" }} />
          </div>
          <small>
            전체 {chapters.length}개 장 중 {completed}개 완료
          </small>
        </div>
      </aside>
      <main className="workspace">
        <header className="top">
          <button
            className="mobile icon"
            aria-label="메뉴 열기"
            onClick={() => setMenu(true)}
          >
            <Menu />
          </button>
          <h1>{current[1]}</h1>
          <SearchBox />
          <label className="theme" title={`테마 · ${themes[theme]}`}>
            <Palette aria-hidden="true" />
            <select
              name="theme"
              aria-label="테마"
              value={theme}
              onChange={(event) => choose(event.target.value)}
            >
              {Object.entries(themes).map(([value, label]) => (
                <option key={value} value={value}>
                  {label}
                </option>
              ))}
            </select>
          </label>
          <button
            type="button"
            className="icon brightness-toggle"
            aria-label="밝기 조절"
            title={`밝기 조절 · ${brightness}%`}
            popoverTarget="brightness-panel"
          >
            <Sun size={21} aria-hidden="true" />
          </button>
          <div
            id="brightness-panel"
            popover="auto"
            onToggle={(event) => {
              if (event.newState === "open")
                event.currentTarget
                  .querySelector("input")
                  ?.focus({ preventScroll: true })
            }}
          >
            <div className="row">
              <label htmlFor="brightness">화면 밝기</label>
              <b>{brightness}%</b>
              <button
                type="button"
                aria-label="밝기 100%로 복원"
                onClick={() => adjustBrightness(100)}
              >
                기본값
              </button>
            </div>
            <input
              id="brightness"
              name="brightness"
              type="range"
              min={50}
              max={125}
              step={5}
              value={brightness}
              aria-valuetext={`${brightness}%`}
              onChange={(event) => adjustBrightness(event.target.valueAsNumber)}
            />
          </div>
        </header>
        <SaveAlert study={study} />
        {current[0] === "data" ? (
          <DataLabs id={lab} lessons={lessons} />
        ) : (
          <Collection
            activities={activities}
            view={current[0]}
            lessons={lessons}
            study={study}
          />
        )}
      </main>
    </div>
  )
}
