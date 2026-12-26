"use client"
import { useEffect, useRef, useState } from "react"
import {
  ArrowLeft,
  CheckCircle2,
  Circle,
  CodeXml,
  ExternalLink,
  NotebookPen,
  X,
} from "lucide-react"
import { readLink, type Lesson } from "../lib/model"
import { SaveAlert, Star, useStudy, type Study } from "./study"

function Notes({
  item,
  study,
  close,
  drafts,
}: {
  item: Lesson
  study: Study
  close: () => void
  drafts: Map<string, string>
}) {
  const saved = study.records.get(item.key)?.note ?? ""
  const [note, setNote] = useState(drafts.get(item.key) ?? saved)
  const [saving, setSaving] = useState(false)
  const changed = note !== saved
  return (
    <aside className="notes">
      <div className="row">
        <h2>학습 노트</h2>
        <button className="icon" aria-label="노트 닫기" onClick={close}>
          <X />
        </button>
      </div>
      <p>{item.title}</p>
      <textarea
        autoFocus
        aria-label="학습 노트"
        value={note}
        maxLength={5000}
        placeholder="기억할 내용이나 궁금한 점을 적어 보세요."
        onChange={(e) => {
          setNote(e.target.value)
          if (e.target.value === saved) drafts.delete(item.key)
          else drafts.set(item.key, e.target.value)
        }}
      />
      <small role="status">
        {changed ? "저장 전" : saved ? "저장됨" : ""} {note.length} / 5000
      </small>
      <button
        className="primary"
        disabled={!changed || saving || !study.ready}
        onClick={async () => {
          setSaving(true)
          const ok = await study.update(item.key, { note })
          if (ok && drafts.get(item.key) === note) drafts.delete(item.key)
          setSaving(false)
        }}
      >
        {saving ? "저장 중" : "노트 저장"}
      </button>
    </aside>
  )
}

