# 보안 모범 사례 가이드

## 🔒 개요

이 문서는 Ankio 프로젝트의 보안을 강화하기 위한 모범 사례와 필수 보안 설정을 다룹니다.
프로덕션 배포 전 반드시 모든 항목을 검토하고 적용해야 합니다.

## 🚨 긴급 보안 이슈

### 1. 하드코딩된 SECRET_KEY (CRITICAL)

**현재 상태**: `backend/app/core/config.py`에 SECRET_KEY가 하드코딩되어 있습니다.

**위험도**: 🔴 **매우 높음**
- 소스 코드 유출 시 모든 JWT 토큰 위조 가능
- 세션 하이재킹 가능
- 전체 인증 시스템 무력화 위험

**즉시 수정 방법**:

1. 환경 변수 파일 생성 (`backend/.env`):
```bash
# .env 파일 (절대 커밋하지 마세요!)
SECRET_KEY=your-secret-key-here-minimum-32-characters
DATABASE_URL=postgresql://user:password@localhost/ankio
JWT_SECRET_KEY=another-secret-key-for-jwt
JWT_REFRESH_SECRET_KEY=refresh-token-secret-key
```

2. `backend/app/core/config.py` 수정:
```python
import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SECRET_KEY: str = os.getenv("SECRET_KEY", "")

    # 개발 환경에서만 기본값 사용
    if not SECRET_KEY and os.getenv("ENV") != "production":
        SECRET_KEY = "development-only-secret-key-do-not-use-in-production"

    # 프로덕션에서 SECRET_KEY 없으면 에러
    if not SECRET_KEY and os.getenv("ENV") == "production":
        raise ValueError("SECRET_KEY must be set in production environment")

    class Config:
        env_file = ".env"
```

3. `.gitignore`에 추가:
```
# 환경 변수 파일
.env
.env.local
.env.production
```

4. 안전한 SECRET_KEY 생성:
```python
# Python에서 안전한 키 생성
import secrets
print(secrets.token_urlsafe(32))
```

## 📋 보안 체크리스트

### 환경 변수 관리

✅ **필수 환경 변수**:
- [ ] SECRET_KEY - 최소 32자 이상의 랜덤 문자열
- [ ] DATABASE_URL - 데이터베이스 연결 정보
- [ ] JWT_SECRET_KEY - JWT 토큰 서명용 키
- [ ] JWT_REFRESH_SECRET_KEY - 리프레시 토큰용 별도 키
- [ ] ALLOWED_HOSTS - 허용된 호스트 목록
- [ ] CORS_ORIGINS - 허용된 CORS origin 목록

✅ **환경별 설정 파일**:
- `.env.development` - 개발 환경
- `.env.test` - 테스트 환경
- `.env.production` - 프로덕션 환경 (절대 커밋 금지)

### 인증 및 권한 관리

✅ **JWT 토큰 보안**:
- [ ] 액세스 토큰 만료 시간: 15-30분
- [ ] 리프레시 토큰 만료 시간: 7-30일
- [ ] 토큰 블랙리스트 구현
- [ ] 토큰 로테이션 전략 구현

✅ **비밀번호 정책**:
- [ ] 최소 8자 이상
- [ ] 대소문자, 숫자, 특수문자 조합
- [ ] 비밀번호 해싱: bcrypt 또는 argon2 사용
- [ ] 비밀번호 재설정 시 이메일 검증

### API 보안

✅ **Rate Limiting**:
```python
# FastAPI에 slowapi 적용 예시
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address

limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

# 엔드포인트에 적용
@router.post("/login")
@limiter.limit("5 per minute")
async def login(request: Request, credentials: LoginSchema):
    # 로그인 로직
    pass
```

✅ **입력 검증**:
- [ ] 모든 입력에 Pydantic 모델 사용
- [ ] SQL Injection 방지 (SQLAlchemy ORM 사용)
- [ ] XSS 방지 (HTML 이스케이프)
- [ ] 파일 업로드 검증 (타입, 크기 제한)

### CORS 설정

✅ **프로덕션 CORS 설정**:
```python
# backend/app/main.py
from fastapi.middleware.cors import CORSMiddleware

# 개발 환경
if settings.ENV == "development":
    origins = ["*"]
else:
    # 프로덕션 환경 - 특정 도메인만 허용
    origins = [
        "https://ankio.com",
        "https://www.ankio.com",
        "https://app.ankio.com",
    ]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)
```

