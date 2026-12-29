# HB Robotics Knowledge Base (hbkb/)

2026-12-10에 실행 hbkb(`workflow/hbkb.js`)가 만든 폴더입니다. 학습자는 그날 "용어 기준 및 참고 자료 사이트 추가 https://wimblerobotics.github.io/"라고 했습니다. 이 폴더에는 그 사이트(아래에서 지식 베이스, 줄여서 KB)를 받아 읽은 기록, 자습서의 용어 기준, 장 페이지에서 KB로 거는 링크, 사이트 페이지 `hbkb`(묶음 참고 자료)의 원본이 있습니다.

- KB에는 라이선스가 없습니다(`sources.md` 3절). 그래서 KB의 글은 git에 넣지 않는 `web/`에만 두고, 페이지에는 우리가 쓴 한국어 요약, KB의 글 제목과 용어와 태그, 링크만 둡니다. 글이나 문단을 옮기지 않습니다.
- `digest/*.json`의 `points_ko`는 처음에 KB 글의 요점 목록("Distilled Takeaways")을 거의 그대로 옮긴 한국어였습니다. 단계 check:kb가 2026-12-10에 200쪽의 `points_ko`와 118쪽의 `summary_ko`를 우리 말로 다시 썼습니다(`check/kb.md`). 그 뒤 주 세션이 모든 문자열 칸을 훑었고, 60자를 넘는 영어는 슬러그 목록과 출처 URL뿐이었습니다. 그래서 `digest/`는 커밋합니다. 페이지는 `summary_ko`의 첫 문장만 씁니다.
- 출처 기록은 `sources.md`, 상태와 남은 일은 `STATE.md`에 있습니다.

## 파일

