---
id: SPEC-INF-001
version: "1.0.0"
status: "implemented"
created: "2026-01-26"
updated: "2026-01-26"
implementation_date: "2026-01-26"
author: "MoAI-ADK"
priority: "high"
---

# HISTORY

| 날짜 | 버전 | 작성자 | 변경 내용 |
|------|------|--------|-----------|
| 2026-01-26 | 1.0.0 | MoAI-ADK | 초기 SPEC 생성 - Backend Docker UV 통합 |

---

# Backend Docker UV 통합

## 개요

Backend 프로젝트의 Docker 이미지 빌드 프로세스를 UV 패키지 매니저를 사용하도록 전환합니다. UV는 Rust로 작성된 고성능 Python 패키지 매니저로, pip 대비 10-100배 빠른 의존성 설치 속도를 제공합니다. Astral의 공식 Docker 통합 가이드(https://docs.astral.sh/uv/guides/integration/docker/)의 best practice를 따라 구현합니다.

## 목표

- Docker 이미지 빌드 시간 단축 (50% 이상)
- 이미지 크기 최적화 (<500MB)
- 의존성 관리 안정성 향상
- Docker 레이어 캐싱 최적화
- 보안 강화 (non-root 실행)

## 범위

**포함사항:**
- backend/Dockerfile을 UV 기반 멀티스테이지 빌드로 전환
- UV 환경 변수 최적화 설정
- .dockerignore 파일 최적화
- Docker BuildKit 캐시 마운트 활용
- 이미지 크기 및 빌드 시간 검증

**제외사항:**
- Frontend Docker 설정 변경
- Kubernetes/docker-compose 배포 설정 변경
- CI/CD 파이프라인 수정 (별도 SPEC에서 처리)

---

# EARS 요구사항

## 1. Ubiquitous Requirements (보편적 요구사항)

### REQ-INF-001-U1: UV 패키지 매니저 사용
**설명:** Backend Docker 이미지는 UV 패키지 매니저를 사용하여 Python 의존성을 설치해야 합니다.

**근거:**
- UV는 pip 대비 10-100배 빠른 의존성 설치 속도 제공
- Rust 기반으로 메모리 효율성이 높음
- pyproject.toml 및 uv.lock 파일 지원으로 재현 가능한 빌드 보장

**제약사항:**
- UV 버전: latest (Astral 공식 이미지 사용)
- Python 버전: 3.13-slim (현재 backend 버전 유지)

### REQ-INF-001-U2: 멀티스테이지 빌드
**설명:** Dockerfile은 Builder 스테이지와 Runtime 스테이지로 분리된 멀티스테이지 빌드를 사용해야 합니다.

**근거:**
- 빌드 도구와 의존성을 Runtime 이미지에서 제외하여 이미지 크기 최소화
- 보안 공격 표면 축소
- 레이어 캐싱 효율성 향상

**아키텍처:**
```
Stage 1 (Builder):
- Python 3.13-slim 베이스
- UV 바이너리 복사
- 의존성 설치 (uv sync)
- 소스 코드 복사 및 빌드

Stage 2 (Runtime):
- Python 3.13-slim 베이스
- Builder에서 .venv만 복사
- Non-root 사용자로 실행
- 최소한의 런타임 의존성만 포함
```

### REQ-INF-001-U3: Docker 레이어 캐싱 최적화
**설명:** Dockerfile은 Docker 레이어 캐싱을 최대한 활용하도록 명령어 순서를 최적화해야 합니다.

**근거:**
- 빌드 시간 단축 (캐시 히트 시 90% 이상 감소)
- CI/CD 파이프라인 효율성 향상
- 개발자 생산성 향상

**최적화 전략:**
1. pyproject.toml, uv.lock 먼저 복사
2. 의존성 설치 (변경 빈도 낮음)
3. 소스 코드 복사 (변경 빈도 높음)
4. BuildKit 캐시 마운트 사용

### REQ-INF-001-U4: .dockerignore 파일 관리
**설명:** .dockerignore 파일을 통해 불필요한 파일이 Docker 빌드 컨텍스트에 포함되지 않도록 관리해야 합니다.

**근거:**
- 빌드 컨텍스트 크기 축소로 전송 시간 단축
- 민감한 정보(.env 등) 이미지 포함 방지
- 불필요한 파일로 인한 캐시 무효화 방지

**제외 패턴:**
- `.venv/`, `__pycache__/`, `.pytest_cache/`
- `.git/`, `.github/`
- `.env`, `.env.*`
- `*.pyc`, `*.pyo`, `*.pyd`
- `.coverage`, `htmlcov/`

## 2. Event-Driven Requirements (이벤트 기반 요구사항)

### REQ-INF-001-E1: Docker 빌드 성공 검증
**조건:** Docker 이미지 빌드를 실행할 때

**동작:** 시스템은 다음을 검증해야 합니다:
- UV를 사용하여 의존성이 정상적으로 설치됨
- 멀티스테이지 빌드가 성공적으로 완료됨
- 최종 이미지가 정상적으로 생성됨
- 빌드 과정에서 에러나 경고가 발생하지 않음

**검증 방법:**
```bash
docker build -t ankio-backend:test -f backend/Dockerfile backend/
docker images | grep ankio-backend
```

### REQ-INF-001-E2: 컨테이너 시작 검증
**조건:** Docker 컨테이너를 시작할 때

**동작:** 시스템은 다음을 검증해야 합니다:
- 컨테이너가 정상적으로 시작됨
- Health check가 성공적으로 통과됨
- 애플리케이션이 정상적으로 응답함
- Non-root 사용자(appuser)로 프로세스가 실행됨

**검증 방법:**
```bash
docker run -d --name test-backend ankio-backend:test
docker ps | grep test-backend
docker exec test-backend whoami  # 출력: appuser
curl http://localhost:8000/health
```

### REQ-INF-001-E3: 캐시 마운트 동작 검증
**조건:** Docker BuildKit 캐시 마운트를 사용할 때

**동작:** 시스템은 다음을 검증해야 합니다:
- UV 캐시가 빌드 간 재사용됨
- 캐시 히트 시 의존성 다운로드가 스킵됨
- 두 번째 빌드가 첫 번째 빌드보다 현저히 빠름

**검증 방법:**
```bash
# 첫 번째 빌드 시간 측정
time docker build -t ankio-backend:test1 backend/

# 두 번째 빌드 시간 측정 (캐시 활용)
time docker build -t ankio-backend:test2 backend/
```

## 3. State-Driven Requirements (상태 기반 요구사항)

### REQ-INF-001-S1: 이미지 크기 제약
**상태:** Docker 이미지가 생성된 후

**조건:** 최종 런타임 이미지의 크기는 500MB 이하여야 합니다.

**근거:**
- 빠른 이미지 pull 속도
- 스토리지 비용 절감
- 보안 공격 표면 축소

**측정 방법:**
```bash
docker images ankio-backend:latest --format "{{.Size}}"
```

### REQ-INF-001-S2: 빌드 시간 제약
**상태:** Docker 이미지 빌드 시

**조건:** 캐시 히트 시 빌드 시간은 1분 이하여야 합니다.

**근거:**
- 개발자 생산성 향상
- CI/CD 파이프라인 효율성
- 빠른 피드백 루프

**측정 방법:**
```bash
time docker build --no-cache -t ankio-backend:nocache backend/
time docker build -t ankio-backend:cached backend/
```

## 4. Unwanted Behaviors (원치 않는 동작)

### REQ-INF-001-W1: Root 사용자 실행 금지
**설명:** 컨테이너는 root 사용자로 실행되어서는 안 됩니다.

**근거:**
- 보안 best practice 준수
- 컨테이너 탈출 공격 위험 최소화
- 권한 상승 공격 방어

**방지 방법:**
- Dockerfile에 명시적으로 appuser 생성
- USER appuser 지시어로 전환
- 실행 시 whoami 명령으로 검증

### REQ-INF-001-W2: 민감 정보 포함 금지
**설명:** Docker 이미지에는 .env 파일, API 키, 비밀번호 등 민감한 정보가 포함되어서는 안 됩니다.

**근거:**
- 이미지 레이어는 삭제해도 git history처럼 복구 가능
- 레지스트리에 푸시 시 노출 위험
- 규정 준수 요구사항

**방지 방법:**
- .dockerignore에 .env* 패턴 추가
- docker history 명령으로 레이어 검증
- Secrets는 환경 변수나 Docker secrets로 주입

### REQ-INF-001-W3: 개발 의존성 포함 금지
**설명:** 런타임 이미지에는 pytest, black, mypy 등 개발 의존성이 포함되어서는 안 됩니다.

**근거:**
- 이미지 크기 최소화
- 보안 공격 표면 축소
- 런타임 성능 최적화

**방지 방법:**
- uv sync --no-dev 플래그 사용
- 멀티스테이지 빌드로 개발 도구 격리
- pip list 명령으로 설치된 패키지 검증

## 5. Optional Requirements (선택적 요구사항)

### REQ-INF-001-O1: Health Check 엔드포인트
**설명:** 컨테이너는 /health 엔드포인트를 통해 상태 확인이 가능해야 합니다.

**근거:**
- Kubernetes liveness/readiness probe 지원
- 로드 밸런서 헬스 체크
- 모니터링 시스템 통합

**구현:**
```dockerfile
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:${PORT}/health || exit 1
```

### REQ-INF-001-O2: 빌드 아규먼트 지원
**설명:** Dockerfile은 Python 버전, UV 버전 등을 빌드 시 커스터마이즈할 수 있도록 ARG를 지원해야 합니다.

**근거:**
- 유연한 버전 관리
- 다양한 환경에서 동일한 Dockerfile 재사용
- CI/CD 파이프라인에서 버전 제어

**구현:**
```dockerfile
ARG PYTHON_VERSION=3.13
ARG UV_VERSION=latest
FROM python:${PYTHON_VERSION}-slim AS builder
COPY --from=ghcr.io/astral-sh/uv:${UV_VERSION} /uv /usr/local/bin/uv
```

---

# 기술 사양

## UV 환경 변수

| 환경 변수 | 값 | 설명 |
|-----------|-------|------|
| UV_LINK_MODE | copy | 심볼릭 링크 대신 복사 사용 (Docker 호환성) |
| UV_COMPILE_BYTECODE | 1 | .pyc 파일 미리 컴파일 (시작 속도 향상) |
| UV_NO_DEV | 1 | 개발 의존성 제외 |
| UV_SYSTEM_PYTHON | 1 | 시스템 Python 사용 (가상환경 불필요) |

## Dockerfile 구조

### Stage 1: Builder
```dockerfile
FROM python:3.13-slim AS builder

# UV 설치
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# 작업 디렉토리 설정
WORKDIR /app

# UV 환경 변수 설정
ENV UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1

# 의존성 파일만 먼저 복사 (레이어 캐싱)
COPY pyproject.toml uv.lock ./

# 의존성 설치 (캐시 마운트 사용)
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-install-project --no-dev

# 소스 코드 복사
COPY . .

# 프로젝트 설치
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --locked --no-dev
```

### Stage 2: Runtime
```dockerfile
FROM python:3.13-slim AS runtime

# 작업 디렉토리 설정
WORKDIR /app

# Non-root 사용자 생성
RUN groupadd -r appuser && \
    useradd -r -g appuser appuser

# Builder에서 가상환경만 복사
COPY --from=builder --chown=appuser:appuser /app/.venv /app/.venv
COPY --from=builder --chown=appuser:appuser /app /app

# 환경 변수 설정
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONUNBUFFERED=1 \
    PORT=8000

# Non-root 사용자로 전환
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:${PORT}/health || exit 1

# 포트 노출
EXPOSE ${PORT}

# 애플리케이션 시작
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## .dockerignore 패턴

```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
.venv/
venv/
ENV/
env/

# Testing
.pytest_cache/
.coverage
htmlcov/
.tox/

# IDEs
.vscode/
.idea/
*.swp
*.swo

# Git
.git/
.github/
.gitignore

# Environment
.env
.env.*

# Documentation
docs/
*.md

# Logs
*.log
```

---

# 제약사항

## 기술적 제약사항
- Docker BuildKit 필수 (DOCKER_BUILDKIT=1 또는 Docker 20.10+)
- Python 3.13 호환 의존성 필요
- UV는 Linux amd64/arm64 플랫폼 지원

## 운영 제약사항
- 기존 docker-compose.yml은 변경하지 않음
- 환경 변수 주입 방식은 유지
- 포트 매핑은 기존과 동일하게 유지

## 보안 제약사항
- 모든 컨테이너는 non-root로 실행
- 민감 정보는 이미지에 포함 금지
- Health check 엔드포인트는 인증 불필요

---

# 추적성

## 관련 문서
- UV Docker 통합 가이드: https://docs.astral.sh/uv/guides/integration/docker/
- Docker 멀티스테이지 빌드: https://docs.docker.com/build/building/multi-stage/
- Docker BuildKit: https://docs.docker.com/build/buildkit/

## 관련 이슈
- 없음 (초기 SPEC)

## 의존 SPEC
- 없음 (독립적인 인프라 개선)

---

# 용어 정의

| 용어 | 정의 |
|------|------|
| UV | Astral에서 개발한 Rust 기반 Python 패키지 매니저 |
| 멀티스테이지 빌드 | Docker에서 여러 FROM 문을 사용하여 빌드와 런타임을 분리하는 기법 |
| BuildKit | Docker의 차세대 빌드 엔진 (캐시 마운트, 병렬 빌드 지원) |
| 레이어 캐싱 | Docker 이미지 레이어를 재사용하여 빌드 속도를 향상시키는 메커니즘 |
| Non-root 실행 | 보안을 위해 컨테이너를 일반 사용자 권한으로 실행하는 best practice |