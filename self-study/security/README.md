# 자습서 의존성 검사

[Study supply chain](../../.github/workflows/study-supply-chain.yml)은 앱에서 쓰는 소프트웨어 목록(SBOM)을 CycloneDX 1.7 형식으로 만듭니다. 두 잠금 파일이나 브라우저 실행 파일의 기록이 바뀌면 PR과 `main`에서 검사합니다. 공식 CycloneDX CLI로 형식을 검증하고 `study-sbom`에 `study.cdx.json` 한 파일을 14일 동안 보관합니다.

매주 월요일 13시 17분(한국 시간)과 Actions의 **Run workflow**로 시작한 실행에서는 OSV-Scanner로 알려진 보안 공지도 확인합니다. OSV 서비스에 패키지 이름과 버전이 전달됩니다. 모든 라이브러리를 검사했는지 대조하고, 누락이나 보안 공지가 있으면 작업이 실패합니다. 로그의 패키지 이름, 버전과 공지 ID로 수정된 버전을 확인한 뒤 잠금 파일을 갱신하고 다시 검사합니다. 원본 교재, 데이터베이스, OSV 응답 원문은 업로드하지 않습니다.

## 포함 범위

- `pnpm-lock.yaml`은 pnpm 12가 쓴 모든 YAML 문서를 읽습니다. 첫 문서는 패키지 관리자, 다음 문서는 작업 공간의 패키지를 담습니다.
- `api/uv.lock`은 PyPI 의존성을 읽습니다. 앱 자체를 가리키는 로컬 항목은 제외합니다.
- 개발 도구와 다른 운영체제용 선택 패키지, 간접 의존성도 포함합니다. 설치된 파일의 목록이나 의존성 간 연결 관계까지 보여 주지는 않습니다.
- 두 잠금 파일 밖에서 불러오는 MuJoCo와 Pyodide는 라이브러리 버전과 핵심 파일별 SHA-256을 함께 적습니다. Pyodide용 추가 패키지의 개별 버전은 이 목록에 없습니다. 실제 실행 파일과 추가 패키지의 무결성 검사는 [교재 준비 단계](../app_tools/README.md)에서 합니다.

## 로컬에서 확인하기

`self-study/`에서 실행합니다. uv가 목록 생성에 필요한 PyYAML을 별도 환경에 설치합니다. 아래 예시는 Linux용입니다. [CycloneDX CLI](https://github.com/CycloneDX/cyclonedx-cli/releases/tag/v0.33.1)와 [OSV-Scanner](https://github.com/google/osv-scanner/releases/tag/v2.8.1)는 위 워크플로에 기록한 SHA-256을 확인한 뒤 사용합니다.

```sh
uv run --python 3.12 --no-project --script security/inventory.py /tmp/study.cdx.json
cyclonedx validate --input-file /tmp/study.cdx.json --fail-on-errors
osv-scanner scan source --verbosity error --all-packages --format json --output-file /tmp/study-osv.json /tmp/study.cdx.json
uv run --python 3.12 --no-project --script security/inventory.py /tmp/study.cdx.json --osv-report /tmp/study-osv.json
```

OSV-Scanner가 보안 공지를 찾으면 종료 코드 1을 반환합니다. 마지막 명령은 보고서를 읽어 공지 ID를 출력하고 검사 범위를 확인합니다. 두 잠금 파일만 직접 확인할 때는 아래 명령을 씁니다.

```sh
osv-scanner scan source --lockfile pnpm-lock.yaml --lockfile api/uv.lock
```
