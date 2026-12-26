import { useMemo } from "react"
import {
  flexRender,
  getCoreRowModel,
  getFilteredRowModel,
  getSortedRowModel,
  useReactTable,
  type ColumnDef,
} from "@tanstack/react-table"
import {
  ArrowDown,
  ArrowUp,
  ArrowUpDown,
  CircleCheck,
  Search,
} from "lucide-react"
import { chapterTitle, resumeLink, type Entry, type Lesson } from "../lib/model"
import { Star, type Study } from "./study"
import { InfoPopover, Tooltip } from "./tooltip"

type RecordRow = { item: Lesson; entry: Entry }
const date = new Intl.DateTimeFormat("ko-KR", {
  dateStyle: "medium",
  timeStyle: "short",
  hourCycle: "h23",
})

function ChapterChart({
  chapters,
  study,
}: {
  chapters: Lesson[]
  study: Study
}) {
  const completed = chapters.filter(
    (item) => study.records.get(item.key)?.completed
  )
  return (
    <section className="chapter-chart" aria-label="장별 읽은 위치">
      <div className="row">
        <div className="row">
          <h2>장별 읽은 위치</h2>
          <InfoPopover label="읽은 위치와 완료 표시">
            막대는 마지막으로 읽은 위치를 나타냅니다. 막대를 누르면 그 장을
            이어서 읽습니다. 끝까지 읽어도 완료 표시는 자동으로 켜지지 않습니다.
            교재 위의 학습 완료 버튼으로 표시합니다.
          </InfoPopover>
        </div>
        <span>
          <CircleCheck size={15} />
          {chapters.length}개 장 중 {completed.length}개 완료
        </span>
      </div>
      <div className="chapter-bars">
        {chapters.map((item) => {
          const entry = study.records.get(item.key)
          const position = entry?.progress ?? 0
          const name = item.chapter + "장 " + chapterTitle(item)
          const label =
            name +
            ", " +
            (entry ? "읽은 위치 " + position + "%" : "기록 없음") +
            (entry?.completed ? ", 완료" : "")
          return (
            <Tooltip key={item.key} label={label}>
              <a href={resumeLink(item, entry)} aria-label={label}>
                <strong>{entry ? position + "%" : ""}</strong>
                <div>
                  <span style={{ height: position + "%" }} />
                </div>
                <span>{item.chapter}장</span>
                {entry?.completed && (
                  <CircleCheck size={14} aria-hidden="true" />
                )}
              </a>
            </Tooltip>
          )
        })}
      </div>
    </section>
  )
}

function columnsFor(study: Study): ColumnDef<RecordRow>[] {
  return [
    {
      id: "title",
      header: "자료",
      accessorFn: ({ item }) => item.title,
      sortingFn: (left, right) =>
        left.original.item.title.localeCompare(
          right.original.item.title,
          "ko",
          { numeric: true }
        ),
      filterFn: ({ original: { item, entry } }, _, value: string) =>
        [
          item.title,
          item.group,
          item.chapter && item.chapter + "장 " + chapterTitle(item),
          entry.note,
        ]
          .filter(Boolean)
          .join(" ")
          .normalize()
          .toLowerCase()
          .includes(value.trim().normalize().toLowerCase()),
      cell: ({
        row: {
          original: { item, entry },
        },
      }) => (
        <>
          <a href={resumeLink(item, entry)}>{item.title}</a>
          {entry.note.trim() && (
            <details>
              <summary>노트 보기</summary>
              <p>{entry.note}</p>
            </details>
          )}
        </>
      ),
    },
    {
      id: "status",
      header: "상태",
      accessorFn: ({ entry }) => entry.completed,
      filterFn: ({ original: { entry } }, _, value) => {
        switch (value) {
          case "reading":
            return !entry.completed
          case "completed":
            return entry.completed
          case "notes":
            return !!entry.note.trim()
          case "bookmarked":
            return entry.bookmarked
          default:
            return true
        }
      },
      cell: ({
        row: {
          original: { entry },
        },
      }) =>
        entry.completed ? (
          <span className="record-done">
            <CircleCheck size={15} />
            완료
          </span>
        ) : (
          "미완료"
        ),
    },
    {
      id: "progress",
      header: "읽은 위치",
      accessorFn: ({ entry }) => entry.progress,
      cell: ({
        row: {
          original: { entry },
        },
      }) => (
        <div className="record-position">
          <span className="meter">
            <span style={{ width: entry.progress + "%" }} />
          </span>
          {entry.progress}%
        </div>
      ),
    },
    {
      id: "date",
      header: "최근 변경",
      accessorFn: ({ entry }) => Date.parse(entry.updated_at),
      cell: ({
        row: {
          original: { entry },
        },
      }) => (
        <time dateTime={entry.updated_at}>
          {date.format(new Date(entry.updated_at))}
        </time>
      ),
    },
    {
      id: "saved",
      header: "북마크",
      accessorFn: ({ entry }) => entry.bookmarked,
      cell: ({
        row: {
          original: { item },
        },
      }) => <Star study={study} item={item} />,
    },
  ]
}

