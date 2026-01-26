# Ankio 시스템 아키텍처

## 개요

Ankio는 영어 학습 서비스를 위한 모던 웹 애플리케이션입니다.
Next.js 프론트엔드, FastAPI 백엔드, 그리고 Convex 실시간 데이터베이스로 구성되어 있습니다.

## 시스템 구조

```
┌─────────────────────────────────────────────────────────┐
│                      Client (Browser)                    │
│                                                          │
│  ┌──────────────────────────────────────────────────┐   │
│  │              Next.js Frontend (Port 3000)         │   │
│  │  - React 18 Components                           │   │
│  │  - TypeScript                                    │   │
│  │  - TailwindCSS                                   │   │
│  │  - Convex React Client                          │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
                           │
                           ├───────────────┬──────────────┐
                           ▼               ▼              ▼
┌─────────────────────────────┐ ┌──────────────┐ ┌──────────────┐
│   FastAPI Backend           │ │    Convex    │ │   External   │
│     (Port 8000)             │ │   Database   │ │     APIs     │
│                             │ │              │ │              │
│  - RESTful API              │ │  - Real-time │ │  - OAuth     │
│  - JWT Authentication       │ │  - WebSocket │ │  - Payment   │
│  - Business Logic           │ │  - Serverless│ │  - AI/ML     │
│  - Data Validation          │ │              │ │              │
└─────────────────────────────┘ └──────────────┘ └──────────────┘
                │
                ▼
┌─────────────────────────────┐
│    PostgreSQL Database      │
│      (Development)          │
│                             │
│  - User Data                │
│  - Application Data         │
│  - Session Management       │
└─────────────────────────────┘
```

## 기술 스택

### 프론트엔드 (Frontend)

| 기술 | 버전 | 용도 |
|------|------|------|
| Next.js | 14.x | React 프레임워크 |
| React | 18.x | UI 컴포넌트 라이브러리 |
| TypeScript | 5.x | 타입 안정성 |
| TailwindCSS | 3.x | 스타일링 |
| Convex | 1.x | 실시간 데이터 동기화 |
| Axios | 1.x | HTTP 클라이언트 |

### 백엔드 (Backend)

| 기술 | 버전 | 용도 |
|------|------|------|
| FastAPI | 0.104+ | 웹 프레임워크 |
| Python | 3.11+ | 프로그래밍 언어 |
| SQLAlchemy | 2.x | ORM |
| Pydantic | 2.x | 데이터 검증 |
| Uvicorn | 0.24+ | ASGI 서버 |
| JWT | - | 인증 토큰 |

### 데이터베이스 (Database)

| 기술 | 용도 |
|------|------|
| Convex | 실시간 데이터, 채팅, 알림 |
| PostgreSQL | 사용자 데이터, 트랜잭션 |
| Redis (예정) | 캐싱, 세션 관리 |

## 디렉토리 구조

```
ankio/
├── frontend/                 # Next.js 프론트엔드
│   ├── app/                 # App Router 페이지
│   │   ├── layout.tsx      # 루트 레이아웃
│   │   └── page.tsx        # 홈페이지
│   ├── components/          # 재사용 가능한 컴포넌트
│   ├── hooks/              # 커스텀 React 훅
│   ├── lib/                # 유틸리티 함수
│   ├── styles/             # 글로벌 스타일
│   └── public/             # 정적 파일
│
├── backend/                 # FastAPI 백엔드
│   ├── app/
│   │   ├── api/            # API 엔드포인트
│   │   │   └── v1/        # v1 API 버전
│   │   ├── core/          # 핵심 설정
│   │   │   └── config.py # ⚠️ SECRET_KEY 하드코딩 (수정 필요)
│   │   ├── models/        # SQLAlchemy 모델
│   │   ├── schemas/       # Pydantic 스키마
│   │   ├── crud/          # CRUD 작업
│   │   └── main.py        # 애플리케이션 진입점
│   ├── tests/             # 테스트 코드
│   └── requirements.txt   # Python 의존성
│
├── convex/                  # Convex 설정
│   ├── _generated/         # 자동 생성 파일
│   ├── schema.ts          # 데이터 스키마
│   └── functions/         # 서버리스 함수
│
└── docs/                    # 프로젝트 문서
    ├── api/                # API 문서
    ├── architecture/       # 아키텍처 문서
    └── guides/            # 개발 가이드
```

