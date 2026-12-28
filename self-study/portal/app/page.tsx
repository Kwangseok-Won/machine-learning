import { catalog } from "../lib/catalog"
import { Dashboard } from "../components/dashboard"

export default async function Home({
  searchParams,
}: {
  searchParams: Promise<{ view?: string; lab?: string }>
}) {
  const { view, lab } = await searchParams
  return (
    <Dashboard
      lessons={catalog.lessons}
      activities={view === "labs" ? catalog.activities : []}
      view={view ?? "home"}
      lab={lab}
    />
  )
}
