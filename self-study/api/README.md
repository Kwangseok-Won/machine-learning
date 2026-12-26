# 자습 기록 API

FastAPI가 페이지별 읽기 위치, 완료 표시, 북마크와 메모를 SQLite에 저장합니다.
수업 코드와 메모를 서버에서 실행하지 않습니다.

## 실행

`self-study/api`에서 실행합니다. Python 3.12 이상과 SQLite 3.35 이상이 필요합니다.
저장소 맨 위의 기계 학습 환경과 별도로 이 폴더의 `uv.lock`과 `.venv`를 씁니다.

```sh
uv sync --locked
uv run --locked python serve.py --port 8000
```

`serve.py`는 Alembic으로 데이터베이스 스키마를 최신 판으로 맞추고
`127.0.0.1`에서 Uvicorn을 시작합니다. 두 작업을 따로 하려면 아래처럼 실행합니다.

```sh
uv run --locked alembic upgrade head
uv run --locked uvicorn main:app --host 127.0.0.1 --port 8000
```

- 기본 저장 경로는 `api/var/study.sqlite3`입니다. 다른 경로를 쓰려면
  `STUDY_DB_PATH`에 파일 경로를 지정합니다. 운영할 때는 영구 저장소에 두고
  스키마를 바꾸기 전에 백업합니다.
- 웹 앱이 같은 출처의 `/api/` 요청을 전달합니다. HTTPS를 쓰는 환경에서는
  `STUDY_COOKIE_SECURE=1`을 설정합니다.
- 브라우저마다 무작위 쿠키를 발급합니다. 쿠키는 1년간 유효하며
  `HttpOnly`, `SameSite=Strict`, `Path=/api/study`를 설정합니다.
  같은 브라우저 프로필을 쓰는 사람끼리는 기록이 보입니다.
  기기 간 동기화나 계정 복구 기능은 없습니다.
- 쿠키를 지우거나 만료되면 그 브라우저에서 예전 기록에 접근할 수 없습니다.
  서버의 기록은 남습니다. 기록을 지우려면 쿠키를 없애기 전에 아래의
  `DELETE` 요청을 보냅니다. 메모는 일반 텍스트로 저장하므로 비밀 값을 적지 않습니다.

## 요청

처음에는 `GET /api/study` 응답으로 쿠키를 받은 뒤에 쓰기 요청을 보냅니다.

| 요청 | 결과 |
| --- | --- |
| `GET /api/health` | 기록 테이블을 읽을 수 있으면 `{"status":"ok"}`를 보냅니다. |
| `GET /api/study` | `entries`에 이 브라우저에서 최근에 바꾼 순서로 기록을 보냅니다. |
| `PATCH /api/study/{key}` | 보낸 필드만 바꿉니다. 첫 요청이면 기록을 만들고 전체 필드를 돌려줍니다. |
| `DELETE /api/study/{key}` | 이 브라우저의 해당 기록을 지웁니다. 기록이 없어도 204를 돌려줍니다. |
| `GET /api/openapi.json` | OpenAPI 명세를 보냅니다. |

`key`는 영문자, 숫자, `-`, `_`로 이루어진 1자부터 128자까지의 페이지 ID입니다.
`PATCH`의 JSON 본문에는 아래 필드 중 하나 이상을 넣습니다. `null`과 목록에 없는
필드는 받을 수 없습니다. 응답에는 `key`와 변경 시각 `updated_at`(UTC)이 함께 옵니다.
변경 시각의 끝에는 UTC를 뜻하는 `Z`가 붙습니다. 보내지 않은 필드는 이전 값을
유지합니다. 처음 만드는 기록에만 표의 처음 값을 적용합니다.

| 필드 | 값 | 처음 값 |
| --- | --- | --- |
| `progress` | 0부터 100까지의 정수 | `0` |
| `completed` | 완료 표시 | `false` |
| `bookmarked` | 북마크 표시 | `false` |
| `note` | 메모 5,000자 이내 | `""` |
| `anchor` | 페이지 안의 위치 512자 이내 | `""` |

JSON의 `42`와 `42.0`은 모두 정수 42로 받습니다. `"42"`, `true`, `42.5`를
`progress`로 보내면 상태 코드 422를 돌려줍니다.

## 오류와 API 명세

오류 응답은 [RFC 9457](https://www.rfc-editor.org/rfc/rfc9457)에 따라
`application/problem+json`을 사용합니다. `type`은 `about:blank`이고
`status`는 HTTP 상태 코드입니다. `title`과 `detail`에는 오류를 설명합니다.
응답에 입력한 메모나 페이지 ID, 서버의 예외 내용을 넣지 않습니다.

0.2.0부터 `PATCH`와 `DELETE`의 422 응답에서 `detail`은 문자열입니다.
기존 클라이언트가 `detail`의 배열 항목을 읽는다면 `status`로 분기하고
`detail`을 일반 텍스트로 처리합니다. `PATCH`에 빈 객체를 보내면 이전과 같이
422를 반환합니다. 명세에도 이 제약을 `minProperties: 1`로 명시했습니다.

OpenAPI 3.1 명세는 [openapi.json](openapi.json)에 있습니다. API를 고치면
아래 명령으로 다시 만든 뒤 웹 앱의 타입과 검증 코드도 갱신합니다. 데이터베이스를
열거나 서버를 띄울 필요가 없습니다.

```sh
uv run --locked python export_openapi.py
```

## 검사

```sh
uv run --locked python export_openapi.py --check
uv run --locked pytest -q
uv run --locked ruff check .
uv run --locked ruff format --check .
```

검사는 임시 데이터베이스에서 스키마 변경과 복구, 서버 재시작 후 조회, 쿠키별 분리,
동시 수정, 입력 범위와 삭제를 확인합니다.
Schemathesis와 Hypothesis가 명세에서 입력 예제를 최대 12개 만들어 저장, 조회,
삭제와 응답 형식을 확인합니다. FastAPI의 TestClient로 같은 프로세스 안에서만
실행합니다.
