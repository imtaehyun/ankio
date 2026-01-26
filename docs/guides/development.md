# Ankio 개발 가이드

## 시작하기

### 시스템 요구사항

- **Node.js**: 18.x 이상
- **Python**: 3.11 이상
- **PostgreSQL**: 14.x 이상 (개발용)
- **Git**: 2.x 이상

### 프로젝트 클론

```bash
git clone https://github.com/your-org/ankio.git
cd ankio
```

## 환경 설정

### 1. 백엔드 설정

#### Python 가상환경 생성

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# macOS/Linux
source venv/bin/activate
```

#### 의존성 설치

```bash
pip install -r requirements.txt
```

#### 환경 변수 설정

⚠️ **중요**: SECRET_KEY를 환경 변수로 설정해야 합니다!

`.env` 파일 생성:

```bash
# backend/.env
DATABASE_URL=postgresql://user:password@localhost/ankio
SECRET_KEY=your-secret-key-here-change-this
JWT_ALGORITHM=HS256
JWT_EXPIRATION_MINUTES=15
CORS_ORIGINS=["http://localhost:3000"]

# Naver Dictionary API (영어 단어 검색용)
NAVER_CLIENT_ID=your_naver_client_id
NAVER_CLIENT_SECRET=your_naver_client_secret
```

#### 데이터베이스 마이그레이션

```bash
# 데이터베이스 생성
createdb ankio

# 마이그레이션 실행 (Alembic 설정 후)
alembic upgrade head
```

#### 백엔드 서버 실행

```bash
# 개발 서버 (자동 리로드)
uvicorn app.main:app --reload --port 8000

# 또는
python -m uvicorn app.main:app --reload --port 8000
```

### 2. 프론트엔드 설정

#### 의존성 설치

```bash
cd frontend
npm install
# 또는
yarn install
# 또는
pnpm install
```

#### 환경 변수 설정

`.env.local` 파일 생성:

```bash
# frontend/.env.local
NEXT_PUBLIC_API_URL=http://localhost:8000
NEXT_PUBLIC_CONVEX_URL=https://your-project.convex.cloud
```

#### 개발 서버 실행

```bash
npm run dev
# 또는
yarn dev
# 또는
pnpm dev
```

프론트엔드는 `http://localhost:3000`에서 접근 가능합니다.

### 3. Convex 설정

#### Convex 초기화

```bash
cd convex
npx convex dev
```

초기 설정 시 Convex 계정 로그인이 필요합니다.

## Word API 개발 가이드

### 개요

Word API는 Naver Dictionary API를 활용하여 영어 단어 검색, 의미 조회, 예문 및 발음 정보를 제공합니다.

### 로컬 테스트

```bash
cd backend

# 단어 API 테스트
pytest tests/test_word_routes.py -v
pytest tests/test_word_service.py -v
pytest tests/test_word_models.py -v
```

### API 테스트

**cURL로 테스트**:
```bash
curl "http://localhost:8000/api/v1/words/search?word=hello"
```

**Swagger UI로 테스트**: `http://localhost:8000/docs`

### 응답 구조

```json
{
  "word": "hello",
  "meanings": [{"pos": "noun", "definition": "인사말", "examples": ["Hello, how are you?"]}],
  "pronunciation": "/həˈloʊ/",
  "source": "naver_dictionary"
}
```

## 개발 워크플로우

### 브랜치 전략

```
main
├── develop
│   ├── feature/user-auth
│   ├── feature/dashboard
│   └── feature/api-integration
├── hotfix/security-patch
└── release/v1.0.0
```

- `main`: 프로덕션 배포 브랜치
- `develop`: 개발 통합 브랜치
- `feature/*`: 기능 개발 브랜치
- `hotfix/*`: 긴급 수정 브랜치
- `release/*`: 릴리스 준비 브랜치

### 커밋 메시지 규칙

```
<type>(<scope>): <subject>

<body>

<footer>
```

