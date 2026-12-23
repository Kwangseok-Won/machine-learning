# JavaScript 도구 정리 기록 (codex-1214, 단계 tooling)

2026-12-15 13:17에 시작해 14:00쯤 마쳤습니다. 학습자가 2026-12-14에 보낸 링크를 Codex가 더한 JavaScript에 맞는 데까지 적용하고, 링크마다 결정을 적었습니다. 커밋과 게시는 하지 않았습니다. `SITE/out`에는 쓰지 않았고, 묶음 파일은 스크래치에 빌드해 견줬습니다. 사이트에 넣는 빌드는 단계 site:join이 6절의 명령으로 합니다.

경로 줄임: `SP` = `self-study`, `DECKS` = `SP/decks`, `PKG` = `DECKS/interactive`, `SITE` = `SP/site`, `CODEX` = `SP/codex`. 학습자의 다른 프로젝트 ai-robotics-study(`C:/opt/hermes/study`)는 읽기만 했습니다.

## 1. 링크마다의 결정

학습자의 메시지는 링크를 네 묶음으로 보냈습니다. 작업 글은 열다섯 개라고 적지만 주소는 열네 개입니다(pnpm 링크에 monorepo라는 말이 붙어 있습니다). 열네 쪽을 모두 끝까지 읽었습니다(2026-12-15, WebFetch).

| 링크 | 적용 | 한 일, 또는 하지 않은 까닭 |
| --- | --- | --- |
| https://nextjs.org/telemetry#how-do-i-opt-out | 하지 않음 | 이 사이트에는 Next.js가 없어서 끌 원격 측정(telemetry)이 없습니다. 같은 뜻을 이번에 들인 Turborepo에 적용했습니다. 루트 스크립트가 `TURBO_TELEMETRY_DISABLED=1`을 주고, 이 PC의 Turborepo 설정도 껐습니다(4절). |
| https://nextjs.org/docs/app/guides/css-in-js#styled-jsx | 하지 않음 | styled-jsx는 Next.js의 컴파일러나 styled-jsx의 Babel 변환이 있어야 돕니다. 이 패키지를 묶는 esbuild에는 그 변환이 없습니다. 그림 틀의 CSS는 `DECKS/decks_site.py`가 슬라이드 보기에 넣고, React가 붙기 전의 자리와 대체 글도 그 CSS가 꾸밉니다. `editor.js`는 React 없이 DOM을 직접 다루고 제 스타일을 스스로 넣습니다. 옮길 자리가 없습니다. |
| https://nextjs.org/blog/styling-next-with-styled-jsx | 하지 않음 | 바로 위와 같습니다. 이 글은 `<style jsx>`와 그 변환을 소개합니다. |
| https://prettier.io/docs/configuration#editorconfig | 함 | `SP/.editorconfig`가 `SP/.prettierrc`의 설정을 그대로 옮겨 적습니다(3절). |
| https://ui.shadcn.com/ | 하지 않음. 2026-12-23에 함(11절) | shadcn/ui의 부품은 Tailwind CSS로 꾸미고, 설치 안내도 Tailwind CSS를 먼저 들이라고 합니다. 이 사이트에는 Tailwind가 없고, 그림의 조작 부품은 단추와 막대 입력 두 가지뿐이며, 밝은 화면과 어두운 화면의 색은 사이트의 CSS 변수가 정합니다. 두 가지 부품 때문에 두 번째 스타일 체계를 들이지 않았습니다. |
| https://github.com/tailwindlabs/prettier-plugin-tailwindcss#compatibility-with-other-prettier-plugins | 하지 않음. 2026-12-23에 함(11절) | Tailwind 클래스를 정렬하는 Prettier 플러그인입니다. Tailwind v3 설정 파일이나 v4 스타일시트가 있어야 하고, 플러그인 목록의 맨 끝에 와야 합니다. 정렬할 Tailwind 클래스가 없습니다. ai-robotics-study의 `.prettierrc`에는 이 플러그인이 있고, 그 밖의 설정은 가져왔습니다(3절). |
| https://tailwindcss.com/blog/2024-05-30-prettier-plugin-collapse-whitespace | 하지 않음. 2026-12-23에 함(11절) | 같은 플러그인이 클래스 사이의 군더더기 빈칸과 겹친 클래스를 지우게 된 소식입니다. 까닭은 바로 위와 같습니다. |
| https://tailwindcss.com/blog/automatic-class-sorting-with-prettier | 하지 않음. 2026-12-23에 함(11절) | 같은 플러그인을 처음 소개한 글입니다. 까닭은 위와 같습니다. |
| https://turborepo.dev/ | 함 | Turborepo 2.11.14로 `build`와 `test`를 돌립니다. 이 폴더가 git 작업 트리(worktree)라서 캐시(cache) 폴더를 따로 정했습니다(4절). |
| https://pnpm.io/workspaces | 함 | `SP`를 pnpm 작업 공간(workspace)으로 만들고 `PKG`를 그 패키지로 넣었습니다. 잠금 파일(lockfile)은 `SP/pnpm-lock.yaml` 하나입니다(2절). |
| https://en.wikipedia.org/wiki/MathJax | 함 | 그림의 읽기 줄에 있는 수식을 페이지의 MathJax로 조판합니다(5절). |
| https://www.mathjax.org/ | 함 | 위와 같습니다. 이 쪽과 GitHub은 MathJax 4를 jsDelivr에서 받으라고 안내하고, 위키백과는 최신판을 4.1.3(2026-07-03)으로 적습니다. 사이트는 3.2.2를 씁니다. 판을 올리는 일은 사이트 전체의 결정이라 이번에는 3.2.2에 맞췄습니다(9절). |
| https://github.com/mathjax/MathJax | 함 | 위와 같습니다. |
| https://floating-ui.com/docs/react | 하지 않음 | Codex의 React 코드에는 손으로 자리를 잡는 떠 있는 요소(풍선 도움말, 팝오버, 메뉴)가 없습니다. 그림 속 글자는 캔버스 안에 그립니다. 편집기의 단추 줄과 안내는 코드 블록 안에 놓입니다. 링크와 그림 위에 뜨는 미리 보기는 뒤 단계 site:preview가 Floating UI로 만듭니다. |

