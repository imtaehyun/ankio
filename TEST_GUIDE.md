# 테스트 실행 가이드

## 빠른 시작

### 모든 테스트 실행
```bash
npm test
```

### 개별 테스트 실행

#### 백엔드 테스트
```bash
cd backend
pytest                      # 모든 테스트
pytest -m unit             # 유닛 테스트만
pytest -m integration      # 통합 테스트만
pytest --cov=app          # 커버리지 포함
```

#### 프론트엔드 테스트
```bash
cd frontend
npm test                   # 모든 테스트
npm run test:watch        # 감시 모드
npm run test:coverage     # 커버리지 포함
```

#### E2E 테스트
```bash
npx playwright test              # 모든 E2E 테스트
npx playwright test --ui        # UI 모드로 실행
npx playwright test --debug     # 디버그 모드
npx playwright test --headed    # 브라우저 보면서 실행
```

## 테스트 구조

### 백엔드 테스트 (pytest)
```
backend/
├── tests/
│   ├── conftest.py          # 공통 픽스처
│   ├── test_auth.py         # 인증 테스트
│   ├── test_users.py        # 사용자 API 테스트
│   ├── test_models.py       # 모델 테스트
│   ├── test_schemas.py     # 스키마 검증 테스트
│   └── test_services.py    # 서비스 레이어 테스트
├── pytest.ini              # pytest 설정
└── .coveragerc            # 커버리지 설정
```

### 프론트엔드 테스트 (Jest)
```
frontend/
├── __tests__/
│   └── components/
│       └── ui/
│           ├── button.test.tsx
│           ├── input.test.tsx
│           └── card.test.tsx
├── jest.config.js         # Jest 설정
└── jest.setup.js         # Jest 환경 설정
```

### E2E 테스트 (Playwright)
```
e2e/
├── auth.spec.ts           # 인증 플로우 테스트
├── user-management.spec.ts # 사용자 관리 테스트
└── helpers/
    └── auth.helper.ts     # 인증 헬퍼
```

## 커버리지 목표

### 현재 설정된 목표
- **백엔드**: 85% 라인 커버리지
- **프론트엔드**: 85% 라인 커버리지
- **E2E**: 중요 사용자 플로우 100%

### 커버리지 리포트 확인

#### 백엔드 커버리지
```bash
cd backend
pytest --cov=app --cov-report=html
open htmlcov/index.html
```

#### 프론트엔드 커버리지
```bash
cd frontend
npm run test:coverage
open coverage/lcov-report/index.html
```

## 테스트 작성 가이드

### 백엔드 테스트 작성

#### 유닛 테스트
```python
@pytest.mark.unit
def test_function_name(fixture):
    # Given
    data = create_test_data()

    # When
    result = function_under_test(data)

    # Then
    assert result.status == "success"
```

#### 통합 테스트
```python
@pytest.mark.integration
async def test_api_endpoint(async_client):
    # Given
    payload = {"key": "value"}

    # When
    response = await async_client.post("/api/endpoint", json=payload)

    # Then
    assert response.status_code == 200
```

### 프론트엔드 테스트 작성

#### 컴포넌트 테스트
```typescript
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'

test('should handle user interaction', async () => {
  // Arrange
  const handleClick = jest.fn()
  render(<Button onClick={handleClick}>Click me</Button>)

  // Act
  await userEvent.click(screen.getByRole('button'))

  // Assert
  expect(handleClick).toHaveBeenCalledTimes(1)
})
```

### E2E 테스트 작성

```typescript
import { test, expect } from '@playwright/test'

test('user can complete workflow', async ({ page }) => {
  // Navigate
  await page.goto('/page')

  // Interact
  await page.fill('[name="input"]', 'value')
  await page.click('button[type="submit"]')

  // Assert
  await expect(page).toHaveURL('/success')
  await expect(page.locator('text=Success')).toBeVisible()
})
```

## CI/CD 통합

GitHub Actions에서 자동으로 실행됩니다:
- Pull Request 생성 시
- main/develop 브랜치 푸시 시

결과는 GitHub Actions 탭에서 확인 가능합니다.

## 문제 해결

### 일반적인 문제

#### pytest가 실행되지 않을 때
```bash
cd backend
pip install -e ".[dev]"
```

#### Jest 테스트가 실패할 때
```bash
cd frontend
rm -rf node_modules
npm install
```

#### Playwright 테스트가 실패할 때
```bash
npx playwright install
npx playwright install-deps
```

### 디버깅 팁

1. **백엔드 디버깅**
   ```bash
   pytest -vv --tb=short  # 자세한 출력
   pytest --pdb           # 실패 시 디버거 실행
   ```

2. **프론트엔드 디버깅**
   ```bash
   npm run test:watch     # 변경사항 감시
   npm test -- --verbose  # 자세한 출력
   ```

3. **E2E 디버깅**
   ```bash
   npx playwright test --debug     # 디버거 모드
   npx playwright test --trace on  # 트레이스 기록
   ```

## 모범 사례

1. **테스트 격리**: 각 테스트는 독립적이어야 함
2. **명확한 이름**: 테스트 이름은 테스트 내용을 명확히 설명
3. **AAA 패턴**: Arrange-Act-Assert 패턴 사용
4. **픽스처 활용**: 반복되는 설정은 픽스처로 추출
5. **목업 사용**: 외부 의존성은 목업으로 대체
6. **빠른 실행**: 유닛 테스트는 빠르게 실행되어야 함

## 추가 리소스

- [pytest 문서](https://docs.pytest.org/)
- [Jest 문서](https://jestjs.io/)
- [Playwright 문서](https://playwright.dev/)
- [Testing Library 문서](https://testing-library.com/)

---

최종 업데이트: 2024-01-23
버전: 1.0.0