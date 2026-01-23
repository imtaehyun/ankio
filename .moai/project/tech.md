# ankio 기술 스택

## 기술 스택 개요

### 핵심 기술
- **언어**: Python 3.13+
- **패키지 관리자**: uv (Rust 기반 범용 패키지 관리자)
- **프레임워크**: MoAI-ADK 1.0.0 (AI Development Kit)
- **IDE**: Claude Code (AI 지원 개발 환경)
- **품질 프레임워크**: TRUST 5
- **버전 관리**: Git (개인 모드)

### 기술 스택 구성도
```
┌─────────────────────────────────────────┐
│         Python 3.13+                    │
│    (최신 언어 기능 및 성능 개선)           │
├─────────────────────────────────────────┤
│           uv 패키지 관리자                │
│    (Rust 기반 초고속 의존성 관리)          │
├─────────────────────────────────────────┤
│        MoAI-ADK 1.0.0                   │
│    (AI 개발 프레임워크 및 도구)            │
├─────────────────────────────────────────┤
│         Claude Code IDE                 │
│    (AI 통합 개발 환경)                    │
├─────────────────────────────────────────┤
│         TRUST 5 Framework               │
│    (자동화된 품질 보증 시스템)              │
└─────────────────────────────────────────┘
```

## 프레임워크 및 라이브러리 선택 근거

### Python 3.13+ 선택 이유
- **최신 성능 개선**: GIL 개선으로 멀티스레딩 성능 향상
- **타입 힌팅 강화**: 더 나은 IDE 지원 및 코드 품질
- **패턴 매칭**: 구조적 패턴 매칭으로 코드 가독성 향상
- **향상된 에러 메시지**: 디버깅 시간 단축

### uv 패키지 관리자 선택 이유
- **초고속 성능**: Rust 기반으로 pip 대비 10-100배 빠른 속도
- **통합 도구**: 패키지 관리, 가상 환경, Python 버전 관리 통합
- **재현 가능한 빌드**: lock 파일을 통한 정확한 의존성 관리
- **메모리 효율**: 낮은 메모리 사용량으로 CI/CD 최적화

### MoAI-ADK 프레임워크 선택 이유
- **AI 네이티브**: Claude Code와 완벽한 통합
- **SPEC 기반 개발**: 명세 중심의 체계적 개발 프로세스
- **다중 에이전트 시스템**: 전문화된 에이전트를 통한 작업 분담
- **품질 자동화**: TRUST 5 프레임워크 내장

### Claude Code IDE 선택 이유
- **AI 페어 프로그래밍**: 실시간 AI 지원 개발
- **컨텍스트 인식**: 프로젝트 전체 컨텍스트 이해
- **자동 코드 생성**: 명세 기반 코드 자동 생성
- **통합 디버깅**: AI 지원 문제 해결

## 개발 환경 요구사항

### 필수 요구사항
```yaml
시스템:
  - OS: macOS, Linux, Windows (WSL2)
  - RAM: 8GB 이상 (16GB 권장)
  - 디스크: 10GB 이상 여유 공간

소프트웨어:
  - Python: 3.13 이상
  - uv: 최신 버전
  - Git: 2.30 이상
  - Claude Code: 최신 버전

네트워크:
  - 인터넷 연결 (패키지 다운로드)
  - Claude API 접근 (선택사항)
```

### 권장 사양
```yaml
개발 환경:
  - CPU: 4코어 이상
  - RAM: 16GB 이상
  - SSD: 빠른 파일 I/O
  - 모니터: 듀얼 모니터 (코드 + 문서)

도구:
  - VS Code: Claude Code 확장 설치
  - Docker: 컨테이너 개발 (선택)
  - PostgreSQL: 데이터베이스 (선택)
```

## 빌드 및 배포 설정

### pyproject.toml 구성
```toml
[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"

[project]
name = "ankio"
version = "0.1.0"
description = "AI-assisted development project"
readme = "README.md"
requires-python = ">=3.13"
license = {text = "MIT"}
authors = [{name = "Your Name"}]
dependencies = []  # 현재 외부 의존성 없음

[tool.uv]
package = true
dev-dependencies = [
    "pytest>=8.0.0",
    "pytest-cov>=4.1.0",
    "black>=24.0.0",
    "ruff>=0.1.0",
    "mypy>=1.8.0"
]

[tool.pytest.ini_options]
testpaths = ["tests"]
python_files = ["test_*.py"]
addopts = "--cov=src --cov-report=term-missing"

[tool.black]
line-length = 88
target-version = ["py313"]

[tool.ruff]
select = ["E", "F", "I", "N", "W"]
ignore = ["E501"]
target-version = "py313"
```

### uv.lock 파일
- **목적**: 정확한 의존성 버전 고정
- **생성**: `uv sync` 명령으로 자동 생성
- **업데이트**: `uv update` 명령으로 의존성 업데이트
- **복원**: `uv sync` 명령으로 환경 복원

## MoAI 명령어 및 용도

### 워크플로우 명령어

#### /moai:0-project
**용도**: 프로젝트 설정 및 구성 관리
- 프로젝트 메타데이터 설정
- 언어 설정 (한국어/영어/일본어/중국어)
- Git 전략 구성
- 품질 기준 설정

#### /moai:1-plan
**용도**: SPEC 명세 생성
- EARS 형식으로 요구사항 작성
- 자동 SPEC ID 생성 (SPEC-XXX)
- 요구사항 검증 및 승인
- 30K 토큰 버짓 사용

