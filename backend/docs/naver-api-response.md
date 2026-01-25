# Naver Dictionary API 응답 구조 문서

## API 엔드포인트

```
GET https://en.dict.naver.com/api3/enko/search
```

## 필수 요청 파라미터

- `query`: 검색할 영어 단어
- `m`: `mobile` (고정값)
- `lang`: `ko` (한국어)

## 필수 요청 헤더

```
User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)
Referer: https://en.dict.naver.com/
Accept: application/json
```

> **중요**: User-Agent와 Referer 헤더가 없으면 빈 응답이 반환됩니다.

## 응답 구조

### 최상위 구조

```json
{
  "searchResultMap": {
    "searchResultListMap": {
      "WORD": { ... },
      "OPEN": { ... },
      "MEANING": { ... },
      "EXAMPLE": { ... },
      "VLIVE": { ... },
      "THESAURUS": { ... }
    }
  },
  "mode": "...",
  "query": "...",
  ...
}
```

### WORD 섹션 (주요 검색 결과)

```json
{
  "query": "hello",
  "items": [ ... ],
  "total": 5
}
```

### Item 구조 (각 검색 결과)

```json
{
  "expEntry": "<strong>hello</strong>",
  "phoneticSymbol": null,
  "meaningCount": 0,
  "meansCollector": [
    {
      "partOfSpeech": "감탄사, 명사",
      "partOfSpeech2": "INTERJECTION, NOUN",
      "means": [
        {
          "order": "1",
          "value": "(만났을 때의 인사로) 안녕(하세요), 인사, (전화에서나 남의 관심을 끌 때) 여보세요",
          "exampleOri": "<strong>Hello</strong> John, how are you?",
          "exampleTrans": "안녕하세요, 존. 어떻게 지내세요?"
        }
      ]
    }
  ]
}
```

## 데이터 추출 경로

### 단어 검색 결과 목록

```python
items = response_json['searchResultMap']['searchResultListMap']['WORD']['items']
```

### 각 결과에서 데이터 추출

```python
for item in items:
    # 단어 (HTML 제거 필요)
    word = item['expEntry']  # e.g., "<strong>hello</strong>"
    
    # 의미 그룹
    for means_group in item['meansCollector']:
        part_of_speech = means_group['partOfSpeech']  # 품사
        
        # 각 의미
        for meaning in means_group['means']:
            korean_meaning = meaning['value']  # 한국어 의미
            example_english = meaning['exampleOri']  # 예문 (영어)
            example_korean = meaning['exampleTrans']  # 예문 번역 (한국어)
```

## 주요 필드 설명

| 필드 | 타입 | 설명 |
|-----|------|-----|
| `expEntry` | string | 단어 표시 (HTML 태그 포함) |
| `phoneticSymbol` | string\|null | 발음 기호 (있는 경우) |
| `meansCollector` | array | 의미 그룹 배열 |
| `partOfSpeech` | string | 품사 (한국어) |
| `partOfSpeech2` | string | 품사 (영어) |
| `means` | array | 의미 목록 |
| `order` | string | 의미 순서 |
| `value` | string | 한국어 의미 |
| `exampleOri` | string | 영어 예문 (HTML 포함) |
| `exampleTrans` | string | 한국어 예문 번역 |

## HTML 처리

응답에 포함된 HTML 태그:
- `<strong>`: 강조 (검색어 하이라이트)
- `<span class="related_word">`: 관련 단어

파싱 시 HTML 태그 제거 필요 (예: `html.unescape()` + 정규식)

## 에러 처리

- **404/빈 응답**: 헤더 누락
- **타임아웃**: 10초 타임아웃 권장
- **검색 결과 없음**: `items` 배열이 비어있음

## MVP 구현에 필요한 최소 데이터

1. **단어**: `expEntry` (HTML 제거 후)
2. **의미 목록**: `meansCollector[].means[].value`
3. **예문** (선택적): `meansCollector[].means[].exampleOri`

## 샘플 응답

전체 응답 예시는 `hello_full_response.json` 참조.

---

**분석 일자**: 2026-01-24
**분석 도구**: `backend/scripts/test_naver_api.py`
