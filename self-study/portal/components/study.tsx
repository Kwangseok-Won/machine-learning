"use client"
import { useCallback, useEffect, useMemo, useRef, useState } from "react"
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query"
import { Bookmark, CircleAlert, LoaderCircle } from "lucide-react"
import type { Change, Entry, Lesson } from "../lib/model"
import { Tooltip } from "./tooltip"
import { getStudy, updateStudy, StudyError } from "../lib/study_api"

const historyKey = ["study"] as const
const empty: Entry[] = []

export function useStudy() {
  const client = useQueryClient()
  const [writeError, setWriteError] = useState("")
  const writes = useRef(new Map<string, Promise<boolean>>())
  const { data, isError, refetch } = useQuery({
    queryKey: historyKey,
    queryFn: ({ signal }) => getStudy(signal),
    // Avoid replacing an in-progress edit with a stale snapshot.
    refetchOnWindowFocus: () => writes.current.size === 0,
  })
  const ready = data !== undefined
  const entries = data ?? empty
  const { mutateAsync } = useMutation({
    mutationFn: ({ key, change }: { key: string; change: Change }) =>
      updateStudy(key, change),
    onSuccess: async (entry) => {
      await client.cancelQueries({ queryKey: historyKey })
      client.setQueryData<Entry[]>(historyKey, (old = []) => [
        entry,
        ...old.filter((e) => e.key !== entry.key),
      ])
    },
  })
  useEffect(() => {
    function restore(event: PageTransitionEvent) {
      if (event.persisted) void refetch()
    }
    window.addEventListener("pageshow", restore)
    return () => window.removeEventListener("pageshow", restore)
  }, [refetch])

  const update = useCallback(
    (key: string, change: Change) => {
      if (!ready) return Promise.resolve(false)
      async function send() {
        try {
          await mutateAsync({ key, change })
          return true
        } catch (error) {
          setWriteError(
            error instanceof StudyError && error.status === 422
              ? "저장할 내용을 확인해 주세요. 노트는 5,000자까지 쓸 수 있습니다."
              : "학습 기록을 저장하지 못했습니다. 연결을 확인한 뒤 다시 저장해 주세요."
          )
          return false
        }
      }
      // Serialize writes to the same lesson. Different lessons can save in parallel.
      const queue = writes.current
      const previous = queue.get(key)
      const write = previous ? previous.then(send) : send()
      queue.set(key, write)
      write.finally(() => {
        if (queue.get(key) === write) queue.delete(key)
      })
      return write
    },
    [ready, mutateAsync]
  )
  const records = useMemo(
    () => new Map(entries.map((e) => [e.key, e])),
    [entries]
  )
  return {
    entries,
    records,
    ready,
    update,
    error: isError
      ? "학습 기록을 불러오지 못했습니다. 읽기와 실습은 계속할 수 있습니다."
      : writeError,
    retry: () => {
      setWriteError("")
      void refetch()
    },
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
    <Tooltip label={action}>
      <button
        className="icon star"
        disabled={!study.ready || saving}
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
    </Tooltip>
  )
}