#### /moai:2-run
**용도**: TDD 기반 구현
- RED: 실패하는 테스트 작성
- GREEN: 최소 코드로 테스트 통과
- REFACTOR: 코드 최적화
- 180K 토큰 버짓 사용

#### /moai:3-sync
**용도**: 문서화 동기화
- API 문서 자동 생성
- 아키텍처 다이어그램 생성
- README 업데이트
- 40K 토큰 버짓 사용

#### /moai:alfred
**용도**: 지능형 작업 라우팅
- 작업 복잡도 분석
- 최적 에이전트 선택
- 병렬 작업 조정
- 결과 통합 및 보고

#### /moai:9-feedback
**용도**: 개선 피드백 수집
- 사용자 피드백 기록
- 개선 사항 추적
- 우선순위 관리
- GitHub 이슈 생성

### 유틸리티 명령어

#### /clear
**용도**: 컨텍스트 초기화
- 토큰 사용량 리셋
- 메모리 정리
- 새 작업 시작 준비

#### /agents
**용도**: 에이전트 관리
- 사용 가능한 에이전트 목록
- 새 에이전트 생성
- 에이전트 편집/삭제
- 권한 관리

## 훅 시스템 및 품질 도구

### Pre-commit 훅

#### Black (코드 포맷터)
**목적**: 일관된 코드 스타일 유지
- 자동 포맷팅 적용
- 88자 줄 길이 제한
- PEP 8 준수

#### Ruff (린터)
**목적**: 코드 품질 검사
- 구문 오류 검출
- 스타일 가이드 위반 검사
- 보안 취약점 스캔
- import 정렬

#### AST-grep (패턴 검색)
**목적**: 코드 패턴 검증
- 안티패턴 검출
- 보안 규칙 적용
- 커스텀 규칙 정의

### Post-commit 훅

#### 테스트 실행
- pytest 자동 실행
- 커버리지 보고서 생성
- 실패 시 경고 표시

#### 문서 업데이트
- API 문서 재생성
- README 버전 업데이트
- CHANGELOG 항목 추가

## Git 워크플로우 설정

### 개인 모드 (Personal Mode)
```yaml
git_strategy:
  mode: personal  # 개인 프로젝트 모드

  branching:
    auto_create: true  # 자동 브랜치 생성
    naming_pattern: "feature/{task_id}"

  commit:
    auto_commit: true  # 자동 커밋
    message_format: "{type}: {description}"
    sign_commits: false

  push:
    auto_push: true  # 자동 푸시
    push_to: origin
    force_push: never

  protection:
    main_branch: master
    require_reviews: false
    allow_direct_push: true
```

### 커밋 메시지 형식
```
<type>: <description>

[optional body]

Co-Authored-By: Claude Opus 4.1 <noreply@anthropic.com>
```

**타입**:
- `feat`: 새 기능
- `fix`: 버그 수정
- `docs`: 문서 변경
- `style`: 코드 스타일
- `refactor`: 리팩토링
- `test`: 테스트 추가/수정
- `chore`: 기타 작업

## 사용 가능한 MoAI 명령어

### 코어 명령어 (6개)
1. **moai:0-project** - 프로젝트 구성
2. **moai:1-plan** - SPEC 생성
3. **moai:2-run** - TDD 구현
4. **moai:3-sync** - 문서 동기화
5. **moai:alfred** - 자동 라우팅
6. **moai:9-feedback** - 피드백 수집

### 명령어 실행 흐름
```
사용자 요청
    ↓
Alfred 분석
    ↓
에이전트 선택
    ↓
Task() 실행
    ↓
결과 통합
    ↓
사용자 응답
```

## 외부 의존성 관리

### 현재 상태
- **의존성**: 없음 (깨끗한 상태)
- **개발 의존성**: 품질 도구만 포함
- **준비 상태**: 커스텀 구현 대기

### 의존성 추가 방법
```bash
# 프로덕션 의존성 추가
uv add fastapi uvicorn

# 개발 의존성 추가
uv add --dev pytest-asyncio

# 특정 버전 설치
uv add "django>=4.2,<5.0"

# lock 파일 업데이트
uv sync
```

### 권장 라이브러리

#### 웹 프레임워크
- **FastAPI**: 현대적 비동기 API
- **Django**: 풀스택 웹 애플리케이션
- **Flask**: 경량 웹 프레임워크

#### 데이터베이스
- **SQLAlchemy**: ORM
- **Alembic**: 마이그레이션
- **Redis**: 캐싱

#### 비동기
- **httpx**: 비동기 HTTP 클라이언트
- **aiofiles**: 비동기 파일 I/O
- **asyncpg**: PostgreSQL 비동기 드라이버

## 성능 최적화 설정

### 토큰 최적화
- **단계별 분리**: Plan → Clear → Run → Clear → Sync
- **선택적 로딩**: 필요한 파일만 로드
- **캐시 활용**: 반복 작업 결과 캐싱

### 병렬 처리
- **독립 작업**: Promise.all() 패턴
- **에이전트 병렬**: 백엔드/프론트엔드 동시 개발
- **테스트 병렬**: pytest-xdist 활용

### 메모리 관리
- **가상 환경 격리**: .venv 사용
- **캐시 정리**: 주기적 캐시 삭제
- **세션 관리**: 장시간 세션 시 /clear

---

*이 문서는 ankio 프로젝트의 기술 스택을 설명합니다.*
*최종 업데이트: 2026-01-23*