## 2. 바뀐 파일

- 새 파일: `SP/package.json`, `SP/pnpm-workspace.yaml`, `SP/pnpm-lock.yaml`, `SP/turbo.json`, `SP/.prettierrc`, `SP/.prettierignore`, `SP/.editorconfig`, `PKG/Formula.jsx`, `PKG/test/scenes.test.js`, `PKG/README.md`, 이 파일.
- 바꾼 파일: `SP/.gitignore`(`node_modules/`, `.turbo/`), `PKG/package.json`(스크립트 `test`), Prettier로 정리한 원본 여덟 개(`viewer.jsx`, `editor.js`, `Geometry.jsx`, `Scenes.jsx`, `Kinematics.jsx`, `Mechanics.jsx`, `MoreScenes.jsx`, `Rotations.jsx`), 그 가운데 수식을 조판하게 고친 `Mechanics.jsx`, `MoreScenes.jsx`, `Kinematics.jsx`.
- 지운 파일: `PKG/package-lock.json`. `SP/pnpm-lock.yaml`이 대신합니다. npm이 깔았던 `PKG/node_modules`도 pnpm의 것으로 바뀌었습니다.
- 그대로 둔 파일: `DECKS/.gitignore`. 그 안의 `interactive/node_modules/` 줄은 이제 `SP/.gitignore`와 겹치지만 해가 없습니다. `SITE/out`.
- 저장소 밖: 이 PC의 Turborepo 원격 측정 설정(`%APPDATA%/turborepo/telemetry.json`)을 껐습니다.

pnpm 작업 공간:

- `SP/pnpm-workspace.yaml`: 패키지는 `decks/interactive` 하나입니다. pnpm 12는 의존성의 빌드 스크립트를 목록에 있는 것만 돌리므로 `allowBuilds`에 esbuild를 적었습니다. `shellEmulator: true`는 `NAME=1 명령` 꼴의 스크립트가 Windows에서도 돌게 합니다.
- `SP/pnpm-lock.yaml`: `PKG`에서 `pnpm import`로 `package-lock.json`을 옮긴 뒤 `pnpm add -D -w prettier@3.10.3 turbo@2.11.14`를 더했습니다. 원래의 패키지 71개는 판과 sha512 무결성 값이 모두 같습니다. 더해진 것은 Prettier와 Turborepo(플랫폼별 패키지 포함)뿐입니다.
- `SP/package.json`: 스크립트 `build`, `test`(Turborepo), `format`, `format:check`(Prettier)와 `packageManager: pnpm@12.26.0`입니다.

## 3. Prettier와 EditorConfig

- 설정(`SP/.prettierrc`): ai-robotics-study의 `.prettierrc`(shadcn 틀의 설정)에서 Tailwind 플러그인과 그 설정 둘을 뺐습니다. 세미콜론 없음, 큰따옴표, 들여쓰기 2칸, 끝 쉼표 es5, 줄 너비 80입니다. 줄 끝만 `"lf"` 대신 `"auto"`입니다. `SP`에 적용되는 `.gitattributes`가 없고, 이 PC의 git은 LF로 저장한 파일을 CRLF로 꺼냅니다(`core.autocrlf`). `"lf"`로 두면 이렇게 꺼낸 파일마다 `format:check`가 실패합니다.
- 범위(`SP/.prettierignore`): 작업 공간의 설정 파일과 `PKG`만 정리합니다. `SP`의 나머지는 Python, 자료, 노트, 빌드한 페이지이고, `fig3d.js`와 검사 스크립트는 세미콜론과 작은따옴표를 쓰는 제 모양이 있어 건드리지 않습니다. `PKG/recorded.json`(스크립트가 씀)과 `pnpm-lock.yaml`(pnpm이 씀)도 뺐습니다.
- `SP/.editorconfig`: Prettier가 정리하는 파일에 같은 설정(공백 들여쓰기 2칸, 줄 너비 80, UTF-8, 끝 줄바꿈)을 적어 편집기가 Prettier와 같게 쓰게 합니다. Prettier는 `.editorconfig`를 프로젝트 루트까지만 읽고, `.prettierrc`와 겹치면 `.prettierrc`를 따릅니다. `end_of_line`은 위의 줄 끝 까닭으로 비웠습니다. `trim_trailing_whitespace`도 비웠습니다. Prettier는 템플릿 문자열 속(`editor.js`의 CSS)을 다듬지 않는데 편집기는 다듬기 때문입니다. Prettier 문서도 같은 까닭으로 그 줄을 주석으로 둡니다.
- 결과: 원본 여덟 개가 다시 쓰였습니다. 세미콜론이 빠지고 80자에서 줄이 나뉘어 줄 수가 대략 두 배가 됐습니다(`MoreScenes.jsx` 652줄에서 1,369줄). 정리 전과 뒤의 원본으로 묶은 두 파일은 바이트까지 같습니다(7절).

