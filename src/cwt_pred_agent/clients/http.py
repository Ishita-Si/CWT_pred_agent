from __future__ import annotations

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential


class HttpClient:
    def __init__(self, timeout: float = 20.0) -> None:
        self._client = httpx.Client(timeout=timeout)

    @retry(wait=wait_exponential(multiplier=1, min=1, max=8), stop=stop_after_attempt(3), reraise=True)
    def get_json(self, url: str, headers: dict | None = None, params: dict | None = None) -> dict | list:
        response = self._client.get(url, headers=headers, params=params)
        response.raise_for_status()
        return response.json()

    @retry(wait=wait_exponential(multiplier=1, min=1, max=8), stop=stop_after_attempt(3), reraise=True)
    def post_json(self, url: str, json_body: dict, headers: dict | None = None) -> dict | list:
        response = self._client.post(url, json=json_body, headers=headers)
        response.raise_for_status()
        return response.json()

    def close(self) -> None:
        self._client.close()
