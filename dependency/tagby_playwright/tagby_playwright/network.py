import asyncio
import json
import time
from datetime import datetime
from typing import Callable
from urllib.parse import urlparse

from playwright.async_api import Page, Request, Response

from domain.schema.request import NetworkRequest
from tagby_playwright.overlay import (
    get_overlay_init_script,
    get_add_request_script,
    get_update_request_script,
)


class NetworkCapture:
    """네트워크 요청/응답 캡처 (브라우저 오버레이 포함)"""

    # 필터링할 리소스 타입
    EXCLUDED_RESOURCE_TYPES = {
        "image",
        "stylesheet",
        "font",
        "media",
        "manifest",
    }

    # 필터링할 파일 확장자
    EXCLUDED_EXTENSIONS = {
        ".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp", ".ico",
        ".css", ".woff", ".woff2", ".ttf", ".eot",
        ".mp3", ".mp4", ".webm", ".ogg",
    }

    # API로 간주할 패턴
    API_PATTERNS = {
        "/api/",
        "/v1/",
        "/v2/",
        "/v3/",
        "/graphql",
        "/rest/",
        "/service/",
        "/data/",
        "/gateway/",
        ".json",
    }

    def __init__(
        self,
        on_request: Callable[[NetworkRequest], None] | None = None,
        filter_pattern: str | None = None,
        enable_overlay: bool = True,
    ):
        self.on_request = on_request
        self.filter_pattern = filter_pattern
        self.enable_overlay = enable_overlay
        self.requests: list[NetworkRequest] = []
        # Request 객체를 키로 사용하여 URL 불일치 문제 해결
        self._pending_requests: dict[Request, tuple[NetworkRequest, float]] = {}
        self._page: Page | None = None

    def _should_capture(self, url: str, resource_type: str) -> bool:
        """캡처해야 할 요청인지 확인"""
        # 리소스 타입 필터 (other 제외 - 일부 API가 other로 분류됨)
        if resource_type in self.EXCLUDED_RESOURCE_TYPES:
            return False

        # 확장자 필터
        parsed = urlparse(url)
        path_lower = parsed.path.lower()
        for ext in self.EXCLUDED_EXTENSIONS:
            if path_lower.endswith(ext):
                return False

        # 사용자 정의 필터
        if self.filter_pattern:
            if self.filter_pattern.lower() not in url.lower():
                return False

        return True

    def _is_api_request(self, url: str, content_type: str | None) -> bool:
        """API 요청인지 확인"""
        # URL 패턴 확인
        url_lower = url.lower()
        for pattern in self.API_PATTERNS:
            if pattern in url_lower:
                return True

        # Content-Type 확인 (더 광범위하게)
        if content_type:
            content_type_lower = content_type.lower()
            api_content_types = [
                "application/json",
                "text/json",
                "application/x-www-form-urlencoded",  # 폼 데이터도 API
                "application/xml",  # XML API
                "text/xml",
            ]
            if any(ct in content_type_lower for ct in api_content_types):
                return True

        return False

    async def _update_overlay(self, script: str) -> None:
        """오버레이 업데이트"""
        if not self.enable_overlay or not self._page:
            return
        try:
            await self._page.evaluate(script)
        except Exception:
            pass  # 페이지 이동 중 등의 에러 무시

    async def _handle_request_async(self, request: Request) -> None:
        """요청 이벤트 핸들러 (async)"""
        url = request.url
        resource_type = request.resource_type

        if not self._should_capture(url, resource_type):
            return

        # 요청 헤더
        headers = {}
        try:
            headers = await request.all_headers()
        except Exception:
            pass

        # 요청 바디
        body = None
        try:
            post_data = request.post_data
            if post_data:
                try:
                    body = json.loads(post_data)
                except json.JSONDecodeError:
                    body = post_data
        except Exception:
            pass

        network_request = NetworkRequest(
            timestamp=datetime.now(),
            method=request.method,
            url=url,
            request_headers=headers,
            request_body=body,
            resource_type=resource_type,
        )

        # 응답 대기를 위해 pending에 저장 (Request 객체를 키로 사용)
        self._pending_requests[request] = (network_request, time.time())

        # 오버레이에 요청 추가 (pending 상태)
        endpoint = urlparse(url).path
        script = get_add_request_script(
            method=request.method,
            url=url,
            endpoint=endpoint,
            request_headers=headers,
        )
        await self._update_overlay(script)

    async def _handle_response_async(self, response: Response) -> None:
        """응답 이벤트 핸들러 (async)"""
        # response.request를 통해 원래 요청 객체 접근
        request = response.request
        url = response.url

        if request not in self._pending_requests:
            return

        network_request, start_time = self._pending_requests.pop(request)

        # 응답 시간 계산
        network_request.response_time_ms = (time.time() - start_time) * 1000

        # 응답 상태
        network_request.response_status = response.status

        # 응답 헤더
        try:
            network_request.response_headers = await response.all_headers()
        except Exception:
            pass

        # Content-Type 확인
        content_type = network_request.response_headers.get("content-type", "")
        content_type_lower = content_type.lower()

        # JSON 응답인지 확인
        is_json_response = (
            "application/json" in content_type_lower or 
            "text/json" in content_type_lower or
            "text/javascript" in content_type_lower
        )

        # API 요청 여부 확인 (JSON 응답이면 무조건 API로 간주)
        network_request.is_api = self._is_api_request(url, content_type) or is_json_response

        # 응답 바디 수집 (Inspector 모드 지원 강화)
        response_body_preview = None
        try:
            body_bytes = await response.body()
            network_request.response_size = len(body_bytes)

            # Inspector 지원을 위해 더 많은 응답 수집
            should_collect_body = (
                is_json_response or
                network_request.is_api or
                network_request.resource_type in ("xhr", "fetch") or
                network_request.response_status in (200, 201, 304)  # 성공 응답
            )

            if not should_collect_body:
                # 수집 안 함
                pass
            elif is_json_response:
                # JSON 응답 파싱
                try:
                    network_request.response_body = json.loads(body_bytes.decode("utf-8"))
                    response_body_preview = network_request.response_body
                    network_request.is_api = True
                except (json.JSONDecodeError, UnicodeDecodeError):
                    # JSON 파싱 실패 시 텍스트로 저장
                    text = body_bytes.decode("utf-8", errors="replace")
                    if len(text) > 5000:
                        network_request.response_body = text[:5000] + "... (truncated)"
                    else:
                        network_request.response_body = text
                    response_body_preview = network_request.response_body
            else:
                # 텍스트 응답 처리
                try:
                    text = body_bytes.decode("utf-8", errors="replace")
                    text_stripped = text.strip()

                    # JSON-like 응답이면 파싱 시도
                    if text_stripped.startswith(("{", "[")):
                        try:
                            network_request.response_body = json.loads(text)
                            response_body_preview = network_request.response_body
                            network_request.is_api = True
                        except json.JSONDecodeError:
                            # JSON 파싱 실패해도 텍스트로 저장 (Inspector용)
                            if len(text) > 5000:
                                network_request.response_body = text[:5000] + "... (truncated)"
                            else:
                                network_request.response_body = text
                            response_body_preview = network_request.response_body
                    else:
                        # 작은 텍스트 응답은 저장 (Inspector용, 크기 제한 완화)
                        if len(text) < 10000:  # 5000 -> 10000으로 증가
                            network_request.response_body = text
                            response_body_preview = network_request.response_body
                        elif network_request.is_api:
                            # API 요청이면 크더라도 일부 저장
                            network_request.response_body = text[:5000] + "... (truncated)"
                            response_body_preview = network_request.response_body
                except Exception:
                    # 디코딩 실패 시 바이너리 표시
                    network_request.response_body = f"<binary data: {len(body_bytes)} bytes>"
        except Exception:
            # body() 호출 실패 (예: 리다이렉트)
            pass

        # 요청 목록에 추가
        self.requests.append(network_request)

        # 오버레이 업데이트
        script = get_update_request_script(
            url=url,
            status=network_request.response_status,
            time_ms=network_request.response_time_ms,
            size=network_request.response_size_formatted,
            is_api=network_request.is_api,
            response_body=response_body_preview,
            curl=network_request.to_curl(),
            request_headers=network_request.request_headers,
            response_headers=network_request.response_headers,
        )
        await self._update_overlay(script)

        # 콜백 호출
        if self.on_request:
            self.on_request(network_request)

    async def attach(self, page: Page) -> None:
        """페이지에 네트워크 캡처 연결"""
        self._page = page
        
        # Playwright async API는 async 핸들러를 직접 지원
        page.on("request", lambda req: asyncio.create_task(self._handle_request_async(req)))
        page.on("response", lambda resp: asyncio.create_task(self._handle_response_async(resp)))

    async def init_overlay(self) -> None:
        """오버레이 초기화 (페이지 로드 후 호출)"""
        if not self.enable_overlay or not self._page:
            return
        try:
            await self._page.evaluate(get_overlay_init_script())
            print("[✓] Overlay initialized successfully")
        except Exception as e:
            print(f"[✗] Failed to init overlay: {e}")

    def get_api_requests(self) -> list[NetworkRequest]:
        """API 요청만 반환"""
        return [r for r in self.requests if r.is_api]

    def clear(self) -> None:
        """요청 목록 초기화"""
        self.requests.clear()
        self._pending_requests.clear()
