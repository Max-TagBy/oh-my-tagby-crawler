from datetime import datetime

from pydantic import BaseModel, Field, computed_field

from domain.schema.request import NetworkRequest


class SessionInfo(BaseModel):
    """크롤링 세션 정보"""

    url: str = Field(..., description="시작 URL")
    started_at: datetime = Field(default_factory=datetime.now)
    ended_at: datetime | None = Field(default=None)
    total_requests: int = Field(default=0)

    @computed_field
    @property
    def duration_seconds(self) -> float:
        """세션 지속 시간 (초)"""
        if self.ended_at is None:
            return (datetime.now() - self.started_at).total_seconds()
        return (self.ended_at - self.started_at).total_seconds()

    @computed_field
    @property
    def duration_formatted(self) -> str:
        """세션 지속 시간 포맷"""
        seconds = int(self.duration_seconds)
        minutes, secs = divmod(seconds, 60)
        hours, mins = divmod(minutes, 60)
        if hours > 0:
            return f"{hours}h {mins}m {secs}s"
        elif mins > 0:
            return f"{mins}m {secs}s"
        else:
            return f"{secs}s"


class EndpointSummary(BaseModel):
    """API 엔드포인트 요약 정보"""

    endpoint: str = Field(..., description="엔드포인트 경로")
    method: str = Field(..., description="HTTP 메서드")
    call_count: int = Field(default=0, description="호출 횟수")
    avg_response_time_ms: float = Field(default=0, description="평균 응답 시간")
    total_response_size: int = Field(default=0, description="총 응답 크기")
    status_codes: list[int] = Field(default_factory=list, description="발생한 상태 코드들")

    @computed_field
    @property
    def avg_response_size_formatted(self) -> str:
        """평균 응답 크기 포맷"""
        if self.call_count == 0:
            return "0 B"
        avg_size = self.total_response_size / self.call_count
        if avg_size < 1024:
            return f"{avg_size:.0f} B"
        elif avg_size < 1024 * 1024:
            return f"{avg_size / 1024:.1f} KB"
        else:
            return f"{avg_size / (1024 * 1024):.1f} MB"


class CrawlSession(BaseModel):
    """전체 크롤링 세션"""

    session_info: SessionInfo
    requests: list[NetworkRequest] = Field(default_factory=list)
    endpoints_summary: list[EndpointSummary] = Field(default_factory=list)

    def add_request(self, request: NetworkRequest) -> None:
        """요청 추가"""
        self.requests.append(request)
        self.session_info.total_requests = len(self.requests)

    def build_summary(self) -> None:
        """엔드포인트 요약 생성"""
        endpoint_map: dict[str, EndpointSummary] = {}

        for req in self.requests:
            if not req.is_api:
                continue

            key = f"{req.method}:{req.endpoint}"
            if key not in endpoint_map:
                endpoint_map[key] = EndpointSummary(
                    endpoint=req.endpoint,
                    method=req.method,
                )

            summary = endpoint_map[key]
            summary.call_count += 1
            summary.total_response_size += req.response_size
            if req.response_status and req.response_status not in summary.status_codes:
                summary.status_codes.append(req.response_status)

            # 평균 응답 시간 계산
            prev_total = summary.avg_response_time_ms * (summary.call_count - 1)
            summary.avg_response_time_ms = (prev_total + req.response_time_ms) / summary.call_count

        # 호출 횟수로 정렬
        self.endpoints_summary = sorted(endpoint_map.values(), key=lambda x: x.call_count, reverse=True)

    def finalize(self) -> None:
        """세션 종료 처리"""
        self.session_info.ended_at = datetime.now()
        self.build_summary()

    def to_export_dict(self) -> dict:
        """JSON 내보내기용 딕셔너리"""
        return {
            "session_info": {
                "url": self.session_info.url,
                "started_at": self.session_info.started_at.isoformat(),
                "ended_at": self.session_info.ended_at.isoformat() if self.session_info.ended_at else None,
                "total_requests": self.session_info.total_requests,
                "duration": self.session_info.duration_formatted,
            },
            "endpoints_summary": [
                {
                    "endpoint": s.endpoint,
                    "method": s.method,
                    "call_count": s.call_count,
                    "avg_response_time_ms": round(s.avg_response_time_ms, 2),
                    "avg_response_size": s.avg_response_size_formatted,
                    "status_codes": s.status_codes,
                }
                for s in self.endpoints_summary
            ],
            "requests": [
                {
                    "timestamp": r.timestamp.isoformat(),
                    "method": r.method,
                    "url": r.url,
                    "endpoint": r.endpoint,
                    "request_headers": r.request_headers,
                    "request_body": r.request_body,
                    "response_status": r.response_status,
                    "response_headers": r.response_headers,
                    "response_body": r.response_body,
                    "response_size": r.response_size,
                    "response_time_ms": round(r.response_time_ms, 2),
                    "curl": r.to_curl(),
                }
                for r in self.requests
                if r.is_api
            ],
        }
