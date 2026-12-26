# 앱에서 자습서와 실습 준비하기

`self-study/`에서 Python 3.12 이상으로 실행합니다. 표준 라이브러리만 씁니다.

```sh
python3 -B app_tools/prepare.py
python3 -B app_tools/test_prepare.py
```

- 앱용 사본은 `portal/public/course/`에 만듭니다. 자습서를 갱신하면 위 명령을 다시 실행합니다. 첫 실행에는 인터넷 연결과 수 분이 필요합니다. `app_tools/.cache/`에 받은 파일을 보관합니다. 이미 검사한 내용과 검사 코드가 그대로면 긴 공개본 검사를 건너뜁니다.
- `site/build_pages.py`가 `site/public.json`의 공개 범위에 따라 `site/out/`에서 페이지를 만듭니다. 링크, 단원 앵커, 공개하면 안 되는 내용을 검사합니다. `site/out/`에 게시 목록에 없는 파일이 있으면 멈춥니다. 검사와 다운로드가 끝나야 앱용 사본을 교체합니다. 두 경로 모두에 개인 파일을 두지 마세요.
- 교안 그림, MuJoCo 실행 파일, 실험실 ZIP이 없으면 이 저장소의 [공개판 60](https://github.com/Kwangseok-Won/machine-learning/tree/dc3ee8771cfd9268faf0be54e798169020971775)에서 받습니다. 기존 빌드의 크기와 SHA-256 기록을 확인합니다. 실험실 녹화는 현재 브랜치의 `robotics/lab/data/rec/`를 씁니다. 교안 이미지가 바뀌면 새 공개판의 커밋으로 `prepare.py`의 `ARCHIVE`를 갱신합니다.
- 기존 3장은 `/course/day2/index.html`입니다. `/course/runner/index.html`은 3장 실행판(`robotics/day2/page/kinematics.html`)에 같은 탐색 단추와 CodeMirror를 붙입니다. 직접 확인할 때는 첫 코드 예제를 서버에서 `/course/runner/index.html#code-b01_two_questions.py`로 열고 실행 단추를 누릅니다. 브라우저에서 입력한 코드가 실행되므로 확인한 코드만 실행하세요.
- 3장 실행판과 공용 Python 실행기는 Pyodide 0.28.3을 함께 씁니다. 기본 파일 목록은 3장 `publish_files.json`에 있습니다. `prepare.py`는 `EXTRA_PACKAGES`와 그 의존성도 확인해서 `course/runner/pyodide/`에 둡니다. `pyodide.json`의 SHA-256 다섯 개는 같은 버전의 npm 배포본과 대조했습니다. 나머지 패키지의 SHA-256은 `pyodide-lock.json`에 있습니다. 버전을 바꿀 때는 3장 실행판과 이 기록, `prepare.py`의 `PYODIDE`, `decks/interactive/python_worker.js`의 CDN 경로를 함께 갱신합니다. 기존 자습서의 외부 글꼴, MathJax, 일부 3D 실습은 사용 중에도 인터넷 연결이 필요합니다.
