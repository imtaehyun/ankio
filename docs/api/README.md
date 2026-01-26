# Ankio API 문서

## 개요

Ankio 백엔드 API는 FastAPI 프레임워크를 기반으로 구축된 RESTful API입니다.
자동 문서화, 타입 검증, 그리고 고성능을 제공합니다.

## 기본 정보

- **Base URL**: `http://localhost:8000`
- **API Version**: v1
- **문서 엔드포인트**:
  - Swagger UI: `http://localhost:8000/docs`
  - ReDoc: `http://localhost:8000/redoc`
  - OpenAPI Schema: `http://localhost:8000/openapi.json`

## 인증

⚠️ **보안 경고**: 현재 `backend/app/core/config.py`에 하드코딩된 SECRET_KEY가 있습니다.
프로덕션 배포 전에 반드시 환경 변수로 변경해야 합니다.

### JWT 토큰 인증

```
Authorization: Bearer <token>
```

## 주요 엔드포인트

### 1. 헬스 체크

```
GET /
```

**응답 예시**:
```json
{
  "message": "FastAPI Running"
}
```

### 2. 사용자 관리

#### 사용자 목록 조회

```
GET /api/v1/users/
```

**요청 파라미터**:
- `skip` (int, optional): 건너뛸 레코드 수 (기본값: 0)
- `limit` (int, optional): 반환할 최대 레코드 수 (기본값: 100)

**응답 스키마**:
```json
[
  {
    "id": "string",
    "username": "string",
    "email": "string",
    "is_active": true,
    "created_at": "2026-01-23T12:00:00Z"
  }
]
```

#### 사용자 생성

```
POST /api/v1/users/
```

**요청 본문**:
```json
{
  "username": "string",
  "email": "user@example.com",
  "password": "string"
}
```

**응답 스키마**:
```json
{
  "id": "string",
  "username": "string",
  "email": "string",
  "is_active": true,
  "created_at": "2026-01-23T12:00:00Z"
}
```

### 3. 인증

#### 로그인

```
POST /api/v1/auth/login
```

**요청 본문**:
```json
{
  "username": "string",
  "password": "string"
}
```

**응답 스키마**:
```json
{
  "access_token": "string",
  "token_type": "bearer",
  "expires_in": 3600
}
```

#### 토큰 갱신

```
POST /api/v1/auth/refresh
```

**요청 헤더**:
```
Authorization: Bearer <refresh_token>
```

**응답 스키마**:
```json
{
  "access_token": "string",
  "token_type": "bearer"
}
```

### 4. 영어 단어 검색

#### 단어 검색

```
GET /api/v1/words/search
```

**설명**: 네이버 사전 API를 활용하여 영어 단어를 검색하고 의미, 예문, 발음 정보를 제공합니다.

**Query Parameters**:
- `word` (string, required): 검색할 영어 단어

**요청 예시**:
```bash
curl "http://localhost:8000/api/v1/words/search?word=hello"
```

**응답 스키마**:
```json
{
  "word": "hello",
  "meanings": [
    {
      "pos": "noun",
      "definition": "인사말",
      "examples": [
        "Hello, how are you?",
        "She said hello to everyone."
      ]
    },
    {
      "pos": "interjection",
      "definition": "여보세요 (전화)",
      "examples": [
        "Hello? Is anyone there?"
      ]
    }
  ],
  "pronunciation": "/həˈloʊ/",
  "source": "naver_dictionary"
}
```

**에러 응답**:
- `400 Bad Request`: 검색어가 제공되지 않음
  ```json
  {
    "detail": "Word parameter is required"
  }
  ```
- `404 Not Found`: 단어를 찾을 수 없음
  ```json
  {
    "detail": "Word not found in dictionary"
  }
  ```
- `500 Internal Server Error`: 외부 API 오류
  ```json
  {
    "detail": "External dictionary API error"
  }
  ```

