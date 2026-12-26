import { readFileSync } from "node:fs"
import { resolve } from "node:path"
import { dataLabs } from "./data_labs.ts"
import type { Hit, Lesson, Activity } from "./model.ts"

type Page = Lesson & {
  label: string
  joined: boolean
  site_path: string
  keywords: string[]
}
type Section = { id: string; heading: string; level: number }
type Deck = { id: string; title: string; pages: string[] }
type ByKey<T> = Record<string, T>
type Plan = {
  pages: ByKey<boolean>
  decks: ByKey<boolean>
  guide: boolean
  summaries: { key: string; new: string }[]
}

type Example = {
  language: string
  code: string
  source?: { rewrites?: string[] }
}

// Keep the six paths literal for Next.js file tracing. Only public entries
// from these indexes may reach the browser.
export function loadCatalog() {
  const plan: Plan = JSON.parse(
    readFileSync(resolve(process.cwd(), "../site/public.json"), "utf8")
  )
  const { pages }: { pages: Page[] } = JSON.parse(
    readFileSync(resolve(process.cwd(), "../site/pages.json"), "utf8")
  )
  const anchors: ByKey<{ anchors: Section[] }> = JSON.parse(
    readFileSync(resolve(process.cwd(), "../site/anchors.json"), "utf8")
  )
  const { decks }: { decks: Deck[] } = JSON.parse(
    readFileSync(
      resolve(process.cwd(), "../site/out/decks/search.json"),
      "utf8"
    )
  )
  const figures: ByKey<ByKey<{ title: string }>> = JSON.parse(
    readFileSync(resolve(process.cwd(), "../decks/figures.json"), "utf8")
  )
  const examples: ByKey<ByKey<Example>> = JSON.parse(
    readFileSync(resolve(process.cwd(), "../decks/examples.json"), "utf8")
  )
  const lessons: Lesson[] = []
  const activities: Activity[] = []
  const rows: Array<Hit & { text: string; rank: number }> = []
  const add = (
    key: string,
    title: string,
    detail: string,
    anchor = "",
    rank = 0,
    keywords = ""
  ) => {
    rows.push({
      key,
      title,
      detail,
      anchor,
      rank,
      text: normalize([title, detail, keywords].join(" ")),
    })
  }

  for (const page of pages) {
    const { key, title, group } = page
    const guide = key === "guide"
    if (!(guide ? plan.guide : page.joined && plan.pages[key])) continue
    const summary = guide
      ? "파이썬으로 문제를 풀고 힌트와 연습 문항으로 복습합니다."
      : (plan.summaries.find((change) => change.key === key)?.new ??
        page.summary)
    const chapter = Number(page.label.match(/^(\d+)장 /)?.[1])
    lessons.push({
      key,
      title,
      group,
      summary,
      path: guide ? "guide/index.html" : page.site_path,
      ...(chapter ? { chapter } : {}),
    })
    add(key, title, summary, "", 0, [page.label, ...page.keywords].join(" "))
    if (chapter)
      add(
        key,
        chapter + "장 Python 실습",
        title,
        "python-practice",
        1,
        "파이썬 Pyodide"
      )
    const headings = new Set<string>()
    for (const { id, heading, level } of anchors[key]?.anchors ?? []) {
      if (!heading || !level || headings.has(heading)) continue
      headings.add(heading)
      add(key, heading, title, id, 1)
    }
  }
  for (const lab of dataLabs) {
    if (lessons.some((item) => item.key === "ch" + lab.chapter))
      add(
        "lab-" + lab.id,
        lab.title,
        lab.chapter + "장 데이터 실습 · " + lab.question,
        "",
        0,
        "D3.js " + lab.badge + " " + lab.tags
      )
  }
  if (plan.pages.day2) {
    const runner = {
      key: "runner",
      title: "기구학 Python 실습",
      group: "실습",
      path: "runner/index.html",
      summary:
        "3장 예제를 편집하고 브라우저에서 실행합니다. NumPy와 Matplotlib을 사용합니다.",
    }
    lessons.push(runner)
    add(runner.key, runner.title, runner.summary, "", 0, "Pyodide")
  }

  for (const deck of decks) {
    if (!plan.decks[deck.id]) continue
    const { id, title, pages } = deck
    const key = "deck-" + id
    const scenes = Object.keys(figures[id] ?? {}).length
    const code = Object.keys(examples[id] ?? {}).length
    const summary =
      pages.length +
      "쪽" +
      (scenes ? " · 3D 실습 " + scenes + "개" : "") +
      (code ? " · 코드 예제 " + code + "개" : "")
    lessons.push({
      key,
      title,
      group: "강의 교안",
      path: "decks/" + id + "/index.html",
      summary,
      pages: pages.length,
      scenes,
      examples: code,
    })
    add(key, title, summary)
    pages.forEach((text, i) => {
      const number = i + 1
      const figure = figures[id]?.[number]
      const example = examples[id]?.[number]
      const slide = { key, page: number, deck: title }
      if (figure) activities.push({ ...slide, label: figure.title, kind: "3D" })
      if (example) {
        const file = example.source?.rewrites?.[0]?.split("/").pop()
        activities.push({
          ...slide,
          label: file ?? example.code.split("\n")[0].slice(0, 80),
          kind: example.language,
        })
      }
      const detail = text.replace(/\s+/g, " ").trim()
      add(
        key,
        title + " · " + number + "쪽",
        detail,
        "p" + number,
        2,
        [figure?.title, example?.language, example?.code].join(" ")
      )
    })
  }
  function search(query: string, limit = 60): Hit[] {
    const needle = normalize(query)
    if (!needle) return []
    const words = needle.split(" ")
    const hits = rows.filter((row) =>
      words.every((word) => row.text.includes(word))
    )
    hits.sort(
      (a, b) =>
        a.rank - b.rank ||
        Number(normalize(b.title).includes(needle)) -
          Number(normalize(a.title).includes(needle))
    )
    return hits.slice(0, limit).map(({ key, title, anchor, detail }) => {
      const start = Math.max(0, normalize(detail).indexOf(words[0]) - 32)
      return {
        key,
        title,
        anchor,
        detail:
          (start ? "…" : "") +
          detail.slice(start, start + 132) +
          (detail.length > start + 132 ? "…" : ""),
      }
    })
  }
  return { lessons, search, activities }
}

function normalize(text: string) {
  return text.normalize("NFC").toLowerCase().trim().replace(/\s+/g, " ")
}
export const catalog = loadCatalog()
