from trading_lab.infrastructure.http_client.client import HTTPClient
import requests
import pytest
from unittest.mock import MagicMock, patch


def test_http_client_initializes_with_default_configuration():
    client = HTTPClient()

    assert isinstance(client._session, requests.Session)
    assert client.timeout == 10
    assert client.max_retries == 3


def test_client_initializes_with_custom_headers():
    client = HTTPClient(headers={"Authorization": "Bearer test-token"})
    assert client._session.headers["Authorization"] == "Bearer test-token"



def test_get_passes_custom_headers_to_session():
    client = HTTPClient()
    response = MagicMock()

    with patch.object(client._session, "get") as mock_get:
        mock_get.return_value = response
        result = client.get(url = "https://example.com/data", headers={"Authorization": "Bearer test-token"})
        mock_get.assert_called_once_with(
            "https://example.com/data",
            params=None,
            headers={"Authorization": "Bearer test-token"},
            timeout=10
        )

        assert result is response



def test_get_passes_params_to_session():
    client = HTTPClient()
    response = MagicMock()

    with patch.object(client._session, "get") as mock_get:
        mock_get.return_value = response
        result = client.get(url = "https://example.com/data", params={"symbol": "AAPL", "interval": "1h"})
        mock_get.assert_called_once_with(
            "https://example.com/data",
            params={"symbol": "AAPL", "interval": "1h"},
            headers=None,
            timeout=10
        )

        assert result is response




def test_client_rejects_invalid_headers():
    with pytest.raises(TypeError):
        HTTPClient(headers=["Authorization", "Bearer token"])


@pytest.mark.parametrize(
    "key, value, expected_exception",
    [
        (123, "123", TypeError),
        ("123", 123, TypeError),
    ]
)
def test_client_rejects_headers_with_non_string_keys_or_values(key, value, expected_exception):
    with pytest.raises(expected_exception):
        HTTPClient(headers={key: value})



@pytest.mark.parametrize(
    "timeout, expected_exception",
    [
        (0, ValueError),
        (-1, ValueError),
        ("10", TypeError),
        (None, TypeError),
        (True, TypeError),
        (float("inf"), ValueError),
        (float("nan"), ValueError),
    ]
)
def test_client_rejects_invalid_timeout(timeout, expected_exception):
    with pytest.raises(expected_exception):
        HTTPClient(timeout=timeout)



@pytest.mark.parametrize(
    "max_retries, expected_exception",
    [
        (-1, ValueError),
        (3.5, TypeError),
        ("3", TypeError),
        (None, TypeError),
        (True, TypeError),
    ]
)
def test_client_rejects_invalid_max_retries(max_retries, expected_exception):
    with pytest.raises(expected_exception):
        HTTPClient(max_retries=max_retries)

def test_max_retries_zero():
    client = HTTPClient(max_retries=0)
    assert client.max_retries == 0


def test_client_get_request():
    client = HTTPClient()
    response = MagicMock()

    with patch.object(client._session, "get") as mock_get:
        mock_get.return_value = response

        result = client.get("https://example.com/data")
        assert result is response
        response.raise_for_status.assert_called_once()
        mock_get.assert_called_once_with(
            "https://example.com/data",
            params=None,
            headers=None,
            timeout=10
        )




def test_get_raises_http_error_when_response_status_is_error():
    client = HTTPClient()
    response = MagicMock()
    response.raise_for_status.side_effect = requests.exceptions.HTTPError("500 Server Error")

    with patch.object(client._session, "get") as mock_get:
        mock_get.return_value = response
        with pytest.raises(requests.exceptions.HTTPError):
            client.get("https://example.com/data")



def test_get_uses_custom_timeout():
    client = HTTPClient()
    response = MagicMock()

    with patch.object(client._session, "get") as mock_get:
        mock_get.return_value = response
        client.get("https://example.com/data", timeout=30)
        response.raise_for_status.assert_called_once()
        
        mock_get.assert_called_once_with(
            "https://example.com/data",
            params=None,
            headers=None,
            timeout=30
        )


def test_get_uses_client_default_timeout():
    client = HTTPClient(timeout=15)
    response = MagicMock()

    with patch.object(client._session, "get") as mock_get:
        mock_get.return_value = response
        client.get("https://example.com/data")
        response.raise_for_status.assert_called_once()
        
        mock_get.assert_called_once_with(
            "https://example.com/data",
            params=None,
            headers=None,
            timeout=15
        )


def test_client_close():
    client = HTTPClient()

    with patch.object(client._session, "close") as mock_close:
        client.close()
        mock_close.assert_called_once()
        

def test_client_context_manager():
    client = HTTPClient()
    with client as result:
        assert result is client


def test_client_context_manager_closes_session():
    client = HTTPClient(timeout=15)
        
    with patch.object(client._session, "close") as mock_close:
        with client:
            pass
        mock_close.assert_called_once()