## 4. Turborepo

- `SP/turbo.json`: 작업은 `build`와 `test` 둘입니다. `build`의 결과는 `$TURBO_ROOT$/site/out/decks/figures.js`와 `$TURBO_ROOT$/site/out/editor.js`입니다. 스키마는 2.11.14 판의 주소입니다.
- `cacheDir: ".turbo/cache"`: 이 폴더는 연결된 git 작업 트리입니다. 이 설정이 없으면 Turborepo는 캐시를 주 체크아웃(`C:/opt/sesac/machine-learning`)의 `.turbo/cache`에 씁니다(설치된 문서 `node_modules/turbo/docs`). 이 설정으로 캐시는 `SP/.turbo/cache`에 쌓이고 git이 무시합니다. 주 체크아웃에는 아무것도 생기지 않은 것을 확인했습니다.
- `agentGuidance: false`: 켜면 Turborepo가 저장소 루트의 `AGENTS.md`에 관리 구역을 써 넣습니다. 그 파일은 메인 세션이 씁니다.
- 원격 측정: 루트 스크립트가 `TURBO_TELEMETRY_DISABLED=1`을 주고, `TURBO_TELEMETRY_DISABLED=1 pnpm exec turbo telemetry disable`로 이 PC의 설정도 껐습니다. 설정은 2026-12-04에 처음 알림을 낸 뒤로 켜져 있었습니다. 끄기 직전 13:37쯤 `turbo telemetry status`를 변수 없이 한 번 돌렸습니다.
- 캐시의 동작: Turborepo는 `$TURBO_ROOT$` 아래 적은 결과 파일을 작업의 입력에도 셉니다. 입력에서 빼는 부정 패턴도 듣지 않았습니다(시험 실행). 그래서 원본을 고친 뒤 첫째와 둘째 `pnpm build`는 esbuild를 돌리고, 셋째부터 캐시에서 되살립니다. 결과는 매번 맞고, 결과 파일을 지우면 다음 빌드가 다시 돕니다. 스크래치의 git 사본에서 확인했습니다. `pnpm test`는 둘째부터 캐시를 씁니다.
- 캐시는 빌드마다 0.6 MB쯤 늡니다. `SP/.turbo`를 지우면 비워집니다.

## 5. MathJax와 읽기 줄의 수식

- 사이트의 MathJax: cdnjs의 3.2.2 `es5/tex-svg.min.js`입니다. 수식은 `\( \)`와 `\[ \]` 사이의 TeX이고 SVG로 그립니다. 장별 자습 페이지와 고친 글이 있는 슬라이드 보기(`est`, `path2`)가 불러옵니다. 슬라이드 보기의 설정은 `DECKS/decks_site.py`의 `MATHJAX`에 있습니다. 그림이 있는 슬라이드 보기 열두 개 가운데 MathJax를 부르는 것은 `est` 하나이고, 그 그림에는 수식이 없습니다.
- 바꾼 것: 읽기 줄에 수식이 있는 장면 여섯이 수식을 조판합니다. fall과 ball(자유 낙하의 높이 \(\max(1 - \tfrac{1}{2} g t^{2}, 0.1)\)), inertia(원기둥의 관성 \(\texttt{ixx}\)와 \(\texttt{iyy} = \texttt{izz}\)), dhConvention(표준 DH와 수정 DH의 곱 순서), order와 orderFirst(회전 행렬 곱 두 가지)입니다. 숫자와 화살표가 있는 나머지 읽기 줄은 평문으로 두었습니다. 장별 자습 페이지의 위젯도 움직이는 값은 평문으로 쓰고 고정된 설명만 MathJax로 조판합니다.
- 방법(`PKG/Formula.jsx`): 페이지에 MathJax가 있으면 그 준비가 끝나기를 기다려 씁니다. 없으면 같은 3.2.2 파일을 슬라이드 보기의 설정으로 부르되, 클래스 거르기는 빼고 `startup.typeset: false`를 주어 페이지의 다른 글은 조판하지 않습니다. 부르는 때는 수식이 화면에서 200 px 안으로 들어올 때입니다. 수식은 숨긴 초안 칸에서 조판한 뒤 옮겨 오므로 TeX 원문은 화면에 나오지 않습니다. 그 전과 불러오지 못했을 때는 예전의 평문 수식이 보입니다. 수식은 Tab 키가 멈추는 자리가 되지 않고, 화면 낭독기는 MathJax가 곁들이는 MathML을 읽습니다.
- 비용: MathJax 파일은 2,076,078바이트(압축해 보내면 516 KB쯤)이고, 수식이 있는 그림이 화면에 다가올 때 슬라이드 보기마다 한 번 받습니다. 해당하는 슬라이드 보기는 `basics1`, `mujoco`, `urdf`, `urdf28`입니다. `figures.js`는 2,396바이트 늘었습니다.
- 함께 고칠 것: `Formula.jsx`는 `decks_site.py`의 MathJax 주소와 설정을 되풀이합니다. 한쪽을 바꾸면 다른 쪽도 바꿉니다.

