# 단추와 메뉴, 표의 모양 (`site/ui/`)

사이트의 단추, 메뉴, 입력 칸, 접이식 줄의 모양을 한 파일에서 정합니다. Tailwind CSS 4로 쓰고, 모양은 shadcn/ui(base-nova)를 따릅니다. 학습자가 2026-12-23에 정했습니다("> Tailwind CSS", 전한 사람은 Hermes). `ui.css`를 묶으면 `site/out/ui.css` 하나가 되고, 모든 페이지와 교안 보기가 그 파일을 링크합니다.

## 파일

| 파일                | 하는 일                                                                                                                                                                                                                                                             |
| ------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `ui.css`            | 원본입니다. 위쪽에 색과 모서리의 이름, 가운데에 부품 여섯(`ui-state`, `ui-button`, `ui-outline`, `ui-primary`, `ui-input`, `ui-fold`), 아래쪽에 그것을 붙일 선택자가 있습니다.                                                                                      |
| `theme.js`          | 본문을 그리기 전에 선택한 테마를 적용합니다. 사이트 공통 메뉴와 다른 탭의 선택도 함께 바꿉니다.                                                                                                                                                                     |
| `tables.js`         | 자습서와 교안의 표에 쓸 수 있는 너비를 잽니다. 좁은 곳에서는 열 제목을 각 값 옆에 붙입니다. 표의 원래 제목과 링크, 검색 결과 행은 그대로 둡니다. 코드가 있으면 편집기가, 나머지 페이지에서는 `site/build_site.py`가 불러옵니다.                                     |
| `test/ui.test.js`   | 브라우저 없이 하는 시험입니다. `out/ui.css`가 원본보다 오래되지 않았는지, 모든 규칙이 정해진 범위 안에 있는지, 색이 모두 사이트의 변수인지, 네 가지 색상표에서 글자의 대비가 4.5 이상이고 초점 고리의 대비가 3 이상인지 봅니다. 마지막 줄은 `OK: <n> checks`입니다. |
| `check/controls.js` | 브라우저로 하는 검사입니다. 1280픽셀과 400픽셀, 밝은 화면과 어두운 화면에서 모든 조작 부품의 대비, 잘린 글자, 손가락으로 누를 크기를 재고, `ui.css`가 조작 부품과 좁은 표 밖의 요소를 바꾸는지 봅니다. 마지막 줄은 `ALL CHECKS PASSED`로 시작합니다.                |

## 테마와 밝기

상단 메뉴에서 테마를 고릅니다. 처음에는 System으로 기기의 밝은 화면과 어두운 화면을 따릅니다. Light와 Dark는 화면 설정이 바뀌어도 그대로 유지합니다. Black은 검은 배경을 쓰며 Catppuccin은 Mocha 색상표를 씁니다.

테마 옆의 해 모양 단추를 누르면 밝기를 조절할 수 있습니다. 50%부터 125%까지 5%씩 바뀝니다. 방향키로도 조절할 수 있습니다. 기본값을 누르면 테마는 그대로 두고 밝기만 100%로 복원합니다. 사이트의 화면에만 적용되며 인쇄할 때는 원래 밝기를 씁니다.

`site/nav.py`는 `theme.js`를 각 페이지의 `head`에 넣습니다. System을 선택하면 `robot-site-theme` 저장값과 `data-theme` 속성을 지웁니다. Black과 Catppuccin은 `data-theme="dark"`에 `data-palette`를 더합니다. 기존 그림과 편집기는 어두운 화면 설정을 계속 읽을 수 있습니다. 포털의 `components/theme.ts`도 같은 저장값을 읽습니다.

밝기는 `robot-site-brightness`에 백분율로 저장합니다. 100%일 때는 저장값과 필터를 지웁니다. 같은 출처의 탭과 포털도 변경 사항을 반영합니다. 포털에서 자습서를 읽을 때는 본문이 직접 밝기를 조절하고, 포털은 바깥쪽 메뉴와 메모의 밝기만 바꿉니다.

테마나 공통 메뉴를 고치면 `self-study`에서 `python decks/decks_site.py`, `python site/build_site.py`, `python guide/build.py`로 교안과 사이트, 가이드를 다시 만듭니다. 포털의 강의 자료도 `python app_tools/prepare.py`로 갱신합니다.

## 모바일 표

표를 넣을 공간이 달라지면 `ResizeObserver`로 너비를 다시 잽니다. 3장 DH 계산기와 8장, 9장의 계산 결과, DWA 점수 순위와 노트북의 DataFrame은 값이 모두 들어가면 원래 표를 유지합니다. 공간이 부족하면 각 행에 열 제목을 붙입니다. 인덱스가 있는 표는 인덱스부터 표시합니다. 여러 행이나 열에 걸친 셀은 합쳐진 상태로 둡니다. DWA의 후보 105개는 `dwa/style.css`에서 열 제목을 세로로 돌려 두 축을 유지합니다.

