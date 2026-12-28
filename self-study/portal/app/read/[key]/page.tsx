import { notFound } from "next/navigation"
import { catalog } from "../../../lib/catalog"
import { Reader } from "../../../components/reader"

export default async function StudyPage({
  params,
}: {
  params: Promise<{ key: string }>
}) {
  const { key } = await params
  if (!catalog.lessons.some((item) => item.key === key)) notFound()
  return <Reader initialKey={key} lessons={catalog.lessons} />
}