## 6. 명령

`SP`에서 돌립니다. site:join은 이 명령으로 `SITE/out`의 두 묶음 파일을 만듭니다.

```bash
pnpm install --frozen-lockfile    # 처음 한 번, 그리고 pnpm-lock.yaml이 바뀐 뒤
pnpm build                        # turbo run build: SITE/out/decks/figures.js, SITE/out/editor.js
pnpm test                         # turbo run test: 마지막 줄 OK: 192 checks
pnpm format:check                 # 고칠 때는 pnpm format
pnpm --filter robotics-slide-figures run build --outdir=<빈 스크래치 폴더>   # SITE/out 대신 다른 폴더로
```

- 빌드 뒤에는 예전처럼 `DECKS/decks_site.py`와 `SITE/build_site.py`로 사이트를 다시 만듭니다.
- `PKG`에서 `npm ci`는 이제 돌지 않습니다(`package-lock.json`이 없습니다).
- 뒤 단계에서 `PKG`의 원본을 고치면 `pnpm format`을 돌리고 `pnpm format:check`와 `pnpm test`가 통과하는지 봅니다.

## 7. 묶음 파일 비교

| 빌드 | `figures.js` | `editor.js` |
| --- | --- | --- |
| codex:merge가 만든 `SITE/out`(Codex의 원본, three 0.187.0) | 1,224,705바이트, sha256 `15d3b423` | 699,461바이트, `17609d40` |
| `npm ci`와 `npm run build`, review:figures가 고친 뒤의 원본(three 0.182.0) | 1,252,210바이트, `8f55ff76` | 700,273바이트, `c81c9ef7` |
| `pnpm build`, 같은 원본 | 바로 위와 같은 바이트 | 바로 위와 같은 바이트 |
| `pnpm build`, Prettier로 정리한 원본 | 같은 바이트 | 같은 바이트 |
| `pnpm build`, 수식 조판을 더한 지금의 원본 | 1,254,606바이트, `366c7986` | 700,273바이트, `c81c9ef7` |

첫째 줄과 둘째 줄의 차이는 review:figures의 일입니다(`CODEX/review-figures.md`). pnpm 작업 공간과 Prettier는 묶음을 한 바이트도 바꾸지 않았고, 수식 조판이 `figures.js`에 2,396바이트를 더했습니다.

## 8. 시험과 검사

| 이름 | 결과 |
| --- | --- |
| `pnpm import` | 패키지 71개, 판과 sha512 무결성 값이 `package-lock.json`과 같음 |
| `pnpm install --frozen-lockfile` | 통과. esbuild의 빌드 스크립트가 `allowBuilds`로 돎. 잠금 파일 그대로 |
| `pnpm format:check` | All matched files use Prettier code style |
| `pnpm test`(`node test/scenes.test.js`) | 장면 52개, `OK: 192 checks`. review:figures의 검사 185개를 옮긴 것에 수식 7개를 더했습니다. 둘째 실행은 캐시 |
| 스크래치 git 사본에서 `pnpm build` 세 번 | 캐시 없음, 없음, 있음. 세 번 모두 같은 바이트. 결과 파일을 지우면 다시 빌드 |
| `SP`에서 `turbo run build --dry=json` | esbuild 명령, 결과 파일 둘, 브랜치 `self-study/handoff`의 커밋 `4b043f2`를 읽음 |
| 헤드리스 Edge(디버깅 포트 11363, SwiftShader) | 158개, ALL CHECKS PASSED. 콘솔 오류와 경고 없음 |

Edge 검사는 지금의 `DECKS/figures.json`으로 스크래치에 만든 슬라이드 보기(`decks_site.py --out <스크래치> --decks basics1,urdf,urdf28,ros2,est,mujoco`)에 스크래치의 묶음 파일을 넣고, `basics1`에 `est`의 MathJax 설정을 넣은 사본을 더해 봤습니다. 검사 스크립트는 codex:merge의 `CODEX/check/fig_editor_check.js`를 스크래치에 옮겨 포트를 바꾸고 수식 검사를 더한 것입니다.

