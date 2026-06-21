import os
from typing import Any

import httpx


API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000").rstrip("/")


class APIClientError(RuntimeError):
    pass


class ResumeAnalyzerClient:
    def __init__(self, base_url: str = API_BASE_URL) -> None:
        self.base_url = base_url

    def upload_resume(self, filename: str, content: bytes, content_type: str) -> dict[str, Any]:
        files = {"file": (filename, content, content_type)}
        return self._request("POST", "/upload", files=files)

    def analyze_resume(
        self,
        *,
        text: str | None = None,
        file_id: int | None = None,
        candidate_name: str | None = None,
        user_email: str | None = None,
        user_full_name: str | None = None,
    ) -> dict[str, Any]:
        payload = {
            "text": text,
            "file_id": file_id,
            "candidate_name": candidate_name,
            "user_email": user_email,
            "user_full_name": user_full_name,
        }
        payload = {key: value for key, value in payload.items() if value not in (None, "")}
        return self._request("POST", "/analyze", json=payload, timeout=90)

    def get_history(self) -> list[dict[str, Any]]:
        return self._request("GET", "/history")

    def get_analysis(self, analysis_id: int) -> dict[str, Any]:
        return self._request("GET", f"/analysis/{analysis_id}")

    def delete_analysis(self, analysis_id: int) -> None:
        self._request("DELETE", f"/analysis/{analysis_id}", expect_json=False)

    def _request(self, method: str, path: str, expect_json: bool = True, **kwargs: Any) -> Any:
        try:
            with httpx.Client(base_url=self.base_url, timeout=30) as client:
                response = client.request(method, path, **kwargs)
                response.raise_for_status()
        except httpx.HTTPStatusError as exc:
            detail = exc.response.text
            try:
                detail = exc.response.json().get("detail", detail)
            except ValueError:
                pass
            raise APIClientError(f"API error {exc.response.status_code}: {detail}") from exc
        except httpx.HTTPError as exc:
            raise APIClientError(f"Could not connect to backend at {self.base_url}: {exc}") from exc

        if not expect_json or response.status_code == 204:
            return None
        return response.json()