`tables.js`를 수정하면 `pnpm --filter robotics-slide-figures build`로 편집기를 다시 묶고 `python site/build_site.py exercise rank trainer linalg symbols notebooks midterm detgrad hbkb`로 편집기가 없는 페이지도 다시 만듭니다. `portal/test/published_layout.mjs`에서 화면 너비와 계산기 입력을 바꿔 확인합니다.

## 명령

```bash
# SP(self-study)에서
pnpm install --frozen-lockfile
pnpm build                                   # out/ui.css와 묶음 파일 둘
pnpm test                                    # 마지막 줄 OK
pnpm format                                  # 클래스 정렬까지 합니다
# site/ui에서. 브라우저 검사는 check_preview/lib.js와 같은 환경 변수를 씁니다(BROWSER_EXE, OUT, PORT)
node check/controls.js                       # 모든 페이지와 교안 보기 넷
node check/controls.js midterm1 est          # 고른 페이지만
```

`ui.css`를 고치면 `pnpm build`를 하고 `out/ui.css`를 함께 커밋합니다. 페이지를 다시 만들 필요는 없습니다.

## 정한 것

- **Preflight를 넣지 않습니다.** Preflight는 모든 요소의 여백과 글꼴을 지웁니다. 이 사이트의 페이지는 저마다 자기 스타일이 있어서, 넣으면 본문이 무너집니다. 그래서 `tailwindcss/theme.css`와 `tailwindcss/utilities.css`만 가져옵니다.
- **HTML에는 클래스를 더하지 않습니다.** 페이지마다 만드는 프로그램이 달라서, 이미 있는 클래스와 요소를 선택자로 쓰고 그 안에서 `@apply`로 유틸리티를 붙입니다. 유틸리티 이름은 이 파일에만 있고 `tw:`로 시작합니다. 페이지의 클래스 `block`, `grid`, `ring`과 섞이지 않습니다.
- **색은 사이트의 변수입니다.** `nav.py`의 `--snav-*`를 Tailwind의 이름에 이었습니다. 밝은 화면과 어두운 화면은 페이지를 그대로 따라갑니다.
- **모든 규칙은 `:root:root`로 시작합니다.** 페이지에 적힌 같은 부품의 규칙보다 앞섭니다. 이 파일을 받지 못하면 페이지는 예전 모양으로 보입니다.
- **초점 고리는 shadcn/ui보다 진합니다.** 원래의 50퍼센트로는 흰 바탕에서 대비가 2쯤입니다. 75퍼센트로 올려 3을 넘겼습니다.
- **뜻이 있는 색은 그대로 둡니다.** 문제의 맞은 답과 틀린 답, 눌린 단추, 풀이를 여는 단추의 색은 페이지가 정한 것입니다.
- **사다리와 실험실은 부품의 배치를 유지합니다.** `pages.json`의 `"ui": "bar"`는 공통 단추의 스타일을 위쪽 메뉴에만 적용합니다. 공개판 사다리(`guide/page.template.html`)와 강의 코드 실험실 사본(`labcopy/site.css`)은 본문에서도 `--snav-*` 색상을 사용합니다. 실험실은 ZIP을 연 뒤에도 같은 테마와 밝기를 유지합니다.
- **클래스 정렬**은 `prettier-plugin-tailwindcss`가 합니다(`SP/.prettierrc`, 플러그인 목록의 맨 끝). `@apply` 안도 정렬합니다. `cn()`과 `cva()`를 쓰게 되면 그 안도 정렬하도록 이름을 적어 두었습니다.
- **shadcn/ui의 명령(`shadcn init`, `add`)은 쓰지 않습니다.** React 부품을 프로젝트에 복사하는 도구인데, 이 사이트의 단추와 메뉴는 HTML로만 되어 있습니다. 그래서 모양을 정하는 클래스만 옮겼습니다.

## 새 부품을 더할 때

1. 페이지의 새 단추에 이미 쓰는 클래스(`b`, `btn`, `lab-btn`, `opt`)를 주면 따로 할 일이 없습니다.
2. 새 이름이 꼭 있어야 하면 `ui.css`의 알맞은 묶음에 선택자를 더합니다.
3. `pnpm build`, `pnpm test`, `node check/controls.js <페이지>`를 차례로 돌립니다.

라이선스: Tailwind CSS와 shadcn/ui는 MIT, 화살표 아이콘(Lucide의 chevron-down)은 ISC와 MIT입니다. 글은 `site/licenses.txt`에 있습니다.
