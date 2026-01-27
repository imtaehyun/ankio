# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- **[SPEC-INF-001]** UV 기반 Docker 멀티스테이지 빌드 구현
  - Rust 기반 UV 패키지 매니저 통합 (10-100배 빠른 의존성 설치)
  - Builder + Runtime 2단계 멀티스테이지 아키텍처
  - Non-root 사용자 실행 (appuser, UID 1000)
  - 이미지 크기 최적화 (<500MB 목표)
  - Docker BuildKit 캐시 최적화 (<1분 캐시 빌드)
  - Health check 엔드포인트 통합
  - 프로덕션 의존성만 포함하여 보안 강화

## [1.0.0] - 2026-01-26

### Added
- **[SPEC-API-001]** 영어 단어 검색 API (Naver Dictionary 통합)
- **[SPEC-BOILERPLATE-001]** 초기 프로젝트 구조
  - Next.js 14 with App Router
  - FastAPI 비동기 지원
  - Convex 실시간 동기화
  - TailwindCSS + shadcn/ui
  - JWT 인증 시스템
  - 사용자 관리 CRUD
  - 테스트 스위트 (77.14% 커버리지)
