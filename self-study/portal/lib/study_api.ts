import { z } from "zod"
import {
  zGetStudyResponse,
  zProblem,
  zUpdateStudyBody,
  zUpdateStudyPath,
  zUpdateStudyResponse,
} from "./generated/zod.gen.ts"
import type { Change, Entry } from "./model.ts"

export class StudyError extends Error {
  readonly status: number
  constructor(status: number) {
    super("Study request failed")
    this.status = status
  }
}

// The generator emits optional fields but does not enforce minProperties.
const updateBody = zUpdateStudyBody
  .strict()
  .refine((value) => Object.values(value).some((field) => field !== undefined))

async function validated<T>(
  response: Response,
  schema: z.ZodType<T>
): Promise<T> {
  const media = response.headers.get("content-type")?.split(";")[0].trim()
  const value: unknown = await response.json().catch(() => null)
  if (!response.ok) {
    const problem =
      media === "application/problem+json" && zProblem.safeParse(value)
    // Do not render or propagate an untrusted body, even through development logs.
    throw new StudyError(
      problem && problem.success && problem.data.status === response.status
        ? problem.data.status
        : 0
    )
  }
  const result = schema.safeParse(value)
  if (media !== "application/json" || !result.success) throw new StudyError(0)
  return result.data
}

export async function getStudy(signal: AbortSignal): Promise<Entry[]> {
  const response = await fetch("/api/study", { cache: "no-store", signal })
  const history = await validated(response, zGetStudyResponse)
  return history.entries
}

export async function updateStudy(key: string, change: Change): Promise<Entry> {
  const path = zUpdateStudyPath.safeParse({ key })
  const body = updateBody.safeParse(change)
  if (!path.success || !body.success) throw new StudyError(422)
  const response = await fetch(
    "/api/study/" + encodeURIComponent(path.data.key),
    {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body.data),
      keepalive: true,
    }
  )
  const entry = await validated(response, zUpdateStudyResponse)
  if (entry.key !== key) throw new StudyError(0)
  return entry
}
