"""
Naver Dictionary API Analysis Script
네이버 영어사전 API 응답 구조 분석 스크립트

Usage:
    python test_naver_api.py
"""

import asyncio
import json
import httpx
import re
from typing import List, Dict, Any


# 테스트할 단어 목록
TEST_WORDS = [
    "hello",
    "world",
    "test",
    "python",
    "run",
    "invalid_xyz_123",  # 사전에 없을 가능성이 높은 단어
]

# Naver Dictionary API endpoint
NAVER_API_URL = "https://en.dict.naver.com/api3/enko/search"

# 필수 헤더
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
    "Referer": "https://en.dict.naver.com/",
    "Accept": "application/json"
}


def clean_html(text: str) -> str:
    """HTML 태그 제거"""
    if not text:
        return ""
    return re.sub(r'<[^>]+>', '', text)


async def fetch_word_data(word: str, client: httpx.AsyncClient) -> Dict[str, Any]:
    """
    네이버 영어사전 API로부터 단어 정보를 가져옵니다.
    
    Args:
        word: 검색할 영어 단어
        client: httpx AsyncClient 인스턴스
        
    Returns:
        API 응답 딕셔너리
    """
    params = {
        "query": word,
        "m": "mobile",
        "lang": "ko"
    }
    
    try:
        response = await client.get(
            NAVER_API_URL,
            params=params,
            headers=HEADERS,
            timeout=10.0
        )
        response.raise_for_status()
        
        data = response.json()
        
        # 검색 결과 추출
        items = data.get('searchResultMap', {}).get('searchResultListMap', {}).get('WORD', {}).get('items', [])
        
        result = {
            "word": word,
            "status_code": response.status_code,
            "found": len(items) > 0,
            "results_count": len(items)
        }
        
        if items:
            # 첫 번째 결과 파싱
            first_item = items[0]
            
            # 단어
            entry = clean_html(first_item.get('expEntry', ''))
            
            # 의미 추출
            meanings = []
            for means_group in first_item.get('meansCollector', []):
                part_of_speech = means_group.get('partOfSpeech', '')
                for meaning in means_group.get('means', []):
                    meanings.append({
                        'part_of_speech': part_of_speech,
                        'order': meaning.get('order', ''),
                        'value': meaning.get('value', ''),
                        'example_ori': clean_html(meaning.get('exampleOri', '')),
                        'example_trans': meaning.get('exampleTrans', '')
                    })
            
            result['entry'] = entry
            result['meanings'] = meanings
        
        return result
        
    except httpx.TimeoutException:
        return {
            "word": word,
            "error": "timeout",
            "message": "API 요청 타임아웃"
        }
    except httpx.HTTPStatusError as e:
        return {
            "word": word,
            "error": "http_error",
            "status_code": e.response.status_code,
            "message": str(e)
        }
    except Exception as e:
        return {
            "word": word,
            "error": "unknown",
            "message": str(e)
        }


async def analyze_api_structure():
    """
    네이버 API 응답 구조를 분석합니다.
    """
    print("=" * 80)
    print("Naver Dictionary API 구조 분석 시작")
    print("=" * 80)
    print()
    
    results = []
    
    async with httpx.AsyncClient() as client:
        for word in TEST_WORDS:
            print(f"📖 단어 '{word}' 검색 중...")
            result = await fetch_word_data(word, client)
            results.append(result)
            
            # 결과 출력
            if "error" in result:
                print(f"  ❌ 오류: {result.get('message')}")
            else:
                print(f"  ✅ 성공 (Status: {result['status_code']})")
                print(f"     발견: {result['found']}")
                if result['found']:
                    print(f"     결과 수: {result['results_count']}")
                    print(f"     단어: {result['entry']}")
                    print(f"     의미 수: {len(result['meanings'])}")
                    if result['meanings']:
                        first_meaning = result['meanings'][0]
                        print(f"     첫 번째 의미: {first_meaning['value'][:50]}...")
                
            # API 호출 간 간격 (rate limiting 방지)
            await asyncio.sleep(0.5)
            print()
    
    # 결과 저장
    output_file = "../docs/naver-api-analysis.json"
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    
    print("=" * 80)
    print(f"✅ 분석 완료! 결과가 {output_file}에 저장되었습니다.")
    print(f"📄 문서: ../docs/naver-api-response.md 참조")
    print("=" * 80)
    
    return results


async def main():
    """메인 함수"""
    await analyze_api_structure()


if __name__ == "__main__":
    asyncio.run(main())
