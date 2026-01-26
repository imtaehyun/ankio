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

### Docker 컨테이너화

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 환경별 설정

- **개발**: 디버그 모드, 자세한 로그
- **스테이징**: 프로덕션 유사 환경, 테스트 데이터
- **프로덕션**: HTTPS, 최소 로그, 성능 최적화

## 참고 자료

- [FastAPI 공식 문서](https://fastapi.tiangolo.com/)
- [Pydantic 문서](https://pydantic-docs.helpmanual.io/)
- [pytest 문서](https://docs.pytest.org/)
