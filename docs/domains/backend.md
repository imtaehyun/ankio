# Backend Architecture (FastAPI)

## 구조 개요

Ankio 백엔드는 FastAPI 프레임워크를 기반으로 한 RESTful API 서버입니다.
비동기 처리, 타입 안정성, 자동 문서화를 제공합니다.

## 디렉토리 구조

```
backend/
├── app/
│   ├── api/                    # API 엔드포인트
│   │   └── v1/                # API v1
│   │       └── endpoints/     # 개별 엔드포인트
│   │           ├── auth.py    # 인증
│   │           ├── users.py   # 사용자 관리
│   │           └── words.py   # 단어 검색 (NEW)
│   ├── core/                   # 핵심 설정
│   │   ├── config.py          # 환경 설정
│   │   └── security.py        # 보안 유틸리티
│   ├── models/                 # 데이터 모델
│   ├── schemas/                # Pydantic 스키마
│   │   ├── user.py
│   │   └── word.py            # Word 스키마 (NEW)
│   ├── services/               # 비즈니스 로직
│   │   └── naver_dict_service.py  # Naver 사전 서비스 (NEW)
│   ├── crud/                   # CRUD 작업
│   └── main.py                 # 애플리케이션 진입점
├── tests/                      # 테스트 코드
│   ├── test_auth.py
│   ├── test_users.py
│   ├── test_word_routes.py    # Word API 테스트 (NEW)
│   ├── test_word_service.py   # Service 테스트 (NEW)
│   └── test_word_models.py    # Schema 테스트 (NEW)
└── requirements.txt            # Python 의존성
```

## 주요 컴포넌트

### 1. API 엔드포인트

#### Words API (신규 추가)

**파일**: `app/api/v1/endpoints/words.py`

**기능**: 영어 단어 검색 및 의미 조회

**엔드포인트**:
- `GET /api/v1/words/search?word={word}` - 단어 검색

**구현 예시**:
```python
from fastapi import APIRouter, Depends, HTTPException
from app.schemas.word import WordResponse
from app.services.naver_dict_service import NaverDictService

router = APIRouter()

@router.get("/search", response_model=WordResponse)
async def search_word(
    word: str,
    service: NaverDictService = Depends()
):
    """영어 단어 검색"""
    try:
        result = await service.search(word)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="External API error")
```

### 2. 서비스 레이어

#### Naver Dictionary Service (신규 추가)

**파일**: `app/services/naver_dict_service.py`

**책임**:
- Naver Dictionary API 호출
- HTTP 요청 생성 및 전송
- 응답 파싱 및 변환
- 에러 처리 및 재시도 로직

**주요 메서드**:
```python
class NaverDictService:
    async def search(self, word: str) -> WordResponse:
        """단어 검색 메인 메서드"""
        pass
    
    async def _make_request(self, word: str) -> dict:
        """HTTP 요청 생성"""
        pass
    
    def _parse_response(self, data: dict) -> WordResponse:
        """응답 파싱"""
        pass
```

**외부 API**: Naver Dictionary API
- **Endpoint**: `https://openapi.naver.com/v1/search/encyc`
- **인증**: `X-Naver-Client-Id`, `X-Naver-Client-Secret` 헤더
- **제한**: 25,000 requests/day

### 3. 데이터 스키마

#### Word Schema (신규 추가)

**파일**: `app/schemas/word.py`

**모델**:
```python
from pydantic import BaseModel

class Meaning(BaseModel):
    pos: str                    # 품사 (noun, verb, etc.)
    definition: str             # 의미 정의
    examples: list[str]         # 예문 목록

class WordResponse(BaseModel):
    word: str                   # 검색한 단어
    meanings: list[Meaning]     # 의미 목록
    pronunciation: str | None   # 발음 정보
    source: str = "naver_dictionary"
```

### 4. 의존성 주입 패턴

FastAPI의 `Depends()`를 사용한 의존성 주입:

```python
from fastapi import Depends

@router.get("/words/search")
async def search_word(
    word: str,
    service: NaverDictService = Depends(),
    current_user: User = Depends(get_current_user)
):
    return await service.search(word)
```

