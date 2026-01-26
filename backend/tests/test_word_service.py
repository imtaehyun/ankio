"""
단어 검색 서비스 테스트

TDD RED Phase: 실패하는 테스트를 먼저 작성
"""

import pytest
import httpx
from unittest.mock import Mock, AsyncMock, patch


class TestNaverDictService:
    """NaverDictService 테스트"""
    
    @pytest.mark.asyncio
    async def test_search_word_success(self):
        """단어 검색 성공 테스트"""
        from app.services.naver_dict_service import NaverDictService
        
        service = NaverDictService()
        result = await service.search_word("hello")
        
        assert result is not None
        assert "word" in result
        assert "found" in result
        assert "meanings" in result
    
    @pytest.mark.asyncio
    async def test_search_word_with_mock_response(self):
        """Mock을 사용한 단어 검색 테스트"""
        from app.services.naver_dict_service import NaverDictService
        
        # Mock 응답 데이터
        mock_response_data = {
            "searchResultMap": {
                "searchResultListMap": {
                    "WORD": {
                        "items": [
                            {
                                "expEntry": "<strong>hello</strong>",
                                "meansCollector": [
                                    {
                                        "partOfSpeech": "명사",
                                        "means": [
                                            {
                                                "order": "1",
                                                "value": "안녕하세요",
                                                "exampleOri": "Hello!",
                                                "exampleTrans": "안녕!"
                                            }
                                        ]
                                    }
                                ]
                            }
                        ]
                    }
                }
            }
        }
        
        # httpx.AsyncClient를 Mock
        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = mock_response_data
            mock_response.raise_for_status = Mock()
            
            mock_client.get = AsyncMock(return_value=mock_response)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client_class.return_value = mock_client
            
            service = NaverDictService()
            result = await service.search_word("hello")
            
            assert result["word"] == "hello"
            assert result["found"] is True
            assert len(result["meanings"]) == 1
            assert result["meanings"][0]["value"] == "안녕하세요"
    
    @pytest.mark.asyncio
    async def test_search_word_not_found(self):
        """단어를 찾을 수 없는 경우"""
        from app.services.naver_dict_service import NaverDictService
        
        # Mock 응답 데이터 (결과 없음)
        mock_response_data = {
            "searchResultMap": {
                "searchResultListMap": {
                    "WORD": {
                        "items": []
                    }
                }
            }
        }
        
        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_response = Mock()
            mock_response.status_code = 200
            mock_response.json.return_value = mock_response_data
            mock_response.raise_for_status = Mock()
            
            mock_client.get = AsyncMock(return_value=mock_response)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client_class.return_value = mock_client
            
            service = NaverDictService()
            result = await service.search_word("invalid_xyz_123")
            
            assert result["word"] == "invalid_xyz_123"
            assert result["found"] is False
            assert len(result["meanings"]) == 0
    
    @pytest.mark.asyncio
    async def test_search_word_timeout(self):
        """타임아웃 에러 처리"""
        from app.services.naver_dict_service import NaverDictService
        
        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client.get = AsyncMock(side_effect=httpx.TimeoutException("Timeout"))
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client_class.return_value = mock_client
            
            service = NaverDictService()
            
            with pytest.raises(httpx.TimeoutException):
                await service.search_word("hello")
    
    @pytest.mark.asyncio
    async def test_search_word_http_error(self):
        """HTTP 에러 처리"""
        from app.services.naver_dict_service import NaverDictService
        
        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_response = Mock()
            mock_response.status_code = 500
            mock_response.raise_for_status = Mock(
                side_effect=httpx.HTTPStatusError(
                    "Server Error", 
                    request=Mock(), 
                    response=mock_response
                )
            )
            
            mock_client.get = AsyncMock(return_value=mock_response)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client_class.return_value = mock_client
            
            service = NaverDictService()
            
            with pytest.raises(httpx.HTTPStatusError):
                await service.search_word("hello")
    
    @pytest.mark.asyncio
    async def test_clean_html(self):
        """HTML 태그 제거 테스트"""
        from app.services.naver_dict_service import NaverDictService
        
        service = NaverDictService()
        
        # HTML 태그가 있는 텍스트
        html_text = "<strong>hello</strong>"
        cleaned = service._clean_html(html_text)
        assert cleaned == "hello"
        
        # 여러 HTML 태그
        html_text = '<span class="test">world</span>'
        cleaned = service._clean_html(html_text)
        assert cleaned == "world"
        
        # HTML 태그 없는 텍스트
        plain_text = "plain text"
        cleaned = service._clean_html(plain_text)
        assert cleaned == "plain text"