### 로깅 및 모니터링

✅ **보안 이벤트 로깅**:
- [ ] 로그인 시도 (성공/실패)
- [ ] 권한 변경
- [ ] 민감한 데이터 접근
- [ ] API 에러 및 예외

✅ **로그 관리**:
```python
# 구조화된 로깅 설정
import logging
from logging.handlers import RotatingFileHandler

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        RotatingFileHandler(
            'logs/app.log',
            maxBytes=10485760,  # 10MB
            backupCount=10
        )
    ]
)

# 민감한 정보 필터링
class SensitiveDataFilter(logging.Filter):
    def filter(self, record):
        # 비밀번호, 토큰 등 민감한 정보 마스킹
        if hasattr(record, 'msg'):
            record.msg = record.msg.replace('password=', 'password=***')
        return True
```

### 데이터 보호

✅ **데이터 암호화**:
- [ ] HTTPS 사용 (TLS 1.2 이상)
- [ ] 민감한 데이터 암호화 저장
- [ ] 백업 데이터 암호화

✅ **개인정보 보호**:
- [ ] GDPR/개인정보보호법 준수
- [ ] 개인정보 최소 수집 원칙
- [ ] 데이터 보관 기한 설정
- [ ] 사용자 데이터 삭제 기능

## 🛡️ 추가 보안 강화 방법

### 1. Security Headers

```python
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from secure import SecureHeaders

# 보안 헤더 설정
secure_headers = SecureHeaders()

@app.middleware("http")
async def set_secure_headers(request, call_next):
    response = await call_next(request)
    secure_headers.framework.fastapi(response)
    return response
```

### 2. 의존성 관리

```bash
# 보안 취약점 검사
pip install safety
safety check

# npm 패키지 검사
npm audit
npm audit fix
```

### 3. Docker 보안

```dockerfile
# 비루트 사용자로 실행
FROM python:3.11-slim
RUN useradd -m -u 1000 appuser
USER appuser

# 민감한 파일 제외
# .dockerignore
.env
*.log
*.key
*.pem
```

## 📊 보안 테스트

### 자동화된 보안 테스트

```python
# tests/test_security.py
import pytest
from fastapi.testclient import TestClient

def test_sql_injection(client: TestClient):
    """SQL Injection 테스트"""
    malicious_input = "'; DROP TABLE users; --"
    response = client.post("/api/v1/users/", json={
        "username": malicious_input,
        "password": "test"
    })
    assert response.status_code == 422  # 입력 검증 실패

def test_xss_prevention(client: TestClient):
    """XSS 방지 테스트"""
    xss_payload = "<script>alert('XSS')</script>"
    response = client.post("/api/v1/posts/", json={
        "content": xss_payload
    })
    # 응답에 스크립트가 실행 가능한 형태로 포함되지 않아야 함
    assert "<script>" not in response.text

def test_rate_limiting(client: TestClient):
    """Rate Limiting 테스트"""
    for i in range(10):
        response = client.post("/api/v1/auth/login", json={
            "username": "test",
            "password": "wrong"
        })
    # 10번째 요청은 제한되어야 함
    assert response.status_code == 429  # Too Many Requests
```

## 🚀 프로덕션 배포 전 최종 체크리스트

- [ ] 모든 SECRET_KEY와 비밀번호가 환경 변수로 이동됨
- [ ] .env 파일이 .gitignore에 추가됨
- [ ] HTTPS 설정 완료
- [ ] CORS 설정이 특정 도메인만 허용
- [ ] Rate Limiting 구현
- [ ] 로깅 시스템 구축
- [ ] 보안 헤더 설정
- [ ] 의존성 취약점 검사 완료
- [ ] 보안 테스트 통과
- [ ] 백업 및 복구 계획 수립

## 📚 참고 자료

- [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- [FastAPI Security](https://fastapi.tiangolo.com/tutorial/security/)
- [JWT Best Practices](https://tools.ietf.org/html/rfc8725)
- [Python Security](https://python.readthedocs.io/en/latest/library/secrets.html)

---
*최종 업데이트: 2026-01-24*
*Ankio Security Team*