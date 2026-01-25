# 영어 단어 검색 API (SPEC-API-001)

네이버 영어사전 API를 활용한 영어 단어 검색 REST API MVP 구현

## 구현 완료

### 기능
- ✅ GET /api/v1/words/search - 영어 단어 검색
- ✅ 입력 검증 (1-100자, 빈 문자열 거부)
- ✅ 타임아웃 처리 (10초)
- ✅ HTTP 에러 처리

### 테스트
- ✅ 25개 테스트 모두 통과
- ✅ 커버리지: 95.67% (목표 85% 초과)
  - app/schemas/word.py: 100%
  - app/services/naver_dict_service.py: 96%
  - app/api/v1/endpoints/words.py: 91%

### 코드 품질
- ✅ Ruff: All checks passed
- ✅ Mypy strict: Success (MVP 파일)
- ✅ Bandit: No security issues

## API 사용법

### 요청

```bash
GET /api/v1/words/search?word=hello
```

### 성공 응답 (200 OK)

```json
{
  "word": "hello",
  "found": true,
  "meanings": [
    {
      "part_of_speech": "감탄사",
      "order": "1",
      "value": "안녕하세요",
      "example_ori": "Hello, world!",
      "example_trans": "안녕하세요, 세상!"
    }
  ]
}
```

### 에러 응답

- **422 Unprocessable Entity**: 입력 검증 실패 (빈 문자열, 100자 초과)
- **503 Service Unavailable**: 외부 API 타임아웃
- **502 Bad Gateway**: 외부 API HTTP 에러

## 실행 방법

### 1. 의존성 설치

```bash
cd backend
uv pip install -e ".[dev]"
```

### 2. 서버 실행

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### 3. API 문서 확인

http://localhost:8000/docs

### 4. 테스트 실행

```bash
# 단어 검색 API 테스트만 실행
pytest tests/test_word_models.py tests/test_word_service.py tests/test_word_routes.py -v

# 커버리지 포함
pytest tests/test_word_models.py tests/test_word_service.py tests/test_word_routes.py --cov=app/schemas/word --cov=app/services/naver_dict_service --cov=app/api/v1/endpoints/words --cov-report=term-missing
```

### 5. 코드 품질 검사

```bash
# Ruff 검사
ruff check app/schemas/word.py app/services/naver_dict_service.py app/api/v1/endpoints/words.py

# Mypy 타입 체크
mypy --strict app/schemas/word.py app/services/naver_dict_service.py

# Bandit 보안 검사
bandit -r app/schemas/word.py app/services/naver_dict_service.py app/api/v1/endpoints/words.py
```

## 프로젝트 구조

```
backend/
├── app/
│   ├── api/v1/endpoints/
│   │   └── words.py              # REST 엔드포인트
│   ├── schemas/
│   │   └── word.py                # Pydantic 모델
│   └── services/
│       └── naver_dict_service.py  # Naver API 서비스
├── tests/
│   ├── test_word_models.py        # 모델 테스트
│   ├── test_word_service.py       # 서비스 테스트
│   └── test_word_routes.py        # 엔드포인트 테스트
├── docs/
│   ├── naver-api-response.md      # API 응답 구조 문서
│   └── naver-api-analysis.json    # API 분석 결과
└── scripts/
    └── test_naver_api.py          # API 분석 스크립트
```

## TDD 구현 과정

### TAG-001: Project Setup
- pyproject.toml에 의존성 추가 (bandit)
- Health check 엔드포인트 확인

### TAG-002: Naver API Analysis
- 테스트 스크립트 작성 (`scripts/test_naver_api.py`)
- API 응답 구조 분석 및 문서화
- 필수 헤더 확인 (User-Agent, Referer)

### TAG-003: Pydantic Models
- **RED**: 11개 테스트 작성 (모두 실패)
- **GREEN**: WordSearchRequest, Meaning, WordSearchResponse 구현
- **RESULT**: 11개 테스트 모두 통과

### TAG-004: API Service
- **RED**: 6개 테스트 작성 (모두 실패)
- **GREEN**: NaverDictService 구현 (httpx, timeout, HTML 제거)
- **RESULT**: 6개 테스트 모두 통과

### TAG-005: REST Endpoint
- **RED**: 8개 통합 테스트 작성 (모두 실패)
- **GREEN**: GET /api/v1/words/search 엔드포인트 구현
- **RESULT**: 8개 테스트 모두 통과

### TAG-006: Quality Validation
- ✅ 전체 테스트: 25개 통과
- ✅ 커버리지: 95.67%
- ✅ Ruff, Mypy, Bandit 모두 통과

## 개발 가이드

### 새로운 기능 추가 시

1. **RED**: 실패하는 테스트 먼저 작성
2. **GREEN**: 최소 구현으로 테스트 통과
3. **REFACTOR**: 코드 정리 및 최적화
4. **VALIDATE**: ruff, mypy, bandit 검사

### 커밋 컨벤션

- `feat:` 새로운 기능
- `fix:` 버그 수정
- `test:` 테스트 추가/수정
- `refactor:` 코드 리팩토링
- `docs:` 문서 수정

## 참고 문서

- SPEC: `.moai/specs/SPEC-API-001/spec.md`
- API 문서: `docs/naver-api-response.md`
- 분석 결과: `docs/naver-api-analysis.json`

---

**구현 일자**: 2026-01-24  
**구현 방식**: TDD (Test-Driven Development)  
**커버리지**: 95.67%
