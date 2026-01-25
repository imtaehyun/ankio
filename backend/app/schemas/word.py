"""
단어 검색 관련 Pydantic 스키마

SPEC-API-001: 영어 단어 검색 API
"""


from pydantic import BaseModel, Field, field_validator


class WordSearchRequest(BaseModel):
    """
    단어 검색 요청 모델

    Validation Rules:
    - word: 1-100자, 빈 문자열 불가, 앞뒤 공백 제거
    """

    word: str = Field(..., min_length=1, max_length=100, description="검색할 영어 단어")

    @field_validator("word")
    @classmethod
    def validate_word(cls, v: str) -> str:
        """단어 검증 및 정규화"""
        # 앞뒤 공백 제거
        v = v.strip()

        # 빈 문자열 검증
        if not v:
            raise ValueError("단어는 빈 문자열일 수 없습니다")

        return v


class Meaning(BaseModel):
    """
    단어 의미 모델

    Fields:
    - part_of_speech: 품사 (예: "명사", "동사")
    - order: 의미 순서
    - value: 한국어 의미
    - example_ori: 영어 예문 (선택적)
    - example_trans: 한국어 예문 번역 (선택적)
    """

    part_of_speech: str = Field(..., description="품사")
    order: str = Field(..., description="의미 순서")
    value: str = Field(..., description="한국어 의미")
    example_ori: str | None = Field(None, description="영어 예문")
    example_trans: str | None = Field(None, description="한국어 예문 번역")


class WordSearchResponse(BaseModel):
    """
    단어 검색 응답 모델

    Fields:
    - word: 검색한 단어
    - found: 검색 결과 발견 여부
    - meanings: 의미 목록
    """

    word: str = Field(..., description="검색한 단어")
    found: bool = Field(..., description="검색 결과 발견 여부")
    meanings: list[Meaning] = Field(default_factory=list, description="의미 목록")
