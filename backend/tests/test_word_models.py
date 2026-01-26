"""
단어 검색 모델 테스트

TDD RED Phase: 실패하는 테스트를 먼저 작성
"""

import pytest
from pydantic import ValidationError


class TestWordSearchRequest:
    """WordSearchRequest 모델 테스트"""
    
    def test_valid_word(self):
        """유효한 단어로 요청 생성"""
        from app.schemas.word import WordSearchRequest
        
        request = WordSearchRequest(word="hello")
        assert request.word == "hello"
    
    def test_empty_word_raises_error(self):
        """빈 문자열은 ValidationError 발생"""
        from app.schemas.word import WordSearchRequest
        
        with pytest.raises(ValidationError) as exc_info:
            WordSearchRequest(word="")
        
        errors = exc_info.value.errors()
        assert any('word' in str(e) for e in errors)
    
    def test_whitespace_only_word_raises_error(self):
        """공백만 있는 문자열은 ValidationError 발생"""
        from app.schemas.word import WordSearchRequest
        
        with pytest.raises(ValidationError) as exc_info:
            WordSearchRequest(word="   ")
        
        errors = exc_info.value.errors()
        assert any('word' in str(e) for e in errors)
    
    def test_word_too_long_raises_error(self):
        """100자를 초과하는 단어는 ValidationError 발생"""
        from app.schemas.word import WordSearchRequest
        
        long_word = "a" * 101
        with pytest.raises(ValidationError) as exc_info:
            WordSearchRequest(word=long_word)
        
        errors = exc_info.value.errors()
        assert any('word' in str(e) for e in errors)
    
    def test_word_max_length_allowed(self):
        """100자 단어는 허용"""
        from app.schemas.word import WordSearchRequest
        
        max_word = "a" * 100
        request = WordSearchRequest(word=max_word)
        assert len(request.word) == 100
    
    def test_word_stripped(self):
        """앞뒤 공백은 자동 제거"""
        from app.schemas.word import WordSearchRequest
        
        request = WordSearchRequest(word="  hello  ")
        assert request.word == "hello"


class TestMeaning:
    """Meaning 모델 테스트"""
    
    def test_create_meaning(self):
        """의미 모델 생성"""
        from app.schemas.word import Meaning
        
        meaning = Meaning(
            part_of_speech="명사",
            order="1",
            value="안녕하세요",
            example_ori="Hello, world!",
            example_trans="안녕하세요, 세상!"
        )
        
        assert meaning.part_of_speech == "명사"
        assert meaning.order == "1"
        assert meaning.value == "안녕하세요"
        assert meaning.example_ori == "Hello, world!"
        assert meaning.example_trans == "안녕하세요, 세상!"
    
    def test_meaning_optional_fields(self):
        """선택적 필드는 None 허용"""
        from app.schemas.word import Meaning
        
        meaning = Meaning(
            part_of_speech="명사",
            order="1",
            value="안녕하세요"
        )
        
        assert meaning.example_ori is None
        assert meaning.example_trans is None


class TestWordSearchResponse:
    """WordSearchResponse 모델 테스트"""
    
    def test_create_response_with_results(self):
        """검색 결과가 있는 응답 생성"""
        from app.schemas.word import WordSearchResponse, Meaning
        
        meanings = [
            Meaning(
                part_of_speech="명사",
                order="1",
                value="안녕하세요",
                example_ori="Hello!",
                example_trans="안녕!"
            )
        ]
        
        response = WordSearchResponse(
            word="hello",
            found=True,
            meanings=meanings
        )
        
        assert response.word == "hello"
        assert response.found is True
        assert len(response.meanings) == 1
        assert response.meanings[0].value == "안녕하세요"
    
    def test_create_response_without_results(self):
        """검색 결과가 없는 응답 생성"""
        from app.schemas.word import WordSearchResponse
        
        response = WordSearchResponse(
            word="invalid_xyz_123",
            found=False,
            meanings=[]
        )
        
        assert response.word == "invalid_xyz_123"
        assert response.found is False
        assert len(response.meanings) == 0
    
    def test_response_json_serialization(self):
        """JSON 직렬화 테스트"""
        from app.schemas.word import WordSearchResponse, Meaning
        
        meanings = [
            Meaning(
                part_of_speech="명사",
                order="1",
                value="안녕하세요"
            )
        ]
        
        response = WordSearchResponse(
            word="hello",
            found=True,
            meanings=meanings
        )
        
        json_data = response.model_dump()
        
        assert json_data["word"] == "hello"
        assert json_data["found"] is True
        assert len(json_data["meanings"]) == 1
        assert json_data["meanings"][0]["value"] == "안녕하세요"