export default function Records({
  items,
  chapters,
  study,
}: {
  items: Lesson[]
  chapters: Lesson[]
  study: Study
}) {
  const data = useMemo(
    () =>
      items.flatMap((item) => {
        const entry = study.records.get(item.key)
        return entry ? [{ item, entry }] : []
      }),
    [items, study.records]
  )
  const columns = useMemo(() => columnsFor(study), [study])
  const table = useReactTable({
    data,
    columns,
    getRowId: ({ entry }) => entry.key,
    initialState: { sorting: [{ id: "date", desc: true }] },
    enableSortingRemoval: false,
    enableMultiSort: false,
    getCoreRowModel: getCoreRowModel(),
    getFilteredRowModel: getFilteredRowModel(),
    getSortedRowModel: getSortedRowModel(),
  })
  const title = table.getColumn("title")!
  const status = table.getColumn("status")!
  const rows = table.getRowModel().rows
  return (
    <>
      <ChapterChart chapters={chapters} study={study} />
      <div className="record-tools">
        <h2>
          학습 기록 <small aria-live="polite">{rows.length}개</small>
        </h2>
        <label>
          <Search size={17} />
          <input
            type="search"
            aria-label="학습 기록 검색"
            placeholder="자료명, 노트 검색"
            value={String(title.getFilterValue() ?? "")}
            onChange={(e) => title.setFilterValue(e.target.value)}
          />
        </label>
        <select
          aria-label="학습 상태"
          value={String(status.getFilterValue() ?? "all")}
          onChange={(e) =>
            status.setFilterValue(
              e.target.value === "all" ? undefined : e.target.value
            )
          }
        >
          <option value="all">전체 기록</option>
          <option value="reading">미완료</option>
          <option value="completed">완료</option>
          <option value="bookmarked">북마크</option>
          <option value="notes">노트 있음</option>
        </select>
      </div>
      <table className="record-table" aria-label="학습 기록">
        <thead>
          {table.getHeaderGroups().map((group) => (
            <tr key={group.id}>
              {group.headers.map(({ id, column }) => {
                const order = column.getIsSorted()
                const Icon =
                  order === "asc"
                    ? ArrowUp
                    : order === "desc"
                      ? ArrowDown
                      : ArrowUpDown
                return (
                  <th
                    key={id}
                    scope="col"
                    data-field={id}
                    aria-sort={
                      order === "asc"
                        ? "ascending"
                        : order === "desc"
                          ? "descending"
                          : "none"
                    }
                  >
                    <button onClick={column.getToggleSortingHandler()}>
                      {column.columnDef.header as string}
                      <Icon size={14} aria-hidden="true" />
                    </button>
                  </th>
                )
              })}
            </tr>
          ))}
        </thead>
        <tbody>
          {rows.map((row) => (
            <tr key={row.id}>
              {row.getVisibleCells().map((cell) => (
                <td key={cell.id} data-field={cell.column.id}>
                  {flexRender(cell.column.columnDef.cell, cell.getContext())}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
      {!rows.length && (
        <p className="record-empty" role="status">
          조건에 맞는 기록이 없습니다.{" "}
          <button onClick={() => table.resetColumnFilters()}>
            필터 초기화
          </button>
        </p>
      )}
    </>
  )
}
