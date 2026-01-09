from datetime import datetime
from typing import Any
from urllib.parse import quote, urlparse

from pydantic import BaseModel, Field, computed_field


class NetworkRequest(BaseModel):
    """네트워크 요청/응답 정보를 담는 스키마"""

    timestamp: datetime = Field(default_factory=datetime.now)
    method: str = Field(..., description="HTTP 메서드 (GET, POST, PUT, DELETE 등)")
    url: str = Field(..., description="요청 URL")

    # Request
    request_headers: dict[str, str] = Field(default_factory=dict)
    request_body: Any | None = Field(default=None, description="요청 바디 (JSON 등)")

    # Response
    response_status: int | None = Field(default=None, description="HTTP 상태 코드")
    response_headers: dict[str, str] = Field(default_factory=dict)
    response_body: Any | None = Field(default=None, description="응답 바디")
    response_size: int = Field(default=0, description="응답 크기 (bytes)")
    response_time_ms: float = Field(default=0, description="응답 시간 (ms)")

    # Metadata
    resource_type: str = Field(default="xhr", description="리소스 타입 (xhr, fetch, document 등)")
    is_api: bool = Field(default=False, description="API 요청 여부")

    @computed_field
    @property
    def endpoint(self) -> str:
        """URL에서 엔드포인트 경로만 추출"""
        parsed = urlparse(self.url)
        return parsed.path

    @computed_field
    @property
    def domain(self) -> str:
        """URL에서 도메인만 추출"""
        parsed = urlparse(self.url)
        return parsed.netloc

    @computed_field
    @property
    def response_size_formatted(self) -> str:
        """응답 크기를 읽기 좋은 형식으로 변환"""
        if self.response_size < 1024:
            return f"{self.response_size} B"
        elif self.response_size < 1024 * 1024:
            return f"{self.response_size / 1024:.1f} KB"
        else:
            return f"{self.response_size / (1024 * 1024):.1f} MB"

    @computed_field
    @property
    def status_emoji(self) -> str:
        """상태 코드에 따른 이모지"""
        if self.response_status is None:
            return "⏳"
        elif 200 <= self.response_status < 300:
            return "✅"
        elif 300 <= self.response_status < 400:
            return "↪️"
        elif 400 <= self.response_status < 500:
            return "⚠️"
        else:
            return "❌"

    def to_curl(self) -> str:
        """cURL 명령어로 변환"""
        parts = [f"curl -X {self.method}"]

        # URL (특수문자 이스케이프)
        parts.append(f"'{self.url}'")

        # Headers
        skip_headers = {"content-length", "host", "connection", "accept-encoding"}
        for key, value in self.request_headers.items():
            if key.lower() not in skip_headers:
                # 헤더 값에서 따옴표 이스케이프
                escaped_value = value.replace("'", "'\\''")
                parts.append(f"-H '{key}: {escaped_value}'")

        # Body
        if self.request_body:
            if isinstance(self.request_body, dict):
                import json

                body_str = json.dumps(self.request_body, ensure_ascii=False)
                escaped_body = body_str.replace("'", "'\\''")
                parts.append(f"-d '{escaped_body}'")
            elif isinstance(self.request_body, str):
                escaped_body = self.request_body.replace("'", "'\\''")
                parts.append(f"-d '{escaped_body}'")

        return " \\\n  ".join(parts)

    def matches_filter(self, filter_pattern: str) -> bool:
        """필터 패턴과 매치되는지 확인"""
        if not filter_pattern:
            return True
        return filter_pattern.lower() in self.url.lower()