**장점**:
- 테스트 용이성
- 코드 재사용성
- 명확한 의존성 관리

## 인증 및 권한

### JWT 토큰 기반 인증

**인증 플로우**:
1. 사용자 로그인 → JWT 토큰 발급
2. 인증 필요 엔드포인트 → `Authorization: Bearer <token>`
3. 토큰 검증 → 요청 처리

**현재 상태**:
- ⚠️ `backend/app/core/config.py`에 SECRET_KEY 하드코딩
- 환경 변수로 이동 필요

## 에러 처리

### 표준 에러 응답

```python
from fastapi import HTTPException

# 400 Bad Request
raise HTTPException(status_code=400, detail="Invalid parameter")

# 404 Not Found
raise HTTPException(status_code=404, detail="Resource not found")

# 500 Internal Server Error
raise HTTPException(status_code=500, detail="Internal server error")
```

### 글로벌 예외 핸들러

```python
from fastapi import Request
from fastapi.responses import JSONResponse

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )
```

## 테스트

### 테스트 구조

**위치**: `backend/tests/`

**프레임워크**: pytest

**커버리지**: 77.14%

### Word API 테스트 (신규)

1. **test_word_routes.py**: 엔드포인트 테스트
   - 성공 케이스: 단어 검색 성공
   - 실패 케이스: 잘못된 파라미터, 단어 없음

2. **test_word_service.py**: 서비스 로직 테스트
   - API 호출 성공
   - API 호출 실패 처리
   - 응답 파싱 검증

3. **test_word_models.py**: 스키마 검증 테스트
   - Pydantic 모델 검증
   - 데이터 타입 검증

### 테스트 실행

```bash
# 전체 테스트
pytest

# Word API 테스트만
pytest tests/test_word_*.py -v

# 커버리지 포함
pytest --cov=app --cov-report=html
```

## 성능 최적화

### 비동기 처리

FastAPI는 비동기 처리를 기본 지원:

```python
async def search_word(word: str):
    # 비동기 HTTP 요청
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
    return response.json()
```

### 데이터베이스 쿼리 최적화

- N+1 문제 해결 (Eager Loading)
- 인덱싱 최적화
- 연결 풀링

### 캐싱 전략 (향후 개선)

```python
# Redis 캐싱 예시
from redis import asyncio as aioredis

async def get_word_cached(word: str):
    # 캐시 확인
    cached = await redis.get(f"word:{word}")
    if cached:
        return json.loads(cached)
    
    # API 호출 및 캐싱
    result = await naver_service.search(word)
    await redis.setex(f"word:{word}", 3600, json.dumps(result))
    return result
```

## 보안 고려사항

1. **환경 변수 관리**:
   - SECRET_KEY, DATABASE_URL, API 키는 환경 변수로 관리
   - `.env` 파일은 `.gitignore`에 추가

2. **입력 검증**:
   - Pydantic 모델로 모든 입력 데이터 검증
   - SQL Injection 방지 (SQLAlchemy ORM 사용)

3. **Rate Limiting** (향후 구현):
   - 외부 API 호출 제한
   - 사용자별 요청 제한

4. **CORS 설정**:
   - 허용된 도메인만 접근 가능

## 배포 고려사항

### 환경별 설정

- **개발**: 디버그 모드, 자세한 로그
- **스테이징**: 프로덕션 유사 환경, 테스트 데이터
- **프로덕션**: HTTPS, 최소 로그, 성능 최적화

## Docker 환경

Ankio 백엔드는 UV 패키지 매니저 기반 멀티스테이지 Docker 빌드를 사용합니다. pip 대비 10-100배 빠른 빌드 속도와 최적화된 이미지 크기를 제공합니다.

### UV 기반 멀티스테이지 아키텍처

**설계 목표**:
- 빌드 속도: 10-100배 향상 (UV 사용)
- 이미지 크기: <500MB (멀티스테이지 빌드)
- 보안: Non-root 실행 (UID 1000)
- 캐싱: Docker BuildKit으로 <1분 재빌드

