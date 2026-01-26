"""
Naver Dictionary API 서비스

SPEC-API-001: 영어 단어 검색 API
네이버 영어사전 API를 호출하여 단어 의미를 가져옵니다.
"""

import re
from typing import Any, ClassVar

import httpx


class NaverDictService:
    """
    Naver Dictionary API 서비스 클래스

    Features:
    - 단어 검색
    - HTML 태그 제거
    - 타임아웃 처리 (10초)
    """

    # API 설정
    API_URL = "https://en.dict.naver.com/api3/enko/search"
    TIMEOUT = 10.0

    # 필수 헤더
    HEADERS: ClassVar[dict[str, str]] = {
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
        "Referer": "https://en.dict.naver.com/",
        "Accept": "application/json",
    }

    def _clean_html(self, text: str) -> str:
        """
        HTML 태그 제거

        Args:
            text: HTML 태그가 포함된 텍스트

        Returns:
            HTML 태그가 제거된 텍스트
        """
        if not text:
            return ""
        return re.sub(r"<[^>]+>", "", text)

    async def search_word(self, word: str) -> dict[str, Any]:
        """
        단어 검색

        Args:
            word: 검색할 영어 단어

        Returns:
            검색 결과 딕셔너리
            - word: 검색한 단어
            - found: 검색 결과 발견 여부
            - meanings: 의미 목록

        Raises:
            httpx.TimeoutException: 타임아웃 발생
            httpx.HTTPStatusError: HTTP 에러 발생
        """
        params = {"query": word, "m": "mobile", "lang": "ko"}

        async with httpx.AsyncClient() as client:
            response = await client.get(
                self.API_URL, params=params, headers=self.HEADERS, timeout=self.TIMEOUT
            )

            # HTTP 에러 체크
            response.raise_for_status()

            # 응답 파싱
            data = response.json()

            # 검색 결과 추출
            items = (
                data.get("searchResultMap", {})
                .get("searchResultListMap", {})
                .get("WORD", {})
                .get("items", [])
            )

            # 결과가 없는 경우
            if not items:
                return {"word": word, "found": False, "meanings": []}

            # 첫 번째 결과 파싱
            first_item = items[0]

            # 의미 추출
            meanings: list[dict[str, Any]] = []
            for means_group in first_item.get("meansCollector", []):
                part_of_speech = means_group.get("partOfSpeech", "")

                for meaning in means_group.get("means", []):
                    meanings.append(
                        {
                            "part_of_speech": part_of_speech,
                            "order": meaning.get("order", ""),
                            "value": meaning.get("value", ""),
                            "example_ori": self._clean_html(meaning.get("exampleOri", "")),
                            "example_trans": meaning.get("exampleTrans", ""),
                        }
                    )

            return {"word": word, "found": True, "meanings": meanings}
