# ankio 프로젝트 구조

## 디렉토리 트리 구조

```
ankio/
├── .claude/                    # Claude Code 설정 및 확장
│   ├── agents/                 # 전문 에이전트 정의
│   │   └── moai/              # MoAI 에이전트 (20개)
│   ├── commands/              # 슬래시 명령어
│   │   └── moai/              # MoAI 워크플로우 명령어
│   ├── hooks/                 # 이벤트 훅 설정
│   ├── skills/                # AI 스킬 정의
│   │   └── moai-*/            # MoAI 스킬 모음
│   └── settings.json          # Claude Code 설정
│
├── .moai/                     # MoAI-ADK 프레임워크 설정
│   ├── announcements/         # 시스템 공지사항
│   ├── cache/                 # 캐시 디렉토리
│   ├── config/                # 프로젝트 설정
│   │   └── sections/          # 모듈화된 설정 파일
│   ├── llm-configs/           # LLM 설정 프로파일
│   ├── memory/                # 세션 메모리 저장소
│   ├── project/               # 프로젝트 문서
│   ├── reports/               # 분석 보고서
│   └── specs/                 # SPEC 명세 저장소
│
├── .mcp.json                  # MCP 서버 설정
├── .python-version            # Python 버전 지정 (3.13)
├── .gitignore                 # Git 제외 파일 설정
├── CLAUDE.md                  # Alfred 실행 지침
├── README.md                  # 프로젝트 소개
├── main.py                    # 애플리케이션 진입점
├── pyproject.toml             # Python 프로젝트 설정
└── .venv/                     # Python 가상 환경
```

## 주요 디렉토리 상세 설명

### 1. `.claude/` - Claude Code 통합 계층

#### `.claude/agents/moai/`
**목적**: 전문화된 AI 에이전트 정의
- **Manager 에이전트 (8개)**: 워크플로우 조정 및 관리
  - `manager-git`: Git 워크플로우 관리
  - `manager-spec`: SPEC 명세 생성 및 관리
  - `manager-tdd`: TDD 실행 조정
  - `manager-docs`: 문서화 워크플로우
  - `manager-quality`: 품질 검증 (TRUST 5)
  - `manager-project`: 프로젝트 전체 관리
  - `manager-strategy`: 전략적 계획 수립
  - `manager-claude-code`: Claude Code 설정 관리

- **Expert 에이전트 (8개)**: 도메인 전문 실행
  - `expert-backend`: 백엔드 API 개발
  - `expert-frontend`: 프론트엔드 UI 구현
  - `expert-security`: 보안 분석 및 강화
  - `expert-devops`: 인프라 및 배포
  - `expert-performance`: 성능 최적화
  - `expert-debug`: 디버깅 및 문제 해결
  - `expert-testing`: 테스트 작성 및 실행
  - `expert-refactoring`: 코드 리팩토링

- **Builder 에이전트 (4개)**: 메타 구성 요소 생성
  - `builder-agent`: 새 에이전트 생성
  - `builder-command`: 커스텀 명령어 생성
  - `builder-skill`: 새 스킬 개발
  - `builder-plugin`: 플러그인 패키징

#### `.claude/commands/moai/`
**목적**: MoAI 워크플로우 명령어
- `moai:0-project`: 프로젝트 설정 관리
- `moai:1-plan`: SPEC 명세 생성
- `moai:2-run`: TDD 구현 실행
- `moai:3-sync`: 문서화 동기화
- `moai:alfred`: 지능형 작업 라우팅
- `moai:9-feedback`: 개선 피드백 수집

#### `.claude/hooks/`
**목적**: 자동화된 품질 검증
- **Pre-commit 훅**: 코드 품질 사전 검증
- **Post-commit 훅**: 커밋 후 처리
- **Session 훅**: 세션 시작/종료 처리

#### `.claude/skills/`
**목적**: 재사용 가능한 AI 스킬
- **Foundation 스킬**: 핵심 프레임워크 지식
- **Domain 스킬**: 도메인별 전문 지식
- **Language 스킬**: 프로그래밍 언어별 패턴
- **Workflow 스킬**: 프로세스 자동화

#### `.claude/settings.json`
**구조**: Claude Code IDE 설정
```json
{
  "toolsAllowed": "Read,Write,Edit,Bash,Grep,Glob",
  "autoSave": true,
  "memory": {
    "enabled": true,
    "projectSpecific": true
  }
}
```

### 2. `.moai/` - MoAI-ADK 프레임워크 계층