**구현 세부사항**:
- **서비스**: `app/services/naver_dict_service.py`
- **엔드포인트**: `app/api/v1/endpoints/words.py`
- **스키마**: `app/schemas/word.py`
- **외부 API**: Naver Dictionary API

**테스트**:
```bash
# 백엔드 디렉토리에서
cd backend
pytest tests/test_word_routes.py -v
pytest tests/test_word_service.py -v
pytest tests/test_word_models.py -v
```

## 에러 응답

### 표준 에러 스키마

```json
{
  "detail": "string",
  "status_code": 400,
  "type": "validation_error"
}
```

### 일반적인 상태 코드

- `200 OK`: 요청 성공
- `201 Created`: 리소스 생성 성공
- `400 Bad Request`: 잘못된 요청
- `401 Unauthorized`: 인증 필요
- `403 Forbidden`: 권한 없음
- `404 Not Found`: 리소스를 찾을 수 없음
- `422 Unprocessable Entity`: 검증 오류
- `500 Internal Server Error`: 서버 오류

## 페이지네이션

목록 조회 엔드포인트는 다음과 같은 페이지네이션을 지원합니다:

**요청 파라미터**:
- `skip`: 건너뛸 항목 수
- `limit`: 페이지당 항목 수

**응답 헤더**:
- `X-Total-Count`: 전체 항목 수
- `X-Page`: 현재 페이지
- `X-Per-Page`: 페이지당 항목 수

## 개발 가이드

### 새 엔드포인트 추가하기

1. `backend/app/api/v1/endpoints/` 디렉토리에 새 라우터 파일 생성
2. Pydantic 모델로 요청/응답 스키마 정의
3. 라우터 함수 구현
4. `backend/app/api/v1/api.py`에 라우터 등록

### 예시 코드

**Pydantic 모델 정의**:
```python
# backend/app/schemas/item.py
from pydantic import BaseModel
from datetime import datetime

class ItemBase(BaseModel):
    title: str
    description: str | None = None

class ItemCreate(ItemBase):
    pass

class Item(ItemBase):
    id: str
    created_at: datetime

    class Config:
        orm_mode = True
```

**엔드포인트 구현**:
```python
# backend/app/api/v1/endpoints/items.py
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app import crud, schemas
from app.api import deps

router = APIRouter()

@router.post("/", response_model=schemas.Item)
def create_item(
    item: schemas.ItemCreate,
    db: Session = Depends(deps.get_db),
    current_user: schemas.User = Depends(deps.get_current_user)
):
    return crud.item.create(db=db, obj_in=item, owner_id=current_user.id)
```

## 테스트

### Swagger UI로 테스트

1. 서버 실행: `cd backend && python -m uvicorn app.main:app --reload`
2. 브라우저에서 `http://localhost:8000/docs` 접속
3. 원하는 엔드포인트 선택
4. "Try it out" 클릭
5. 파라미터 입력 후 "Execute" 클릭

### cURL로 테스트

```bash
# 헬스 체크
curl http://localhost:8000/

# 로그인
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "user", "password": "password"}'

# 인증된 요청
curl http://localhost:8000/api/v1/users/ \
  -H "Authorization: Bearer <your_token>"
```

## 보안 고려사항

1. **SECRET_KEY 관리**: 환경 변수 사용 필수
2. **CORS 설정**: 허용된 도메인만 접근 가능하도록 설정
3. **Rate Limiting**: API 남용 방지를 위한 속도 제한 구현
4. **입력 검증**: Pydantic 모델로 모든 입력 데이터 검증
5. **SQL Injection 방지**: SQLAlchemy ORM 사용
6. **HTTPS 사용**: 프로덕션에서는 반드시 HTTPS 사용

## 참고 자료

- [FastAPI 공식 문서](https://fastapi.tiangolo.com/)
- [Pydantic 문서](https://pydantic-docs.helpmanual.io/)
- [SQLAlchemy 문서](https://www.sqlalchemy.org/)