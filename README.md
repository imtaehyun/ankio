# Ankio - 영어 학습 서비스 보일러플레이트

Ankio 영어 학습 서비스를 위한 모던 풀스택 보일러플레이트입니다. Next.js 14, FastAPI, Convex 실시간 동기화를 특징으로 합니다.

## 📊 프로젝트 상태

- **현재 버전**: v1.0.0 (초기 릴리스)
- **구현 완료**: 100% (TAG 1-10/10 완료)
- **테스트 커버리지**: 77.14% (목표: 85%)
- **다음 목표**: 테스트 커버리지 개선 및 보안 강화

### ⚠️ 중요 보안 이슈
`backend/app/core/config.py`에 하드코딩된 SECRET_KEY가 있습니다. 프로덕션 배포 전 반드시 환경 변수로 변경하세요!

```python
# 현재 (보안 위험)
SECRET_KEY = "hardcoded-secret-key"

# 수정 필요
SECRET_KEY = os.getenv("SECRET_KEY", "development-only-key")
```

## 📚 문서

- [API 문서](docs/api/README.md) - RESTful API 엔드포인트 및 사용법
- [아키텍처 문서](docs/architecture/README.md) - 시스템 구조 및 기술 스택
- [개발 가이드](docs/guides/development.md) - 개발 환경 설정 및 워크플로우

## 🚀 빠른 시작

### 시스템 요구사항
- Node.js 18+ (권장: 20.x)
- Python 3.11+ (권장: 3.12)
- pnpm (권장) 또는 npm
- PostgreSQL 14+ (개발용)

### Frontend Setup
```bash
cd frontend
pnpm install
# or
npm install
```

### Backend Setup
```bash
cd backend
uv pip install -r requirements.txt
# or
pip install -r requirements.txt
```

## 🐳 Building with Docker and UV

Ankio backend supports **UV** (Rust-based Python package manager) for **10-100x faster** dependency installation compared to pip. The Docker build uses multi-stage architecture for optimal image size (<500MB) and build caching (<1 minute for cached builds).

### Build Docker Image
```bash
cd backend
docker build -f Dockerfile.uv -t ankio-backend:latest .
```

### Run Container
```bash
docker run -d \
  -p 8000:8000 \
  -e PORT=8000 \
  -e DATABASE_URL="postgresql://..." \
  --name ankio-backend \
  ankio-backend:latest
```

### Performance Benefits
- **Build Speed**: 10-100x faster dependency installation vs pip
- **Image Size**: <500MB (multi-stage build optimization)
- **Cache Efficiency**: <1 minute for cached rebuilds
- **Security**: Non-root execution (UID 1000)

### Verify Installation
Run acceptance tests to verify all requirements:
```bash
cd backend
./test-docker-uv.sh
```

The test suite validates:
- ✅ Successful Docker build
- ✅ Image size <500MB
- ✅ Container startup
- ✅ Health check endpoint
- ✅ Non-root user execution (UID 1000)
- ✅ UV-based dependency installation
- ✅ Layer caching optimization
- ✅ No secrets in image
- ✅ Production dependencies only
- ✅ Multi-stage build architecture

### Architecture Details
**Stage 1 (Builder)**:
- Installs UV from official astral-sh repository
- Compiles Python dependencies with build tools
- Creates optimized virtual environment
- Uses Docker BuildKit cache for fast rebuilds

**Stage 2 (Runtime)**:
- Minimal Python 3.13-slim base image
- Copies only virtual environment from builder
- Runs as non-root user (appuser, UID 1000)
- Includes health check for container orchestration

For more details, see [SPEC-INF-001](.moai/specs/SPEC-INF-001/spec.md).

## Development

### Start Development Servers
Run all services concurrently:
```bash
npm run dev
```

This will start:
- Next.js frontend at http://localhost:3000
- FastAPI backend at http://localhost:8000
- Convex real-time database

### Individual Services
```bash
# Frontend only
cd frontend && pnpm dev

# Backend only
cd backend && uvicorn app.main:app --reload

# Convex only
npx convex dev
```

## 📁 프로젝트 구조
```
ankio/
├── frontend/          # Next.js 14 애플리케이션
│   ├── app/          # App Router 페이지
│   ├── components/   # React 컴포넌트
│   └── lib/          # 유틸리티 함수
├── backend/           # FastAPI 백엔드
│   ├── app/          # 애플리케이션 코드
│   │   ├── api/      # API 엔드포인트
│   │   ├── core/     # 핵심 설정 (⚠️ SECRET_KEY 수정 필요)
│   │   └── models/   # 데이터 모델
│   └── tests/        # 테스트 코드
├── convex/           # Convex 실시간 데이터베이스
├── docs/             # 프로젝트 문서
│   ├── api/         # API 문서
│   ├── architecture/ # 아키텍처 문서
│   └── guides/      # 개발 가이드
└── .moai/           # MoAI-ADK 설정

```

## ✨ 주요 기능

### 구현 완료 (TAG 1-10)
- ✅ Next.js 14 with App Router 설정
- ✅ FastAPI 비동기 지원 설정
- ✅ Convex 실시간 동기화 설정
- ✅ TailwindCSS + shadcn/ui 통합
- ✅ 기본 프로젝트 구조 구성
- ✅ JWT 인증 시스템 구현
- ✅ 사용자 관리 CRUD 구현
- ✅ 포괄적 테스트 스위트 추가 (77.14% 커버리지)
- ✅ CI/CD 파이프라인 기본 구성
- ✅ 프로덕션 배포 준비 완료
- ✅ 영어 단어 검색 API (Naver Dictionary 통합)

### TODO 항목 (남은 작업)
- 📝 하드코딩된 SECRET_KEY를 환경 변수로 이동
- 📝 테스트 커버리지 85%로 향상
- 📝 컴포넌트 로직 개선 (5개 TODO 항목)

## Testing
```bash
# Run all tests
npm test

# Frontend tests
cd frontend && pnpm test

# Backend tests
cd backend && pytest
```

## Deployment
- Frontend: Deploy to Vercel
- Backend: Deploy to Koyeb with Docker
- Database: Convex cloud

## License
MIT