- codex:merge의 그림 검사: `basics1` 11쪽과 `urdf` 12쪽, 1280 px와 400 px. 모델이 그려지고, 입력이 없으면 멈춰 있고, 막대 입력과 방향키와 초기화가 듣습니다.
- 수식: fall(`basics1` 31쪽), ball(`mujoco` 12쪽), orderFirst(`basics1` 47쪽), order(`urdf` 18쪽), inertia(`urdf` 31쪽), dhConvention(`urdf28` 27쪽). 모두 SVG로 조판되고, TeX 원문과 초안 칸이 남지 않고, MathJax 스크립트가 하나이고, Tab 자리가 아니고, 밝은 화면과 어두운 화면에서 읽기 줄의 색을 따르고, 400 px에서 읽기 줄 밖으로 나가지 않습니다. 막대 입력을 움직여도 수식이 남습니다. dhConvention은 약속을 바꾸면 수정 DH의 순서로, 초기화하면 표준 DH로 다시 조판합니다. 페이지에 MathJax가 있는 사본에서는 그 설정이 그대로 남았습니다.
- 편집기: `ros2` 5쪽의 Python 예제와 `urdf` 8쪽의 XML 예제. 열기, 입력, 수정본 복사, 원래대로, 어두운 화면.

## 9. 남은 일

- `SITE/out`의 슬라이드 보기와 묶음 파일은 codex:merge가 2026-12-15 10:20쯤 만든 것이라, review:figures가 고친 `figures.json`과 원본보다 앞섭니다. site:join이 6절의 명령과 `decks_site.py`, `build_site.py`로 다시 만듭니다.
- npm으로 적힌 곳: `SITE/README.md`의 11째 줄과 19째 줄(19째 줄은 three 0.187.0도 적습니다. 지금은 0.182.0입니다), `CODEX/MERGE.md` 5절의 1번, `CLAUDE.md`. 메인 세션이나 site:join이 pnpm 명령으로 고칩니다.
- `.claude/settings.json`의 환경 변수로 모든 세션에 `TURBO_TELEMETRY_DISABLED=1`을 줄지는 메인 세션이 정합니다. 바꾸지 않았습니다.
- MathJax 4로 올릴지는 메인 세션과 학습자가 정합니다. 올리면 `decks_site.py`, 장별 자습 페이지의 설정, `Formula.jsx`를 함께 바꿉니다.
- 슬라이드 보기 가운데 수식 그림이 있는 넷(`basics1`, `mujoco`, `urdf`, `urdf28`)은 `decks_site.py`가 MathJax를 직접 불러도 됩니다. 그러면 `Formula.jsx`는 그것을 씁니다.

## 10. 2026-12-22에 받은 링크

학습자가 2026-12-22 17:57(UTC)에 클라우드 세션으로 설명 없이 링크 열두 개를 보냈습니다. 2026-12-14의 목록과 같은 뜻으로 읽었습니다. 이 저장소에 맞는 것만 적용하고, 맞지 않는 것은 까닭을 적습니다. 원문은 그날 모두 내려받아 해당하는 부분을 끝까지 읽었습니다. ai-robotics-study처럼 웹 서버와 화면이 따로 있는 프로젝트에는 아래의 "하지 않음"이 달라집니다. 그 칸에 그때 할 일도 적었습니다.

