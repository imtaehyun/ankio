# External API 통합 가이드

## 개요

Ankio는 외부 API를 활용하여 다양한 기능을 제공합니다.
현재 Naver Dictionary API가 통합되어 있으며, 향후 추가 API 통합이 계획되어 있습니다.

## 현재 통합된 API

### 1. Naver Dictionary API

#### 목적
영어 단어 검색 및 의미 조회, 예문 제공, 발음 정보 제공

#### API 정보
- **제공자**: Naver Developers
- **문서**: https://developers.naver.com/docs/serviceapi/search/encyclopedia/encyclopedia.md
- **Endpoint**: `https://openapi.naver.com/v1/search/encyc`
- **인증 방식**: Client ID + Client Secret (헤더)
- **제한**: 25,000 requests/day
- **프로토콜**: HTTPS
- **응답 형식**: JSON

#### API 키 발급 방법

1. **Naver Developers 계정 생성**:
   - https://developers.naver.com 접속
   - 네이버 계정으로 로그인

2. **애플리케이션 등록**:
   - "Application" → "애플리케이션 등록" 클릭
   - 애플리케이션 이름: "Ankio"
   - 사용 API: "검색" 선택
   - 환경 추가: "WEB 설정" (개발 서버 URL 입력)

3. **API 키 확인**:
   - 등록 완료 후 Client ID 및 Client Secret 발급
   - 안전한 곳에 보관 (환경 변수로 관리)

#### 환경 변수 설정

**backend/.env**:
```bash
# Naver Dictionary API
NAVER_CLIENT_ID=your_client_id_here
NAVER_CLIENT_SECRET=your_client_secret_here
```

**주의사항**:
- API 키는 절대 Git에 커밋하지 않기
- `.env` 파일은 `.gitignore`에 포함
- 프로덕션 환경은 시스템 환경 변수 사용

#### API 통합 아키텍처

```
┌─────────────────────────────────────────────┐
│         Ankio Backend (FastAPI)              │
│                                              │
│  ┌────────────────────────────────────────┐ │
│  │    API Router (words.py)                │ │
│  │  - 요청 검증                            │ │
│  │  - 서비스 호출                          │ │
│  └────────────────────────────────────────┘ │
│                  ▼                           │
│  ┌────────────────────────────────────────┐ │
│  │   Naver Dict Service                    │ │
│  │  - HTTP 클라이언트 (httpx)              │ │
│  │  - 요청 생성 및 전송                    │ │
│  │  - 응답 파싱                            │ │
│  │  - 에러 처리                            │ │
│  └────────────────────────────────────────┘ │
└─────────────────────────────────────────────┘
                  ▼
┌─────────────────────────────────────────────┐
│      Naver Dictionary API (External)         │
│  https://openapi.naver.com/v1/search/encyc  │
└─────────────────────────────────────────────┘
```

#### 구현 상세

**서비스 파일**: `backend/app/services/naver_dict_service.py`

**핵심 메서드**:
```python
import httpx
from app.core.config import settings

class NaverDictService:
    BASE_URL = "https://openapi.naver.com/v1/search/encyc"
    
    async def search(self, word: str) -> dict:
        """단어 검색 메인 메서드"""
        headers = {
            "X-Naver-Client-Id": settings.NAVER_CLIENT_ID,
            "X-Naver-Client-Secret": settings.NAVER_CLIENT_SECRET
        }
        
        params = {"query": word, "display": 10}
        
        async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(
                self.BASE_URL,
                headers=headers,
                params=params
            )
            
        if response.status_code == 200:
            return self._parse_response(response.json())
        else:
            raise Exception(f"API Error: {response.status_code}")
```

#### 요청 예시

**HTTP 요청**:
```http
GET /v1/search/encyc.json?query=hello&display=10 HTTP/1.1
Host: openapi.naver.com
X-Naver-Client-Id: YOUR_CLIENT_ID
X-Naver-Client-Secret: YOUR_CLIENT_SECRET
```

**cURL 예시**:
```bash
curl -X GET "https://openapi.naver.com/v1/search/encyc.json?query=hello&display=10" \
  -H "X-Naver-Client-Id: YOUR_ID" \
  -H "X-Naver-Client-Secret: YOUR_SECRET"
```

#### 응답 예시

```json
{
  "lastBuildDate": "Sat, 25 Jan 2026 21:19:32 +0900",
  "total": 1,
  "start": 1,
  "display": 1,
  "items": [
    {
      "title": "<b>Hello</b>",
      "link": "https://en.dict.naver.com/#/entry/enko/...",
      "description": "인사말 · 여보세요",
      "thumbnail": "https://...",
      "pos": "noun, interjection"
    }
  ]
}
```

#### 에러 처리

**일반적인 에러 케이스**:

1. **400 Bad Request**:
   - 원인: 잘못된 파라미터
   - 처리: 클라이언트에 400 응답

2. **401 Unauthorized**:
   - 원인: 잘못된 API 키
   - 처리: 로그 기록 및 500 응답

3. **403 Forbidden**:
   - 원인: API 사용 제한 초과
   - 처리: 캐싱 또는 대기 후 재시도