## 핵심 컴포넌트

### 1. 인증 시스템

**JWT 기반 인증 플로우**:

```
1. 사용자 로그인 요청
   └─> POST /api/v1/auth/login

2. 백엔드 검증
   └─> 사용자 정보 확인
   └─> JWT 토큰 생성

3. 토큰 반환
   └─> access_token (15분)
   └─> refresh_token (7일)

4. 인증된 요청
   └─> Authorization: Bearer <token>

5. 토큰 갱신
   └─> POST /api/v1/auth/refresh
```

### 2. 실시간 데이터 동기화 (Convex)

**Convex 통합**:

```
1. 클라이언트 연결
   └─> ConvexProvider 초기화

2. 실시간 구독
   └─> useQuery() 훅 사용
   └─> 자동 업데이트

3. 데이터 변경
   └─> useMutation() 훅 사용
   └─> 모든 클라이언트 동기화

4. 오프라인 지원
   └─> 로컬 캐싱
   └─> 재연결 시 동기화
```

### 3. API 게이트웨이 패턴

**요청 처리 플로우**:

```
1. 클라이언트 요청
   └─> Next.js API Routes

2. 요청 프록시
   └─> 백엔드 API 호출
   └─> 에러 핸들링

3. 응답 처리
   └─> 데이터 변환
   └─> 캐싱 (선택적)

4. 클라이언트 응답
   └─> 통일된 형식
   └─> 에러 메시지
```

### 4. 외부 API 통합 (Naver Dictionary)

**네이버 사전 API 통합 아키텍처**:

```
┌─────────────────────────────────────────────┐
│            Client Request                    │
│         GET /api/v1/words/search?word=hello  │
└─────────────────────────────────────────────┘
                    ▼
┌─────────────────────────────────────────────┐
│         FastAPI Router                       │
│    app/api/v1/endpoints/words.py            │
│  - 요청 검증 (Query Parameter)               │
│  - 서비스 레이어 호출                        │
└─────────────────────────────────────────────┘
                    ▼
┌─────────────────────────────────────────────┐
│      Naver Dictionary Service                │
│   app/services/naver_dict_service.py        │
│  - API 키 관리                               │
│  - HTTP 요청 생성                            │
│  - 응답 파싱 및 변환                         │
│  - 에러 처리                                 │
└─────────────────────────────────────────────┘
                    ▼
┌─────────────────────────────────────────────┐
│      Naver Dictionary API                    │
│  https://openapi.naver.com/v1/search/encyc  │
│  - 단어 검색                                 │
│  - 의미 조회                                 │
│  - 예문 및 발음 정보                         │
└─────────────────────────────────────────────┘
                    ▼
┌─────────────────────────────────────────────┐
│        Response Schema                       │
│       app/schemas/word.py                    │
│  - Word 모델                                 │
│  - Meaning 모델                              │
│  - 타입 안전성 보장                          │
└─────────────────────────────────────────────┘
```

**구현 세부사항**:

1. **API 키 관리**:
   - 환경 변수: `NAVER_CLIENT_ID`, `NAVER_CLIENT_SECRET`
   - `app/core/config.py`에서 중앙 관리
   - 민감 정보 보호

2. **속도 제한 고려**:
   - Naver API 제한: 25,000 requests/day
   - 향후 개선: 캐싱 및 Rate Limiting 구현

3. **에러 처리**:
   - 400: 잘못된 검색어
   - 404: 단어를 찾을 수 없음
   - 500: 외부 API 오류
   - 재시도 로직 구현 (향후)