| 링크 | 적용 | 한 일, 또는 하지 않은 까닭 |
| --- | --- | --- |
| https://alembic.sqlalchemy.org/en/latest/ | 하지 않음 | Alembic은 SQLAlchemy로 쓰는 데이터베이스의 구조를 판마다 옮기는 도구입니다. 이 사이트는 파일만 내보내고 데이터베이스가 없습니다. |
| https://fastapi.tiangolo.com/ai-development/ | 하지 않음 | FastAPI 패키지에 든 에이전트 스킬(skill)을 까는 안내입니다. 이 저장소에는 FastAPI 앱이 없습니다. FastAPI를 쓰는 프로젝트에서는 `uvx library-skills install --skill fastapi --yes`가 `.agents/skills`에, `--claude`를 붙이면 `.claude/skills`에도 깝니다. |
| https://ui.shadcn.com/docs/skills | 하지 않음 | 이 스킬은 프로젝트의 `components.json`을 찾아서 켜집니다. 이 저장소에는 shadcn/ui도 그 파일도 없습니다(1절). 쓰는 프로젝트에서는 `pnpm dlx skills add shadcn/ui`입니다. |
| https://turborepo.dev/docs/reference/telemetry#disable | 이미 함 | 루트 스크립트가 `TURBO_TELEMETRY_DISABLED=1`을 줍니다(4절). 이번에 클라우드 기계의 설정도 `turbo telemetry disable`로 껐습니다. |
| https://pnpm.io/workspaces | 이미 함 | 2절과 같습니다. |
| https://docs.astral.sh/ty/ | 시험만 함 | ty는 Ruff를 만든 곳의 타입 검사기(type checker)입니다. 사이트를 만드는 스크립트에 돌려 보니(`uvx ty check --python <환경>`) 205개를 알렸습니다. 이름을 못 찾았다는 것, 돌려주는 값의 꼴, 속성과 첨자에 대한 것을 읽었고 진짜 잘못은 없었습니다. 대부분 꼴을 적지 않은 사전(dict)과 `re.match`가 `None`일 수 있다는 것, 다른 폴더에서 불러오는 모듈입니다. 그래서 검사 단계로 넣지 않았습니다. 타입을 적어 가며 새로 쓰는 코드에는 쓸 만합니다. |
| https://docs.astral.sh/ruff/contributing/#local-skills-for-codex-or-claude | 하지 않음 | Ruff 저장소에 기여하는 사람을 위한 안내입니다. 그 저장소는 스킬을 `.agents/skills`에 두고, Codex는 저절로 찾고, Claude Code는 `/plugin marketplace add ./.agents`로 깝니다. 한 벌의 스킬을 두 도구가 함께 쓰는 좋은 본보기입니다. 이 저장소의 공통 규칙은 `AGENTS.md`와 `CLAUDE.md`에 있고, `.claude/`는 커밋하지 않기로 되어 있어 만들지 않았습니다. |
| https://prettier.io/docs/configuration.html#editorconfig | 이미 함 | 3절과 같습니다. |
| https://tailwindcss.com/blog/automatic-class-sorting-with-prettier | 하지 않음. 2026-12-23에 함(11절) | Tailwind CSS가 없습니다(1절). |
| https://github.com/tailwindlabs/prettier-plugin-tailwindcss#compatibility-with-other-prettier-plugins | 하지 않음. 2026-12-23에 함(11절) | 위와 같습니다. 쓰는 프로젝트에서는 이 플러그인이 `plugins` 목록의 맨 끝에 와야 합니다. |
| https://github.com/browserslist/update-db#why-you-need-to-call-it-regularly | 하지 않음 | 잠금 파일의 `caniuse-lite`를 새 판으로 올리는 도구입니다. 이 작업 공간의 잠금 파일에는 `caniuse-lite`와 `browserslist`가 없습니다(esbuild는 이것을 읽지 않습니다). Tailwind나 Autoprefixer를 쓰는 프로젝트에서는 `pnpm dlx update-browserslist-db latest`를 정기적으로 돌립니다. |
| https://www.npmjs.com/package/npm-check-updates#config-file | 함 | `SP/.ncurc.json`을 만들었습니다. `pnpm dlx npm-check-updates`가 이 설정으로 두 `package.json`을 봅니다. 나온 지 14일이 안 된 판은 건너뛰고(cooldown), `three`, `react`, `react-dom`, `@react-three/fiber`는 묻지 않습니다. 이 넷은 `SP/fig3d/fig3d.js`가 CDN에서 부르는 판과 함께 올려야 하고, three는 r183부터 `THREE.Clock` 경고를 내기 때문입니다. 2026-12-22의 결과: 올릴 것은 pnpm 자신뿐입니다(12.26.0에서 12.28.0). PC의 pnpm과 맞추려고 그대로 두었습니다. |

같은 날 23:15(UTC)쯤 링크 네 개가, 23:25(UTC)쯤 두 개가 더 왔습니다. 위와 같은 뜻으로 읽었습니다. 여섯 쪽 모두 내려받아 끝까지 읽었습니다. 다섯은 코딩 에이전트에게 도구 쓰는 법을 가르치는 안내이고, 하나는 화면에 붙이는 개발 도구입니다. 이 사이트는 만들어 둔 HTML 파일만 내보내고 이 라이브러리들을 쓰지 않으므로 깐 것은 없습니다.

