import { catalog } from "../../lib/catalog"

export function GET(request: Request) {
  const q = new URL(request.url).searchParams.get("q") ?? ""
  return Response.json(catalog.search(q.slice(0, 120)))
}