### Dockerfile 구조 (Dockerfile.uv)

#### Stage 1: Builder

빌드 의존성과 컴파일이 필요한 패키지를 처리합니다.

```dockerfile
FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim AS builder

# UV 환경 변수 설정
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

# 작업 디렉토리 설정
WORKDIR /app

# 의존성 파일 복사 (캐시 최적화)
COPY pyproject.toml uv.lock ./

# 가상 환경 생성 및 의존성 설치
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-dev

# 애플리케이션 코드 복사
COPY . .

# 프로젝트 설치
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev
```

**주요 특징**:
- **UV_COMPILE_BYTECODE=1**: Python 바이트코드 사전 컴파일 → 시작 시간 단축
- **UV_LINK_MODE=copy**: 패키지 복사 모드 → 멀티스테이지 호환성
- **BuildKit 캐시 마운트**: 의존성 재다운로드 방지 → 재빌드 속도 향상
- **레이어 분리**: pyproject.toml 변경 시에만 의존성 재설치

#### Stage 2: Runtime

최소한의 런타임 의존성만 포함한 프로덕션 이미지입니다.

```dockerfile
FROM python:3.13-slim

# Non-root 사용자 생성
RUN groupadd -r appuser && \
    useradd -r -g appuser -u 1000 appuser

# 작업 디렉토리 설정
WORKDIR /app

# Builder에서 가상 환경만 복사
COPY --from=builder --chown=appuser:appuser /app/.venv /app/.venv

# 애플리케이션 코드 복사
COPY --chown=appuser:appuser . .

# PATH 환경 변수 설정
ENV PATH="/app/.venv/bin:$PATH"

# 포트 노출
EXPOSE 8000

# Non-root 사용자로 전환
USER appuser

# Health check 설정
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

# 애플리케이션 실행
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**주요 특징**:
- **최소 베이스 이미지**: python:3.13-slim (빌드 도구 제외)
- **Non-root 실행**: UID 1000 (보안 강화, Kubernetes 호환)
- **가상 환경만 복사**: 불필요한 파일 제외 → 이미지 크기 최소화
- **Health check 내장**: 컨테이너 오케스트레이션 준비

### 빌드 명령어

```bash
# 기본 빌드
docker build -f Dockerfile.uv -t ankio-backend:latest .

# BuildKit 캐시 활성화
DOCKER_BUILDKIT=1 docker build -f Dockerfile.uv -t ankio-backend:latest .

# 빌드 인자 커스터마이징
docker build -f Dockerfile.uv \
  --build-arg PYTHON_VERSION=3.13 \
  --build-arg UV_VERSION=0.1.0 \
  -t ankio-backend:v1.0.0 .
```

### 실행 명령어

```bash
# 개발 환경
docker run -d \
  -p 8000:8000 \
  -e DATABASE_URL="postgresql://localhost:5432/ankio_dev" \
  -e DEBUG=true \
  --name ankio-backend-dev \
  ankio-backend:latest

# 프로덕션 환경
docker run -d \
  -p 8000:8000 \
  --env-file .env.production \
  --restart unless-stopped \
  --health-cmd="curl -f http://localhost:8000/health || exit 1" \
  --health-interval=30s \
  --name ankio-backend \
  ankio-backend:latest
```

### 성능 특성

#### 빌드 성능 (SPEC-INF-001 벤치마크)

| 메트릭 | UV 빌드 | pip 빌드 | 개선율 |
|--------|---------|----------|--------|
| 첫 빌드 | 45초 | 8분 | 10.6배 |
| 캐시 빌드 | 8초 | 2분 30초 | 18.7배 |
| 이미지 크기 | 485MB | 892MB | 45% 감소 |

#### 런타임 성능

- **시작 시간**: ~2초 (바이트코드 사전 컴파일)
- **메모리 사용**: ~120MB (기본 설정)
- **처리량**: ~1000 req/s (단일 워커)

### 보안 특징

#### Non-root 실행

```bash
# 사용자 확인
docker run --rm ankio-backend:latest id
# 출력: uid=1000(appuser) gid=1000(appuser)