| 링크 | 적용 | 한 일, 또는 하지 않은 까닭 |
| --- | --- | --- |
| https://tanstack.com/query/latest/docs/framework/react/devtools | 하지 않음 | TanStack Query는 React 앱이 서버에서 받은 자료를 관리하는 라이브러리입니다. 개발 도구(devtools)는 그 속을 화면 구석에 보여 줍니다. 이 저장소에는 서버에서 자료를 받는 React 앱이 없습니다. 쓰는 프로젝트에서는 `pnpm add @tanstack/react-query-devtools`로 깔고 `<ReactQueryDevtools initialIsOpen={false} />`를 `QueryClientProvider` 안에 둡니다. Next 13 이후의 App 폴더 방식에서는 개발 의존성(`-D`)으로 깔아야 움직입니다. `NODE_ENV`가 `development`일 때만 묶음에 들어가므로 배포판에서 따로 뺄 필요가 없습니다. |
| https://tanstack.com/charts/latest/docs/guides/ai-authoring | 순서만 참고 | TanStack Charts는 아직 알파(alpha) 판의 차트 라이브러리입니다. 이 저장소의 그림은 수업 코드를 돌려 얻은 수치로 그린 SVG와 PNG라서 갈아탈 까닭이 없습니다. 이 글이 권하는 순서는 그림을 새로 그릴 때 그대로 쓸 만합니다. 그림이 답할 질문을 한 문장으로 적기, 값의 종류(수량, 시간, 순서, 이름표) 정하기, 질문에 답하는 가장 작은 표시 고르기, 움직임을 넣기 전에 멈춘 그림부터 확인하기, 밝은 화면과 어두운 화면에서 보기입니다. |
| https://tanstack.com/table/latest/docs/agent-skills | 하지 않음 | TanStack Table의 npm 패키지에는 에이전트 스킬이 함께 들어 있습니다(`node_modules/<패키지>/skills/<이름>/SKILL.md`). 패키지를 올리면 스킬도 같이 올라갑니다. 이 저장소에는 이 라이브러리가 없습니다. 쓰는 프로젝트에서는 `pnpm dlx @tanstack/intent@latest install`이 `AGENTS.md`에 스킬을 찾아 읽으라는 안내를 적습니다(`CLAUDE.md`에도 적을 수 있습니다). 에이전트가 옛 판(v8)의 `useReactTable`을 쓰면 v9의 `useTable`과 `tableFeatures`로 바로잡는 것이 이 스킬의 주된 쓸모입니다. |
| https://www.ag-grid.com/react-data-grid/skills/ | 하지 않음 | AG Grid, AG Charts, AG Studio를 쓰는 코드를 돕는 스킬 두 개입니다(이 쪽의 판은 37.0.0). `ag-dev`는 깔린 판에 맞는 문서를 찾아 코드를 쓰게 하고, `ag-update`는 큰 판을 올릴 때 바뀐 점과 고칠 곳을 문서로 뽑습니다. 이 저장소에는 AG Grid가 없습니다. 쓰는 프로젝트에서는 `pnpm dlx skills add ag-grid/skills`로 깔고 `pnpm dlx skills update ag-grid/skills`로 올립니다. 저절로 켜지지 않을 때가 있으니 부탁할 때 스킬 이름을 적으라고 합니다. |
| https://docs.opensearch.org/latest/ai-agent-integrations/ | 하지 않음 | OpenSearch는 서버에서 도는 검색 엔진입니다. 에이전트를 잇는 길을 둘로 나눕니다. 밖의 에이전트가 OpenSearch를 자료로 쓰는 길(MCP 서버, 에이전트 스킬)과 OpenSearch 안에서 에이전트를 돌리는 길입니다. 이 사이트는 서버가 없고, 교안 찾기는 브라우저가 `search.json`(4,151쪽)을 읽어 스스로 합니다. 공개 사이트(GitHub Pages)도 파일만 내보내므로 검색 서버를 붙일 자리가 없습니다. |
| https://docs.opensearch.org/latest/ai-agent-integrations/agent-skills/ | 하지 않음 | 위의 까닭과 같습니다. 스킬은 검색 앱 만들기(`opensearch-launchpad`), 로그 분석(`log-analytics`), 추적 분석(`trace-analytics`), AWS에 올리기(`aws-setup`)입니다. 서버가 있는 프로젝트에서 뜻으로 찾는 검색(semantic search)이 필요해지면 `pnpm dlx skills add opensearch-project/opensearch-agent-skills@opensearch-launchpad --full-depth`로 깝니다. Python 3.11 이상, uv, Docker가 있어야 합니다. 문서의 MCP 설정 예시는 아이디와 비밀번호가 `admin`이고 인증서 확인을 끕니다. 자기 컴퓨터에서 시험할 때만 그대로 씁니다. |

같은 날 23:56(UTC)쯤 링크 세 개가 더 왔습니다. 셋 다 한 라이브러리(`@react-three/rapier`)의 설명서, 저장소, 패키지 쪽입니다. 앞의 링크들과 달리 이 사이트가 이미 쓰는 도구(React Three Fiber, `SP/fig3d`)에 바로 붙습니다. 다음 차례인 마찰 원뿔 풀이에 쓸 후보로 삼습니다.

| 링크 | 적용 | 한 일, 또는 하지 않은 까닭 |
| --- | --- | --- |
| https://pmndrs.github.io/react-three-rapier/ | 후보(마찰 원뿔) | React Three Fiber 장면에 물리 엔진 Rapier를 붙이는 라이브러리입니다. `<Physics>`로 감싸고 `<RigidBody>` 안에 물체를 넣으면 충돌 모양(collider)이 저절로 생깁니다. `onContactForce`가 닿은 두 물체 사이의 힘을 알려 주므로, 쥐는 힘을 바꿔 가며 상자가 미끄러지는지 버티는지 보이는 그림에 맞습니다. 시간 간격은 기본이 1/60초로 고정이고, `"vary"`로 두면 결과가 매번 같지 않습니다. 멈춘 장면을 다시 그리지 않으려면 `<Canvas frameloop="demand">`와 `<Physics updateLoop="independent">`를 함께 씁니다. |
| https://github.com/pmndrs/react-three-rapier | 위와 같음 | GitHub 화면은 이 기계에서 열리지 않아(403) 같은 저장소의 README(1,037줄)와 LICENSE를 raw 주소로 끝까지 읽었습니다. MIT 라이선스입니다. |
| https://www.npmjs.com/package/@react-three/rapier | 위와 같음 | npm 화면도 403이라 registry의 기록을 읽었습니다. 최신판은 2.2.0(2025-11-03)입니다. React 19, `@react-three/fiber` 9.0.4 이상, three 0.159 이상을 바라므로 `SP/fig3d`의 판(React 19.3.1, fiber 9.8.2, three 0.182.0)과 맞습니다. 물리 엔진은 `@dimforge/rapier3d-compat` 0.19.2(Apache-2.0)이고 WebAssembly가 JS 안에 들어 있습니다. |