4. **404 Not Found**:
   - 원인: 검색 결과 없음
   - 처리: 클라이언트에 404 응답

5. **500 Internal Server Error**:
   - 원인: Naver API 서버 오류
   - 처리: 재시도 로직 또는 에러 응답

**에러 처리 구현**:
```python
try:
    result = await naver_service.search(word)
    return result
except httpx.TimeoutException:
    raise HTTPException(status_code=504, detail="External API timeout")
except httpx.HTTPStatusError as e:
    if e.response.status_code == 404:
        raise HTTPException(status_code=404, detail="Word not found")
    else:
        raise HTTPException(status_code=500, detail="External API error")
```

#### 속도 제한 대응

**현재 상태**:
- Naver API 제한: 25,000 requests/day
- 현재: 제한 없음 (개발 단계)

**향후 개선 계획**:

1. **Redis 캐싱**:
   ```python
   # 1시간 캐싱
   cached = await redis.get(f"word:{word}")
   if cached:
       return json.loads(cached)
   
   result = await naver_service.search(word)
   await redis.setex(f"word:{word}", 3600, json.dumps(result))
   ```

2. **Rate Limiting**:
   ```python
   from slowapi import Limiter
   
   limiter = Limiter(key_func=get_remote_address)
   
   @app.get("/api/v1/words/search")
   @limiter.limit("100/hour")
   async def search_word(word: str):
       ...
   ```

3. **요청 큐**:
   - Celery 또는 RQ를 사용한 비동기 작업 큐
   - 속도 제한 내에서 순차 처리

#### 모니터링 및 로깅

**로깅 전략**:
```python
import logging

logger = logging.getLogger(__name__)

# API 호출 로깅
logger.info(f"Naver API request: word={word}")

# 성공 로깅
logger.info(f"Naver API success: word={word}, results={len(results)}")

# 에러 로깅
logger.error(f"Naver API error: {e}", exc_info=True)
```

**모니터링 메트릭** (향후 구현):
- API 호출 횟수
- 응답 시간
- 에러 비율
- 일일 사용량

#### 테스트 전략

**유닛 테스트**:
```python
# tests/test_word_service.py
import pytest
from unittest.mock import AsyncMock, patch

@pytest.mark.asyncio
async def test_search_success():
    service = NaverDictService()
    
    # Mock HTTP 응답
    with patch("httpx.AsyncClient.get") as mock_get:
        mock_get.return_value = AsyncMock(
            status_code=200,
            json=lambda: {"items": [{"title": "hello"}]}
        )
        
        result = await service.search("hello")
        assert result["word"] == "hello"
```

**통합 테스트**:
```python
# tests/test_word_routes.py
def test_word_search_integration():
    response = client.get("/api/v1/words/search?word=hello")
    assert response.status_code == 200
    assert "meanings" in response.json()
```

## 향후 통합 예정 API

### 1. OpenAI API (계획 중)
- **목적**: AI 기반 예문 생성, 학습 추천
- **사용 케이스**: 맞춤형 예문 생성, 학습 진도 분석

### 2. Google Text-to-Speech API (계획 중)
- **목적**: 단어 발음 음성 파일 생성
- **사용 케이스**: 발음 학습, 음성 재생

### 3. Stripe API (계획 중)
- **목적**: 결제 처리
- **사용 케이스**: 프리미엄 구독, 결제 관리

## 보안 Best Practices

### 1. API 키 관리

- ✅ 환경 변수로 관리
- ✅ `.env` 파일은 `.gitignore`에 포함
- ✅ 프로덕션은 시스템 환경 변수 사용
- ✅ 정기적인 API 키 교체
- ✅ 키 노출 시 즉시 재발급

### 2. HTTPS 사용

- 모든 외부 API 호출은 HTTPS 사용
- SSL 인증서 검증 활성화

### 3. 타임아웃 설정

```python
async with httpx.AsyncClient(timeout=5.0) as client:
    response = await client.get(url)
```

### 4. 재시도 로직

```python
from tenacity import retry, stop_after_attempt, wait_exponential

@retry(
    stop=stop_after_attempt(3),
    wait=wait_exponential(multiplier=1, min=1, max=10)
)
async def api_call_with_retry(url):
    async with httpx.AsyncClient() as client:
        response = await client.get(url)
        response.raise_for_status()
        return response.json()
```

### 5. 입력 검증

- 모든 API 입력은 Pydantic으로 검증
- SQL Injection, XSS 방지

## 비용 최적화

### 캐싱 전략

1. **단기 캐싱** (1시간):
   - 자주 검색되는 단어
   - Redis 사용

2. **장기 캐싱** (1일):
   - 발음 정보
   - 기본 의미

3. **영구 캐싱**:
   - 단어 기본 정보
   - 데이터베이스 저장

### 요청 최적화

- 불필요한 API 호출 방지
- 배치 처리 (가능한 경우)
- 오프라인 대체 데이터

## 참고 자료

- [Naver Developers](https://developers.naver.com/)
- [httpx 문서](https://www.python-httpx.org/)
- [FastAPI 외부 API 통합 가이드](https://fastapi.tiangolo.com/advanced/async-sql-databases/)