// The existing pages own their DOM, widgets and relative links. Follow in-frame
// navigation and keep the outer URL shareable without reloading the lesson.
export function Reader({
  initialKey,
  lessons,
}: {
  initialKey: string
  lessons: Lesson[]
}) {
  const study = useStudy()
  const [item, setItem] = useState(() =>
    lessons.find((p) => p.key === initialKey)!
  )
  const [source, setSource] = useState("")
  const [link, setLink] = useState("")
  const [notes, setNotes] = useState(false)
  const [drafts] = useState(() => new Map<string, string>())
  const frame = useRef<HTMLIFrameElement>(null)
  const complete = !!study.records.get(item.key)?.completed
  const [saving, setSaving] = useState(false)
  const { ready, error, update } = study
  const records = useRef(study.records)
  useEffect(() => {
    records.current = study.records
  }, [study.records])

  useEffect(() => {
    if (source || (!ready && !error)) return
    const anchor = records.current.get(initialKey)?.anchor
    const hash =
      location.hash || (anchor ? "#" + encodeURIComponent(anchor) : "")
    setSource("/course/" + item.path + hash)
  }, [ready, error, source, item, initialKey])

  useEffect(() => {
    const element = frame.current
    if (!source || !element) return
    function warn(e: BeforeUnloadEvent) {
      if (drafts.size) e.preventDefault()
    }
    window.addEventListener("beforeunload", warn)
    let detach = () => {}
    function connect() {
      detach()
      const child = element?.contentWindow
      if (!child || !element?.contentDocument) return
      const doc = child.document
      const current = lessons.find(
        (p) => "/course/" + p.path === child.location.pathname
      )
      if (!current) return
      setItem(current)
      document.title = current.title + " | 로봇 수업 자습서"
      const key = current.key
      let anchor = ""
      let last = ""
      let timer: number | undefined
      function sync() {
        if (!child) return
        try {
          anchor = decodeURIComponent(child.location.hash.slice(1)).slice(
            0,
            512
          )
        } catch {
          anchor = ""
        }
        window.history.replaceState(null, "", readLink(key, anchor))
        setLink(child.location.pathname + child.location.hash)
      }
      const openCode = new URLSearchParams(location.search).has("code")
      sync()
      if (current.pages && openCode) {
        const example = doc
          .getElementById(anchor)
          ?.querySelector<HTMLDetailsElement>(".dk-code")
        if (example) example.open = true
      }
      const stored = records.current.get(key)
      if (!anchor && stored?.progress && !stored.anchor && !child.scrollY) {
        child.scrollTo(
          0,
          Math.round(
            (stored.progress / 100) *
              (doc.documentElement.scrollHeight - child.innerHeight)
          )
        )
      }
      const sections = doc.querySelectorAll<HTMLElement>(
        "article[id],section[id],h2[id],h3[id],.dk-slide[id]"
      )
      function save() {
        if (!child || !ready || child.document !== doc) return
        const distance = doc.documentElement.scrollHeight - child.innerHeight
        const progress =
          distance > 0
            ? Math.max(
                0,
                Math.min(100, Math.round((child.scrollY / distance) * 100))
              )
            : 0
        let nearest = ""
        for (const section of sections) {
          const rect = section.getBoundingClientRect()
          if (rect.top > 135) break
          if (rect.height) nearest = section.id
        }
        const target =
          anchor &&
          Math.abs(
            doc.getElementById(anchor)?.getBoundingClientRect().top ?? Infinity
          ) < 180
            ? anchor
            : nearest
        const value = progress + "#" + target
        if (value === last) return
        last = value
        void update(key, { anchor: target.slice(0, 512), progress })
      }
      const changed = () => {
        clearTimeout(timer)
        timer = window.setTimeout(save, 480)
      }
      const hash = () => {
        sync()
        changed()
      }
      const flush = () => {
        clearTimeout(timer)
        save()
      }
      child.addEventListener("hashchange", hash)
      child.addEventListener("scroll", changed, { passive: true })
      child.addEventListener("pagehide", flush)
      window.addEventListener("pagehide", flush)
      changed()
      detach = () => {
        clearTimeout(timer)
        child.removeEventListener("scroll", changed)
        child.removeEventListener("hashchange", hash)
        child.removeEventListener("pagehide", flush)
        window.removeEventListener("pagehide", flush)
      }
    }
    element.addEventListener("load", connect)
    if (element.contentDocument?.readyState === "complete") connect()
    return () => {
      detach()
      element.removeEventListener("load", connect)
      window.removeEventListener("beforeunload", warn)
    }
  }, [source, lessons, ready, update, drafts])
  return (
    <main className="reader">
      <header className="reader-head">
        <a className="icon" href="/" aria-label="학습 홈으로">
          <ArrowLeft />
        </a>
        <h1>{item.title}</h1>
        {item.key === "day2" && (
          <a className="action" href="/read/runner" title="Python 실습">
            <CodeXml />
            <span>Python 실습</span>
          </a>
        )}
        <button
          className="action"
          disabled={!ready || saving}
          aria-label="학습 완료"
          aria-pressed={complete}
          onClick={async () => {
            setSaving(true)
            await update(item.key, { completed: !complete })
            setSaving(false)
          }}
        >
          {complete ? <CheckCircle2 /> : <Circle />}
          <span>{complete ? "완료됨" : "학습 완료"}</span>
        </button>
        <Star study={study} item={item} />
        <button
          className="action"
          disabled={!ready}
          aria-label="학습 노트"
          aria-pressed={notes}
          onClick={() => setNotes(!notes)}
        >
          <NotebookPen />
          <span>노트</span>
        </button>
        {link && (
          <a
            className="icon"
            href={link}
            title="원본 새 탭에서 열기"
            aria-label="원본 새 탭에서 열기"
            target="_blank"
            rel="noopener"
          >
            <ExternalLink size={18} />
          </a>
        )}
      </header>
      <SaveAlert study={study} />
      <div className="reading">
        {source ? (
          <iframe
            ref={frame}
            title={item.title}
            src={source}
            allow="fullscreen"
          />
        ) : (
          <p role="status">교재를 여는 중입니다.</p>
        )}
        {notes && (
          <Notes
            key={item.key}
            item={item}
            study={study}
            close={() => setNotes(false)}
            drafts={drafts}
          />
        )}
      </div>
    </main>
  )
}