쓸 때 지킬 것이 둘 있습니다. 첫째, CDN에서 부를 때 React, three, fiber가 두 벌이 되지 않게 `SP/fig3d`의 import map에 같은 판으로 묶습니다. 둘째, 수업 예제의 사실은 MuJoCo와 교안에서 옵니다. Rapier 장면은 원리를 보여 주는 그림이고, 그 결과를 식(미끄러지기 시작하는 각도의 탄젠트가 마찰 계수)과 맞춰 본 뒤에 싣습니다.

2026-12-23 00:14(UTC)쯤 링크 하나가 더 왔습니다. 23:15의 링크들처럼 코딩 에이전트에게 도구 쓰는 법을 가르치는 안내입니다. 끝까지 읽었습니다.

| 링크 | 적용 | 한 일, 또는 하지 않은 까닭 |
| --- | --- | --- |
| https://orm.drizzle.team/docs/agents | 하지 않음 | Drizzle은 TypeScript 코드로 SQL 데이터베이스를 다루는 라이브러리(ORM)입니다. 이 저장소에는 데이터베이스가 없습니다. 쓰는 프로젝트에서는 에이전트에게 한 문장을 붙여 넣습니다. 그러면 에이전트가 `https://orm.drizzle.team/agent-setup/prompt.md`의 지시를 받아 스킬을 깔고 Drizzle Kit의 MCP 서버를 잇습니다. 지금은 시험판(`@rc`) 패키지만 다룹니다. 옛 판이나 beta를 쓰는 프로젝트는 먼저 판을 올려야 합니다. 웹의 지시를 에이전트가 그대로 따르는 방식이므로, 붙여 넣기 전에 그 `prompt.md`를 사람이 먼저 읽는 편이 안전합니다. |

## 11. Tailwind CSS를 들임 (2026-12-23)

1절과 10절에서 쓰지 않기로 했던 것을 학습자의 결정으로 바꾸었습니다. 2026-12-23 16시 24분(KST)에 shadcn/ui 링크가 다시 왔고, 단추와 메뉴를 그 모양으로 맞추려면 Tailwind CSS가 있어야 한다고 물었습니다. 16시 45분쯤 답이 왔습니다(Hermes가 전함).

> Tailwind CSS
> https://github.com/tailwindlabs/prettier-plugin-tailwindcss#compatibility-with-other-prettier-plugins
> https://tailwindcss.com/blog/automatic-class-sorting-with-prettier
> https://tailwindcss.com/blog/2024-05-30-prettier-plugin-collapse-whitespace

"Tailwind CSS를 들이고, 단추와 메뉴를 shadcn/ui 모양으로 맞추고, 클래스는 Prettier 플러그인으로 정렬한다"로 읽었고, 그렇게 읽었다고 학습자에게 알렸습니다.

- 한 일: 새 패키지 `SP/site/ui`(작업 공간에 더함)의 `ui.css`를 Tailwind CSS 4.3.5로 묶어 `site/out/ui.css`를 만듭니다. 정한 것과 까닭은 `SP/site/ui/README.md`에 있습니다.
- 플러그인: `prettier-plugin-tailwindcss` 0.8.1을 `SP/.prettierrc`의 `plugins` 맨 끝에 두었습니다. 다른 플러그인은 없어서 순서 문제가 없습니다. v4라서 `tailwindStylesheet`에 `./site/ui/ui.css`를 적었습니다. 둘째 글의 자동 정렬과 셋째 글의 빈칸 정리는 이 플러그인의 기본 동작입니다.
- shadcn/ui: 부품을 복사하는 명령은 쓰지 않았습니다. 학습자의 ai-robotics-study가 쓰는 base-nova의 단추, 메뉴, 입력 칸의 모양을 HTML의 클래스에 옮겼습니다.
- 브라우저: Tailwind CSS 4는 Safari 16.4, Chrome 111, Firefox 128부터 받칩니다. 그보다 오래된 브라우저에서도 페이지의 예전 모양이 남아 글과 단추는 쓸 수 있습니다.
- `caniuse-lite`와 `browserslist`는 이번에도 잠금 파일에 들어오지 않았습니다. Tailwind 4는 Lightning CSS로 묶습니다.