#### `.moai/config/`
**목적**: 프로젝트 설정 관리
- **sections/**: 모듈화된 설정 파일
  - `user.yaml`: 사용자 설정
  - `language.yaml`: 언어 설정 (한국어)
  - `project.yaml`: 프로젝트 메타데이터
  - `git-strategy.yaml`: Git 워크플로우
  - `quality.yaml`: 품질 기준 설정

#### `.moai/specs/`
**목적**: SPEC 명세 저장소
- **구조**: `SPEC-XXX/spec.md`
- **형식**: EARS (Event-driven, Ubiquitous, State-driven, Unwanted, Optional)
- **용도**: 요구사항 → 구현 → 검증 추적

#### `.moai/memory/`
**목적**: 세션 상태 지속성
- **작업 상태**: 진행 중인 작업 저장
- **컨텍스트**: 세션 간 컨텍스트 유지
- **체크포인트**: 복구 지점 생성

#### `.moai/project/`
**목적**: 프로젝트 문서
- `product.md`: 제품 개요
- `structure.md`: 구조 설명 (이 문서)
- `tech.md`: 기술 스택

### 3. 애플리케이션 계층

#### `main.py`
**목적**: 애플리케이션 진입점
- 현재 상태: 최소 스텁 구현
- 향후: 비즈니스 로직 구현 예정

#### `pyproject.toml`
**목적**: Python 프로젝트 설정
```toml
[project]
name = "ankio"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = []  # 깨끗한 상태

[tool.uv]
package = true
```

## 아키텍처 다이어그램

### 계층 구조

```
┌─────────────────────────────────────────┐
│         Application Layer               │
│         (main.py, business logic)       │
├─────────────────────────────────────────┤
│         Framework Layer                 │
│      (MoAI-ADK, TRUST 5, SPEC)         │
├─────────────────────────────────────────┤
│     Claude Code Integration Layer       │
│    (Agents, Skills, Commands, Hooks)    │
├─────────────────────────────────────────┤
│        Configuration Layer              │
│    (.moai/config/, .claude/settings)    │
├─────────────────────────────────────────┤
│        Infrastructure Layer             │
│      (Python 3.13, uv, Git, MCP)       │
└─────────────────────────────────────────┘
```

### 에이전트 계층 구조

```
Alfred (Orchestrator)
    │
    ├── Manager Agents (Level 2)
    │   ├── manager-spec
    │   ├── manager-tdd
    │   ├── manager-quality
    │   └── ...
    │
    ├── Expert Agents (Level 3)
    │   ├── expert-backend
    │   ├── expert-frontend
    │   ├── expert-security
    │   └── ...
    │
    └── Builder Agents (Level 4)
        ├── builder-agent
        ├── builder-skill
        └── ...
```

## 모듈 구성

### 에이전트 시스템
- **계층적 구조**: 7단계 에이전트 계층
- **위임 패턴**: Alfred → Manager → Expert → Builder
- **병렬 실행**: 독립 작업 동시 처리
- **컨텍스트 격리**: 각 에이전트 200K 토큰 독립 컨텍스트

### SPEC 워크플로우
```
Plan (30K tokens) → Run (180K tokens) → Sync (40K tokens)
     ↓                    ↓                    ↓
  SPEC 생성           TDD 구현            문서화
```

### 품질 프레임워크 (TRUST 5)
```
Code → Pre-commit Hooks → Quality Gates → Merge
         ↓                     ↓
    Black, Ruff          pytest, security
```

## 파일 구성 패턴

### 에이전트 파일
```
.claude/agents/moai/[agent-name].md
- YAML frontmatter (name, description, tools)
- System prompt
- Behavioral instructions
```

### 스킬 파일
```
.claude/skills/[skill-name]/
├── SKILL.md          # 진입점 (< 500줄)
├── modules/          # 확장 모듈
├── examples.md       # 예제 코드
└── reference.md      # 참조 문서
```

### SPEC 파일
```
.moai/specs/SPEC-XXX/
├── spec.md           # EARS 형식 명세
├── tests/            # 테스트 케이스
└── implementation/   # 구현 참조
```

## 주요 파일 위치

### 설정 파일
- Claude Code 설정: `.claude/settings.json`
- MCP 서버 설정: `.mcp.json`
- Python 프로젝트: `pyproject.toml`
- Git 제외 설정: `.gitignore`

### 문서 파일
- 실행 지침: `CLAUDE.md`
- 프로젝트 소개: `README.md`
- 제품 개요: `.moai/project/product.md`
- 기술 스택: `.moai/project/tech.md`

### 런타임 파일
- Python 버전: `.python-version`
- 가상 환경: `.venv/`
- 캐시: `.moai/cache/`
- 메모리: `.moai/memory/`

---

*이 문서는 ankio 프로젝트의 구조를 설명합니다.*
*최종 업데이트: 2026-01-23*