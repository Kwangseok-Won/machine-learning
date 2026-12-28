import { Download as Icon } from "lucide-react"
import type { ReactNode } from "react"

export function Download({
  file,
  children,
}: {
  file: string
  children: ReactNode
}) {
  return (
    <a className="chip" href={"/vision/" + file} download>
      <Icon size={16} aria-hidden="true" />
      &nbsp; {children}
    </a>
  )
}