4. **테스트 전략**:
   - `tests/test_word_routes.py`: 엔드포인트 테스트
   - `tests/test_word_service.py`: 서비스 로직 테스트
   - `tests/test_word_models.py`: 스키마 검증 테스트

## 보안 아키텍처

### 현재 보안 이슈

⚠️ **긴급 수정 필요**:
- `backend/app/core/config.py`의 하드코딩된 SECRET_KEY
- 환경 변수로 이동 필요

### 보안 레이어

1. **프론트엔드 보안**:
   - XSS 방지 (React 기본)
   - CSRF 토큰
   - Content Security Policy

2. **API 보안**:
   - JWT 인증
   - Rate Limiting (구현 예정)
   - 입력 검증 (Pydantic)

3. **데이터베이스 보안**:
   - SQL Injection 방지 (ORM)
   - 연결 암호화
   - 접근 제어

4. **네트워크 보안**:
   - HTTPS (프로덕션)
   - CORS 설정
   - 방화벽 규칙

## 확장성 고려사항

### 수평 확장

**프론트엔드**:
- Vercel/Netlify 자동 스케일링
- CDN 통합
- 이미지 최적화

**백엔드**:
- 로드 밸런서
- 컨테이너화 (Docker)
- Kubernetes 오케스트레이션

**데이터베이스**:
- Read Replica
- 샤딩 (필요시)
- 캐싱 레이어

### 성능 최적화

1. **프론트엔드 최적화**:
   - Code Splitting
   - Lazy Loading
   - 이미지 최적화
   - 번들 크기 최소화

2. **백엔드 최적화**:
   - 비동기 처리
   - 데이터베이스 쿼리 최적화
   - 캐싱 전략
   - 연결 풀링

3. **데이터베이스 최적화**:
   - 인덱싱
   - 쿼리 최적화
   - 파티셔닝
   - 정기적인 VACUUM

## 모니터링 및 로깅

### 모니터링 (구현 예정)

- **애플리케이션 모니터링**: Sentry
- **인프라 모니터링**: Prometheus + Grafana
- **로그 수집**: ELK Stack
- **실시간 알림**: Slack/Discord 통합

### 로깅 전략

1. **구조화된 로깅**:
   - JSON 형식
   - 일관된 필드
   - 추적 ID

2. **로그 레벨**:
   - ERROR: 시스템 오류
   - WARNING: 주의 필요
   - INFO: 일반 정보
   - DEBUG: 디버깅 정보

## 배포 아키텍처

### 개발 환경

```
로컬 개발 → Git Push → CI/CD → 스테이징 → 프로덕션
```

### 프로덕션 환경 (예정)

```
┌──────────────┐     ┌──────────────┐
│   Vercel     │     │   AWS/GCP    │
│  (Frontend)  │     │  (Backend)   │
└──────────────┘     └──────────────┘
       │                    │
       └────────┬───────────┘
                │
         ┌──────────────┐
         │   Convex     │
         │  (Serverless)│
         └──────────────┘
```

## 향후 개선 계획

1. **단기 (1-2개월)**:
   - SECRET_KEY 환경 변수화
   - 테스트 커버리지 80% 달성
   - CI/CD 파이프라인 구축
   - 기본 모니터링 설정

2. **중기 (3-6개월)**:
   - 마이크로서비스 분리
   - Redis 캐싱 레이어
   - GraphQL 통합 검토
   - 성능 최적화

3. **장기 (6개월+)**:
   - 쿠버네티스 마이그레이션
   - 멀티 리전 배포
   - AI/ML 서비스 통합
   - 고급 모니터링 및 자동화

## 참고 자료

- [Next.js 문서](https://nextjs.org/docs)
- [FastAPI 문서](https://fastapi.tiangolo.com/)
- [Convex 문서](https://docs.convex.dev/)
- [시스템 디자인 프라이머](https://github.com/donnemartin/system-design-primer)