**Type**:
- `feat`: 새로운 기능
- `fix`: 버그 수정
- `docs`: 문서 변경
- `style`: 코드 포맷팅
- `refactor`: 리팩토링
- `test`: 테스트 추가/수정
- `chore`: 빌드 프로세스 또는 도구 변경

**예시**:
```
feat(auth): JWT 인증 시스템 구현

- 로그인/로그아웃 엔드포인트 추가
- JWT 토큰 생성 및 검증 로직 구현
- 리프레시 토큰 지원

Closes #123
```

## 코딩 스타일 가이드

### Python (백엔드)

#### 코드 포맷팅

```bash
# Black 사용
black .

# isort 사용
isort .

# Flake8 검사
flake8 .
```

#### 명명 규칙

- **변수/함수**: snake_case
- **클래스**: PascalCase
- **상수**: UPPER_SNAKE_CASE

#### 예시

```python
# 좋은 예
class UserService:
    MAX_LOGIN_ATTEMPTS = 3

    def get_user_by_email(self, email: str) -> User:
        return self.db.query(User).filter(User.email == email).first()

# 나쁜 예
class userService:
    maxLoginAttempts = 3

    def GetUserByEmail(self, Email):
        return self.db.query(User).filter(User.email == Email).first()
```

### TypeScript (프론트엔드)

#### 코드 포맷팅

```bash
# Prettier 사용
npm run format

# ESLint 검사
npm run lint
```

#### 명명 규칙

- **변수/함수**: camelCase
- **컴포넌트/클래스**: PascalCase
- **상수**: UPPER_SNAKE_CASE
- **타입/인터페이스**: PascalCase

#### 예시

```typescript
// 좋은 예
interface UserProfile {
  id: string;
  userName: string;
  email: string;
}

const MAX_RETRY_COUNT = 3;

const getUserProfile = async (userId: string): Promise<UserProfile> => {
  // ...
};

// 나쁜 예
interface userProfile {
  ID: string;
  user_name: string;
  Email: string;
}

const MaxRetryCount = 3;

const GetUserProfile = async (user_id) => {
  // ...
};
```

## 테스트

### 백엔드 테스트

#### 유닛 테스트 실행

```bash
cd backend
pytest

# 커버리지 포함
pytest --cov=app --cov-report=html
```

#### 테스트 작성 예시

```python
# tests/test_auth.py
import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_login_success():
    response = client.post(
        "/api/v1/auth/login",
        json={"username": "test", "password": "password"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_login_invalid_credentials():
    response = client.post(
        "/api/v1/auth/login",
        json={"username": "wrong", "password": "wrong"}
    )
    assert response.status_code == 401
```

### 프론트엔드 테스트

#### 테스트 실행

```bash
cd frontend

# 유닛 테스트
npm run test

# E2E 테스트
npm run test:e2e

# 테스트 커버리지
npm run test:coverage
```

#### 테스트 작성 예시

```typescript
// __tests__/components/Button.test.tsx
import { render, screen, fireEvent } from '@testing-library/react';
import Button from '@/components/Button';

describe('Button Component', () => {
  it('renders correctly', () => {
    render(<Button>Click me</Button>);
    expect(screen.getByText('Click me')).toBeInTheDocument();
  });

  it('handles click events', () => {
    const handleClick = jest.fn();
    render(<Button onClick={handleClick}>Click me</Button>);

    fireEvent.click(screen.getByText('Click me'));
    expect(handleClick).toHaveBeenCalledTimes(1);
  });
});
```

## 디버깅

### 백엔드 디버깅

#### Python 디버거 사용

```python
# 코드에 브레이크포인트 추가
import pdb; pdb.set_trace()

# 또는 Python 3.7+
breakpoint()
```

#### 로깅 설정

```python
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

logger.debug("Debug message")
logger.info("Info message")
logger.warning("Warning message")
logger.error("Error message")
```

