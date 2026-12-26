import { useEffect, useState, useRef } from "react"
import { ArrowUpRight, Search, X } from "lucide-react"
import { readLink, type Hit } from "../lib/model"

export function SearchBox() {
  const box = useRef<HTMLDialogElement>(null)
  const input = useRef<HTMLInputElement>(null)
  const [query, setQuery] = useState("")
  const [hits, setHits] = useState<Hit[]>([])
  const [status, setStatus] = useState("")
  function open() {
    box.current?.showModal()
    input.current?.select()
  }
  useEffect(() => {
    function key(e: KeyboardEvent) {
      if ((e.metaKey || e.ctrlKey) && e.key.toLowerCase() === "k") {
        e.preventDefault()
        open()
      }
    }
    document.addEventListener("keydown", key)
    return () => document.removeEventListener("keydown", key)
  }, [])
  useEffect(() => {
    const abort = new AbortController()
    setHits([])
    if (!query.trim()) {
      setStatus("")
      return
    }
    setStatus("검색 중입니다.")
    const timer = setTimeout(async () => {
      try {
        const response = await fetch("/search?q=" + encodeURIComponent(query), {
          signal: abort.signal,
        })
        if (!response.ok) throw Error()
        const results: Hit[] = await response.json()
        if (abort.signal.aborted) return
        setHits(results)
        setStatus(results.length ? "" : "일치하는 자료가 없습니다.")
      } catch {
        if (!abort.signal.aborted)
          setStatus("검색하지 못했습니다. 다시 시도해 주세요.")
      }
    }, 160)
    return () => {
      clearTimeout(timer)
      abort.abort()
    }
  }, [query])
  return (
    <>
      <button className="find" aria-label="검색" onClick={open}>
        <Search />
        <span>단원, 교안, 용어 검색</span>
        <kbd>Ctrl K</kbd>
      </button>
      <dialog
        aria-label="자료 검색"
        className="search"
        ref={box}
        onClick={(e) => {
          if (e.target === e.currentTarget) box.current?.close()
        }}
      >
        <div>
          <div className="query">
            <Search />
            <input
              ref={input}
              type="search"
              maxLength={120}
              placeholder="단원, 교안, 용어 검색"
              aria-label="검색어"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === "Escape") {
                  e.preventDefault()
                  box.current?.close()
                }
                if (e.key === "Enter" && !e.nativeEvent.isComposing && hits[0])
                  location.href = readLink(hits[0].key, hits[0].anchor)
              }}
            />
            <button
              className="icon"
              aria-label="검색 닫기"
              onClick={() => box.current?.close()}
            >
              <X />
            </button>
          </div>
          {!query.trim() ? (
            <div className="suggest">
              <b>추천 검색어</b>
              {["기구학", "피드백 제어", "SLAM", "야코비안", "ROS 2"].map(
                (word) => (
                  <button
                    key={word}
                    className="chip"
                    onClick={() => {
                      setQuery(word)
                      input.current?.focus()
                    }}
                  >
                    {word}
                  </button>
                )
              )}
            </div>
          ) : (
            <div className="results" key={query}>
              <p role="status">
                {status ||
                  (hits.length === 60
                    ? "상위 60개 결과"
                    : hits.length + "개 결과")}
              </p>
              {hits.map((hit, i) => (
                <a key={i} href={readLink(hit.key, hit.anchor)}>
                  <div>
                    <b>{hit.title}</b>
                    <p>{hit.detail}</p>
                  </div>
                  <ArrowUpRight size={18} />
                </a>
              ))}
            </div>
          )}
        </div>
      </dialog>
    </>
  )
}
