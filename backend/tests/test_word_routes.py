"""
단어 검색 API 엔드포인트 테스트

TDD RED Phase: 실패하는 통합 테스트를 먼저 작성
"""

import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch, AsyncMock, Mock
import httpx


@pytest.fixture
def client():
    """Test client fixture"""
    from app.main import app
    return TestClient(app)


class TestWordSearchEndpoint:
    """GET /api/v1/words/search 엔드포인트 테스트"""
    
    def test_search_word_success(self, client):
        """단어 검색 성공"""
        # Mock Naver API 응답
        mock_response_data = {
            "searchResultMap": {
                "searchResultListMap": {
                    "WORD": {
                        "items": [
                            {
                                "expEntry": "<strong>hello</strong>",
                                "meansCollector": [
                                    {
                                        "partOfSpeech": "감탄사",
                                        "means": [
                                            {
                                                "order": "1",
                                                "value": "안녕하세요",
                                                "exampleOri": "<strong>Hello</strong>!",
                                                "exampleTrans": "안녕하세요!"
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
        
        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_response = Mock()  # Mock, not AsyncMock
            mock_response.status_code = 200
            mock_response.json.return_value = mock_response_data
            mock_response.raise_for_status = Mock()  # Sync Mock
            
            mock_client.get = AsyncMock(return_value=mock_response)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client_class.return_value = mock_client
            
            response = client.get("/api/v1/words/search?word=hello")
            
            assert response.status_code == 200
            data = response.json()
            
            assert data["word"] == "hello"
            assert data["found"] is True
            assert len(data["meanings"]) == 1
            assert data["meanings"][0]["value"] == "안녕하세요"
            assert data["meanings"][0]["example_ori"] == "Hello!"
    
    def test_search_word_not_found(self, client):
        """단어를 찾을 수 없는 경우"""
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
            
            response = client.get("/api/v1/words/search?word=invalid_xyz_123")
            
            assert response.status_code == 200
            data = response.json()
            
            assert data["word"] == "invalid_xyz_123"
            assert data["found"] is False
            assert len(data["meanings"]) == 0
    
    def test_search_word_missing_parameter(self, client):
        """word 파라미터 누락"""
        response = client.get("/api/v1/words/search")
        assert response.status_code == 422  # Validation error
    
    def test_search_word_empty_string(self, client):
        """빈 문자열 검색"""
        response = client.get("/api/v1/words/search?word=")
        assert response.status_code == 422  # Validation error
    
    def test_search_word_whitespace_only(self, client):
        """공백만 있는 문자열 검색"""
        response = client.get("/api/v1/words/search?word=   ")
        assert response.status_code == 422  # Validation error
    
    def test_search_word_too_long(self, client):
        """100자를 초과하는 단어 검색"""
        long_word = "a" * 101
        response = client.get(f"/api/v1/words/search?word={long_word}")
        assert response.status_code == 422  # Validation error
    
    def test_search_word_timeout(self, client):
        """타임아웃 에러"""
        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_client.get = AsyncMock(side_effect=httpx.TimeoutException("Timeout"))
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client_class.return_value = mock_client
            
            response = client.get("/api/v1/words/search?word=hello")
            
            assert response.status_code == 503  # Service Unavailable
            data = response.json()
            assert "detail" in data
    
    def test_search_word_http_error(self, client):
        """HTTP 에러"""
        with patch("httpx.AsyncClient") as mock_client_class:
            mock_client = AsyncMock()
            mock_response = Mock()
            mock_response.status_code = 500
            
            # Create a proper HTTPStatusError
            request_mock = Mock()
            error = httpx.HTTPStatusError(
                "Server Error",
                request=request_mock,
                response=mock_response
            )
            mock_response.raise_for_status = Mock(side_effect=error)
            
            mock_client.get = AsyncMock(return_value=mock_response)
            mock_client.__aenter__ = AsyncMock(return_value=mock_client)
            mock_client.__aexit__ = AsyncMock(return_value=None)
            mock_client_class.return_value = mock_client
            
            response = client.get("/api/v1/words/search?word=hello")
            
            assert response.status_code == 502  # Bad Gateway
            data = response.json()
            assert "detail" in data
