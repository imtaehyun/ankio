"""
단어 검색 API 엔드포인트

SPEC-API-001: 영어 단어 검색 API
GET /api/v1/words/search?word={word}
"""

import httpx
from fastapi import APIRouter, HTTPException, Query, status

from app.schemas.word import Meaning, WordSearchRequest, WordSearchResponse
from app.services.naver_dict_service import NaverDictService

router = APIRouter(tags=["words"])


@router.get("/search", response_model=WordSearchResponse)
async def search_word(
    word: str = Query(..., min_length=1, max_length=100, description="검색할 영어 단어"),
) -> WordSearchResponse:
    """
    영어 단어 검색

    Args:
        word: 검색할 영어 단어 (1-100자)

    Returns:
        WordSearchResponse: 단어 검색 결과

    Raises:
        HTTPException 422: 입력 검증 실패
        HTTPException 503: 외부 API 타임아웃
        HTTPException 502: 외부 API HTTP 에러
    """
    # 입력 검증 (Pydantic 모델 사용)
    try:
        request = WordSearchRequest(word=word)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=f"입력 검증 실패: {e!s}"
        ) from None

    # 서비스 호출
    service = NaverDictService()

    try:
        result = await service.search_word(request.word)

        # Pydantic 모델로 변환
        meanings = [Meaning(**m) for m in result.get("meanings", [])]

        return WordSearchResponse(word=result["word"], found=result["found"], meanings=meanings)

    except httpx.TimeoutException as e:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail="외부 API 요청 타임아웃"
        ) from e
    except httpx.HTTPStatusError as e:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"외부 API HTTP 에러: {e.response.status_code}",
        ) from e
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR, detail=f"서버 내부 오류: {e!s}"
        ) from None