| 경로 | 내용 | 만든 곳 |
| --- | --- | --- |
| `web/` | KB의 사본(git 제외): `html/<path>/index.html`, `text/<path>.md`, `inventory.json` | `tools/fetch_kb.py`, 2026-12-10 11:11부터 11:14까지 |
| `kb_pages.json` | 223쪽의 목록(path, url, title, section, tags, 글자 수). 글은 없습니다. `web/` 없이 도는 빌드와 검사가 KB 경로를 여기서 확인합니다 | `tools/kb_pages.py` |
| `digest/nav-a.json`, `nav-b.json`, `hw.json`, `sw.json` | 네 읽기 단계의 기록: 쪽마다 한국어 요약(`summary_ko`), 요점(`points_ko`), 용어, 의문(`doubts`), 원 출처, 그리고 읽은 범위의 표(`read`) | 단계 read:nav-a, read:nav-b, read:hw, read:sw |
| `work/our_sections.tsv`, `work/our_terms.tsv` | 우리 페이지의 절 목록과 "한국어(English)" 쌍의 목록 | `tools/our_sections.py`, `tools/term_pairs.py` |
| `roadmap.json` | 용어의 참고 사이트 로보틱스 로드맵(2026-12-23): 주소와 라이선스, 우리 용어 93개를 풀어 주는 강의, 책의 장과 이어지는 강의 41개와 한 줄 소개, 확인해서 우리 페이지에 넣은 강의의 자리(`ours`). 손으로 고칩니다 | 클라우드 메인 세션 |
| `terms.json`, `terms.md` | 용어 기준: 규칙 9개, 묶음 12개, 용어 187개, 우리 원본에서 기준과 다르게 쓴 곳 21곳 | 단계 kb:terms, check:ours, `tools/make_terms.py` |
| `links.json`, `links.md` | 장 페이지의 「바깥 참고」 링크 113개(절 67곳, 페이지 15개, 2026-12-22)와 장별 읽기 지도 | 단계 kb:map, check:ours, 두 번의 site:join, `tools/build_links.py` |
| `tools/build_links.py` | `links.json`과 `links.md`를 쓰는 스크립트. 단계 check:ours가 임시 폴더에서 쓰던 것에 단계 site:join의 고침(ch4#s17의 까닭)을 넣어 2026-12-10에 옮겼습니다. 같은 `made` 값을 주면 두 파일이 바이트까지 같게 나옵니다 | 주 세션 |
| `sources.md` | 출처 기록: KB가 무엇이고 누가 꾸리는지, 저장소와 라이선스, 받고 읽은 방법, 읽지 못한 것 | 단계 kb:page |
| `page/build.py` | 페이지 빌드(표준 라이브러리만). `midterm/build.py`의 머리, 스타일, 스크립트를 가져다 씁니다 | 단계 kb:page |
| `page/content/*.html` | 페이지의 글 여섯 절(intro, terms, map, roadmap, all, method) | 단계 kb:page |
| `page/content/lines.json` | 「HB 글 모두 보기」의 한 줄 요약 가운데 바꾼 23쪽(용어 기준의 한국어, 받은 쪽의 사실, 문장에 남은 마크다운 기호) | 단계 kb:page |
| `page/test_page.py` | 만든 페이지를 데이터와 따로 견주는 검사 | 단계 kb:page |
| `out/hbkb.html` | 만든 페이지(완결된 HTML 한 파일). 단계 site:join이 사이트에 넣을 원본입니다 | `page/build.py` |

`digest/`를 다시 만드는 스크립트는 없습니다. 네 읽기 단계가 KB를 읽으며 직접 썼습니다. `links.json`과 `links.md`는 `tools/build_links.py`로 다시 만듭니다(`$PY -I -B -X utf8 tools/build_links.py <made> [<출력 폴더>]`, `made`는 `2026-12-10T13:47+09:00` 꼴).

## 명령

```bash
# PY=C:/opt/sesac/machine-learning/.venv/Scripts/python.exe
# hbkb/ 안에서. -I는 PYTHON* 환경 변수를 무시하므로 -B를 함께 줍니다
$PY -I -B -X utf8 tools/fetch_kb.py       # web/: sitemap.xml의 모든 쪽 (--delay <초>, --only <path> ...)
$PY -I -B -X utf8 tools/kb_pages.py       # kb_pages.json
$PY -I -B -X utf8 tools/our_sections.py   # work/our_sections.tsv (site/anchors.json과 site/pages.json을 읽습니다)
$PY -I -B -X utf8 tools/term_pairs.py     # work/our_terms.tsv
$PY -I -B -X utf8 tools/make_terms.py     # terms.json, terms.md; 마지막 줄 OK. web/이 있어야 합니다(없으면 위의 fetch_kb.py로 받습니다). 찾는 페이지는 스크립트의 KEYS, 파일은 site/pages.json의 source
# hbkb/page/ 안에서
$PY -X utf8 build.py                      # out/hbkb.html; 마지막 줄은 OK로 시작합니다 (--check: 쓰지 않고 검사만)
$PY -X utf8 test_page.py                  # 마지막 줄 ALL CHECKS PASSED (test_page.py <다른 html>로 사본도 검사합니다)
node ../../robotics/ch4/page/check_page.js ../out/hbkb.html <빈 임시 폴더> 0   # 헤드리스 Edge, 1280과 400 px, 밝은 화면과 어두운 화면
```

`check_page.js`는 페이지를 작은 문서 틀에 감싸서 엽니다. 이 페이지는 완결된 문서라서 틀 안에 문서가 하나 더 들어가지만, 브라우저가 겹친 태그를 무시하므로 결과는 같았습니다(2026-12-10). 사이트에 들어간 뒤에는 `site/check_site.js`가 이 페이지를 사이트 안에서 봅니다.

## 페이지 빌드가 멈추는 경우

`build.py`는 아래 가운데 하나라도 있으면 아무것도 쓰지 않고 문제를 모두 적고 멈춥니다.

- 금지한 글자와 구문: 줄표, 느낌표, 이모지, 부정으로 대조하는 구문(목록은 `site/see_also.py`의 `copy_problems`에 있습니다)
- 페이지 글의 문장이 합니다체로 끝나지 않을 때(괄호와 낫표 안은 따로 나누지 않습니다)
- 우리가 쓴 글(`content/`, 한 줄 요약, 머리말, 꼬리말)에 용어 기준과 다른 한국어가 있을 때: `terms.json`의 「다른 말」, `build.py`의 `EXTRA_VARIANTS`(코스트맵, 좌표계 나무, 경계 상자, 외부 매개변수 등), 컨트롤러(마이크로컨트롤러는 그대로 둡니다). `terms.json`과 `links.json`에서 온 글은 금지 글자와 합니다체만 봅니다
- KB 경로가 `kb_pages.json`에 없을 때, 우리 절이 `site/anchors.json`에 없거나 그 페이지가 사이트에 들어가지 않았을 때
- 채우지 못한 표시 `{{...}}`, 겹치는 id, 같은 페이지 링크의 대상이 없을 때, 바깥 링크에 `target="_blank"`와 `rel="noopener"`가 없을 때, 700 KB를 넘을 때

## 글을 고칠 때

- 글은 `page/content/*.html`에 있습니다. `{{terms}}`처럼 이름만 있는 표시는 `build.py`가 데이터에서 센 수로 채우고, `{{kb:<path>}}`는 KB 글의 제목 링크, `{{our:<key>#<anchor>}}`는 우리 절의 링크가 됩니다. 수는 `<span class="n" data-count="<이름>">`로 들어가고, `test_page.py`가 데이터에서 다시 세어 견줍니다.
- 「HB 글 모두 보기」의 한 줄 요약은 `digest/*.json`의 `summary_ko` 첫 문장입니다. 바꿀 때는 `content/lines.json`에 그 쪽의 경로와 새 문장을 적습니다.
- 날짜(2026-12-10 꼴)는 줄이 바뀌지 않도록 `build.py`가 감쌉니다.
