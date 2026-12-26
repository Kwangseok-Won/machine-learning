import "pretendard/dist/web/variable/pretendardvariable.css"
import "./styles.css"
import { StudyProvider } from "../components/study_provider"
import type { Metadata } from "next"

export const metadata: Metadata = {
  title: "로봇 수업 자습서",
  description:
    "로봇공학 자습서와 강의 교안, Python과 3D 실습을 한곳에서 공부합니다.",
}

export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="ko">
      <body>
        <StudyProvider>{children}</StudyProvider>
      </body>
    </html>
  )
}
