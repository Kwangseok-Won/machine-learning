"use client"
import { useCallback, useEffect, useMemo, useRef, useState } from "react"
import { Bookmark, CircleAlert, LoaderCircle } from "lucide-react"
import type { Change, Entry, Lesson } from "../lib/model"

export function useStudy() {
  const [entries, setEntries] = useState<Entry[]>([])
  const [ready, setReady] = useState(false)
  const [error, setError] = useState("")
  const [reload, setReload] = useState(0)
  const writes = useRef(new Map<string, Promise<boolean>>())
  useEffect(() => {
    const controller = new AbortController()
    async function load() {
      try {
        const r = await fetch("/api/study", {
          cache: "no-store",
          signal: controller.signal,
        })
        if (!r.ok) throw Error()
        const data = await r.json()
        if (!controller.signal.aborted) {
          setEntries(data.entries)
          setError("")
          setReady(true)
        }
      } catch {
        if (!controller.signal.aborted)
          setError(
            "학습 기록을 불러오지 못했습니다. 읽기와 실습은 계속할 수 있습니다."
          )
      }
    }
    const timer = setTimeout(load, 0)
    function restore(event: PageTransitionEvent) {
      if (event.persisted) void load()
    }
    window.addEventListener("pageshow", restore)
    return () => {
      clearTimeout(timer)
      controller.abort()
      window.removeEventListener("pageshow", restore)
    }
  }, [reload])

  const update = useCallback(
    (key: string, change: Change) => {
      if (!ready) return Promise.resolve(false)
      async function send() {
        try {
          const r = await fetch("/api/study/" + encodeURIComponent(key), {
            method: "PATCH",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(change),
            keepalive: true,
          })
          if (!r.ok) throw Error()
          const entry: Entry = await r.json()
          setEntries((old) => [entry, ...old.filter((e) => e.key !== key)])
          return true
        } catch {
          setError(
            "학습 기록을 저장하지 못했습니다. 연결을 확인한 뒤 다시 저장해 주세요."
          )
          return false
        }
      }
      const queue = writes.current
      const previous = queue.get(key)
      const write = previous ? previous.then(send) : send()
      queue.set(key, write)
      write.finally(() => {
        if (queue.get(key) === write) queue.delete(key)
      })
      return write
    },
    [ready]
  )
  const records = useMemo(
    () => new Map(entries.map((e) => [e.key, e])),
    [entries]
  )
  return {
    entries,
    records,
    ready,
    error,
    update,
    retry: () => setReload((n) => n + 1),
  }
}

export type Study = ReturnType<typeof useStudy>

export function SaveAlert({ study }: { study: Study }) {
  if (!study.error) return null
  return (
    <div className="save-alert" role="alert">
      <CircleAlert size={17} />
      {study.error}
      <button onClick={study.retry}>다시 연결</button>
    </div>
  )
}

export function Star({ item, study }: { item: Lesson; study: Study }) {
  const marked = !!study.records.get(item.key)?.bookmarked
  const [saving, setSaving] = useState(false)
  const action = marked ? "북마크 해제" : "북마크 추가"
  return (
    <button
      className="icon star"
      disabled={!study.ready || saving}
      title={action}
      aria-label={item.title + " " + action}
      aria-pressed={marked}
      onClick={async () => {
        setSaving(true)
        await study.update(item.key, { bookmarked: !marked })
        setSaving(false)
      }}
    >
      {saving ? (
        <LoaderCircle size={19} />
      ) : (
        <Bookmark size={19} fill={marked ? "currentColor" : "none"} />
      )}
    </button>
  )
}
