import requests
from requests.adapters import HTTPAdapter
import math
from typing import Self
from collections.abc import Mapping, Sequence

class HTTPClient:

    def __init__(self, headers: Mapping | None = None, timeout:int | float = 10, max_retries: int=3):
        self.timeout = timeout
        self.max_retries = max_retries

        # validation
        self._validate_timeout(timeout)
        self._validate_headers(headers)
        self._validate_max_retries()
        
        # session creation after validation
        self._session = requests.Session()
        if headers is not None:             
            self._session.headers.update(headers)
        
        adapter = HTTPAdapter(
            max_retries=self.max_retries
        )

        self._session.mount("https://", adapter)
        self._session.mount("http://", adapter)


    def _validate_max_retries(self) -> None:
        if isinstance(self.max_retries, bool) or not isinstance(self.max_retries, int):
            raise TypeError("Max Retries must be Integer")
        
        if self.max_retries < 0:
            raise ValueError("Max Retries must be Integer and gte 0")

    def _validate_headers(self, headers: Mapping | None) -> None:
        if not isinstance(headers, Mapping) and headers is not None:
            raise TypeError("Headers must be a Mapping")

        if headers is not None:
            for key, value in headers.items():
                if not isinstance(key, str) or not isinstance(value, str):
                    raise TypeError("Headers keys and values must be strings")

    def _validate_timeout(self, timeout: int | float) -> None:
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)): 
            raise TypeError("Timeout must be Integer / Float")
                
        if timeout <= 0:
            raise ValueError("Timeout must be gt 0")

        if not math.isfinite(timeout):
            raise ValueError("Timeout must be gt 0")

        
    def get(self, url: str, params: Mapping | Sequence | None = None, headers: Mapping | None = None, timeout: int | float | None = None ) -> requests.Response:
        if timeout is None:
            timeout = self.timeout

        self._validate_headers(headers)
        self._validate_timeout(timeout)
        response =  self._session.get(url, params=params, headers=headers, timeout=timeout)
        response.raise_for_status()
        return response

    def close(self) -> None:
        self._session.close()

    def __enter__(self) -> Self:
        return self
    
    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.close()