### 프론트엔드 디버깅

#### 브라우저 개발자 도구

1. Chrome DevTools 열기 (F12)
2. Sources 탭에서 브레이크포인트 설정
3. Console에서 로그 확인
4. Network 탭에서 API 요청 확인

#### React Developer Tools

1. Chrome/Firefox 확장 프로그램 설치
2. Components 탭에서 컴포넌트 트리 확인
3. Profiler 탭에서 성능 분석

## 빌드 및 배포

### 백엔드 빌드

```bash
cd backend

# 의존성 고정
pip freeze > requirements.txt

# Docker 이미지 빌드
docker build -t ankio-backend .

# Docker 실행
docker run -p 8000:8000 ankio-backend
```

### 프론트엔드 빌드

```bash
cd frontend

# 프로덕션 빌드
npm run build

# 빌드 결과 확인
npm run start
```

### 환경별 설정

#### 개발 환경

- 디버그 모드 활성화
- 자세한 에러 메시지
- CORS 허용
- 핫 리로딩

#### 스테이징 환경

- 프로덕션과 유사한 설정
- 테스트 데이터
- 성능 모니터링
- 로그 수집

#### 프로덕션 환경

- 디버그 모드 비활성화
- 최소한의 에러 메시지
- CORS 제한
- 캐싱 활성화
- HTTPS 필수

## 트러블슈팅

### 일반적인 문제 해결

#### 포트 충돌

```bash
# 사용 중인 포트 확인
lsof -i :3000
lsof -i :8000

# 프로세스 종료
kill -9 <PID>
```

#### 의존성 문제

```bash
# 프론트엔드
rm -rf node_modules package-lock.json
npm install

# 백엔드
pip uninstall -r requirements.txt -y
pip install -r requirements.txt
```

#### 데이터베이스 연결 오류

1. PostgreSQL 서비스 확인
2. 연결 문자열 확인
3. 방화벽 설정 확인
4. 사용자 권한 확인

### 성능 최적화

#### 백엔드 최적화

- 데이터베이스 쿼리 최적화 (N+1 문제 해결)
- 비동기 처리 활용
- 캐싱 전략 구현
- 연결 풀링 설정

#### 프론트엔드 최적화

- 코드 스플리팅
- 이미지 최적화
- 번들 크기 최소화
- 렌더링 최적화 (React.memo, useMemo)

## 보안 체크리스트

### 개발 시 주의사항

- [ ] 환경 변수에 민감한 정보 저장
- [ ] 입력 데이터 검증
- [ ] SQL Injection 방지
- [ ] XSS 방지
- [ ] CSRF 토큰 사용
- [ ] 안전한 패스워드 정책
- [ ] Rate Limiting 구현
- [ ] 로그에 민감한 정보 제외
- [ ] HTTPS 사용 (프로덕션)
- [ ] 정기적인 의존성 업데이트

## 추가 리소스

### 공식 문서

- [Next.js 문서](https://nextjs.org/docs)
- [FastAPI 문서](https://fastapi.tiangolo.com/)
- [Convex 문서](https://docs.convex.dev/)
- [PostgreSQL 문서](https://www.postgresql.org/docs/)

### 학습 자료

- [React 공식 튜토리얼](https://react.dev/learn)
- [Python 공식 튜토리얼](https://docs.python.org/3/tutorial/)
- [TypeScript 핸드북](https://www.typescriptlang.org/docs/handbook/)

### 커뮤니티

- [Stack Overflow](https://stackoverflow.com/)
- [Reddit r/webdev](https://www.reddit.com/r/webdev/)
- [Dev.to](https://dev.to/)

## 도움 요청

문제가 발생하거나 도움이 필요한 경우:

1. 프로젝트 GitHub Issues 확인
2. Slack/Discord 채널에 질문
3. 팀 리드에게 직접 문의
4. 스택오버플로우에 질문 (공개 가능한 내용만)