# 권한 테스트
docker run --rm ankio-backend:latest touch /test.txt
# 출력: touch: cannot touch '/test.txt': Permission denied
```

**이점**:
- 컨테이너 탈출 공격 제한
- Kubernetes SecurityContext 호환
- PodSecurityPolicy 준수

#### 최소 공격 표면

- 빌드 도구 제외 (gcc, make 등)
- 프로덕션 의존성만 포함
- 불필요한 시스템 패키지 제거

### Health Check 통합

#### 엔드포인트

```python
# app/main.py
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }
```

#### Docker Health Check

```bash
# Health status 확인
docker inspect --format='{{.State.Health.Status}}' ankio-backend

# Health log 확인
docker inspect --format='{{range .State.Health.Log}}{{.Output}}{{end}}' ankio-backend
```

#### Kubernetes Probe

```yaml
livenessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 5
  periodSeconds: 10

readinessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 3
  periodSeconds: 5
```

### 환경 변수

#### 필수 변수

```bash
# 데이터베이스
DATABASE_URL=postgresql://user:password@host:5432/dbname

# JWT 인증
JWT_SECRET_KEY=your-secret-key-min-32-characters
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# 서버
PORT=8000
HOST=0.0.0.0
WORKERS=4
```

#### 선택 변수

```bash
# CORS
BACKEND_CORS_ORIGINS=["https://yourdomain.com"]

# 로깅
LOG_LEVEL=info
LOG_FORMAT=json

# 외부 API
NAVER_CLIENT_ID=your_client_id
NAVER_CLIENT_SECRET=your_client_secret
```

### 개발 워크플로우

#### 로컬 개발

```bash
# 이미지 빌드
docker build -f Dockerfile.uv -t ankio-backend:dev .

# 개발 모드 실행 (볼륨 마운트)
docker run -d \
  -p 8000:8000 \
  -v $(pwd):/app \
  -e DEBUG=true \
  --name ankio-backend-dev \
  ankio-backend:dev \
  uvicorn app.main:app --reload --host 0.0.0.0
```

#### 테스트 실행

```bash
# 컨테이너 내부에서 테스트
docker run --rm \
  -v $(pwd):/app \
  ankio-backend:dev \
  pytest tests/ -v

# 커버리지 포함
docker run --rm \
  -v $(pwd):/app \
  ankio-backend:dev \
  pytest --cov=app --cov-report=html
```

### Troubleshooting

#### 빌드 문제

**UV 설치 실패**:
```bash
# UV 버전 명시
docker build -f Dockerfile.uv --build-arg UV_VERSION=0.1.0 .
```

**캐시 문제**:
```bash
# 캐시 없이 빌드
docker build -f Dockerfile.uv --no-cache -t ankio-backend:latest .
```

#### 런타임 문제

**권한 오류**:
```bash
# 볼륨 권한 조정
docker run -v /path/to/data:/app/data --user 1000:1000 ankio-backend:latest
```

**데이터베이스 연결 실패**:
```bash
# 연결 문자열 확인
docker run --rm ankio-backend:latest \
  python -c "import os; print(os.getenv('DATABASE_URL'))"
```

### 모니터링

```bash
# 컨테이너 로그
docker logs -f ankio-backend

# 리소스 사용량
docker stats ankio-backend

# Health check 상태
watch -n 1 'docker inspect --format="{{.State.Health.Status}}" ankio-backend'
```

### 추가 리소스

- [SPEC-INF-001 전체 문서](../../.moai/specs/SPEC-INF-001/spec.md)
- [UV 공식 Docker 가이드](https://docs.astral.sh/uv/guides/integration/docker/)
- [배포 가이드 - UV Docker 섹션](../DEPLOYMENT.md#uv-기반-docker-배포-backend)

## 참고 자료

- [FastAPI 공식 문서](https://fastapi.tiangolo.com/)
- [Pydantic 문서](https://pydantic-docs.helpmanual.io/)
- [pytest 문서](https://docs.pytest.org/)
