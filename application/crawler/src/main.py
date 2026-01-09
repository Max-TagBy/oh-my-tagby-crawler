#!/usr/bin/env python3
"""
Revu Network Monitor - Interactive Browser Network Capture Tool

브라우저를 직접 조작하면서 실시간으로 네트워크 API 요청을 모니터링하는 도구
브라우저 내 오버레이 UI로 요청을 확인할 수 있습니다.
"""

import asyncio
import json
import signal
import sys
from datetime import datetime
from pathlib import Path

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from domain.schema.request import NetworkRequest
from domain.schema.session import CrawlSession, SessionInfo
from tagby_playwright import BrowserManager, NetworkCapture


console = Console()


def print_header(url: str) -> None:
    """헤더 출력"""
    console.print()
    console.print(Panel(
        Text.from_markup(
            f"[bold cyan]🔍 Revu Network Monitor[/bold cyan]\n"
            f"[dim]URL: {url}[/dim]\n\n"
            f"[yellow]브라우저 내 오버레이에서 네트워크 요청을 확인하세요![/yellow]\n"
            f"[dim]• 오버레이 드래그로 위치 이동 가능[/dim]\n"
            f"[dim]• 요청 클릭 시 상세 정보 + cURL 복사[/dim]\n"
            f"[dim]• 브라우저를 닫으면 세션이 저장됩니다[/dim]"
        ),
        border_style="cyan",
    ))


def print_summary(session: CrawlSession) -> None:
    """세션 종료 시 요약 출력"""
    console.print()
    console.print(Panel(
        Text("📊 Session Summary", style="bold cyan"),
        border_style="cyan",
    ))

    # 세션 정보
    info_table = Table(show_header=False, box=None, padding=(0, 2))
    info_table.add_column("Key", style="bold")
    info_table.add_column("Value")

    info_table.add_row("URL", session.session_info.url)
    info_table.add_row("Duration", session.session_info.duration_formatted)
    info_table.add_row("Total Requests", str(len(session.requests)))
    info_table.add_row("API Calls", str(len([r for r in session.requests if r.is_api])))
    info_table.add_row("Unique Endpoints", str(len(session.endpoints_summary)))

    console.print(Panel(info_table, title=" Session Info ", border_style="green"))

    # 엔드포인트 요약
    if session.endpoints_summary:
        endpoint_table = Table(
            show_header=True,
            header_style="bold magenta",
            expand=True,
        )

        endpoint_table.add_column("#", width=4, justify="right")
        endpoint_table.add_column("METHOD", width=8)
        endpoint_table.add_column("ENDPOINT", ratio=3)
        endpoint_table.add_column("CALLS", width=8, justify="right")
        endpoint_table.add_column("AVG TIME", width=12, justify="right")
        endpoint_table.add_column("AVG SIZE", width=12, justify="right")

        for idx, summary in enumerate(session.endpoints_summary[:20], 1):
            method_style = {
                "GET": "green",
                "POST": "blue",
                "PUT": "yellow",
                "DELETE": "red",
                "PATCH": "magenta",
            }.get(summary.method, "white")

            endpoint_table.add_row(
                str(idx),
                f"[{method_style}]{summary.method}[/{method_style}]",
                summary.endpoint[:60] + "..." if len(summary.endpoint) > 60 else summary.endpoint,
                str(summary.call_count),
                f"{summary.avg_response_time_ms:.0f}ms",
                summary.avg_response_size_formatted,
            )

        console.print(Panel(
            endpoint_table,
            title=f" API Endpoints ({len(session.endpoints_summary)} found) ",
            border_style="yellow",
        ))


def print_log(request: NetworkRequest) -> None:
    """요청 로그 출력 (터미널)"""
    if not request.is_api:
        return

    method_colors = {
        "GET": "green",
        "POST": "blue",
        "PUT": "yellow",
        "DELETE": "red",
        "PATCH": "magenta",
    }
    method_color = method_colors.get(request.method, "white")

    status_color = "green" if request.response_status and request.response_status < 400 else "red"

    console.print(
        f"[dim]{request.timestamp.strftime('%H:%M:%S')}[/dim] "
        f"[{method_color}]{request.method:6}[/{method_color}] "
        f"[{status_color}]{request.response_status or '...':3}[/{status_color}] "
        f"[dim]{request.endpoint[:50]}[/dim]"
    )


class NetworkMonitor:
    """네트워크 모니터 메인 클래스"""

    def __init__(
        self,
        url: str,
        output_dir: str = "./output",
        filter_pattern: str | None = None,
    ):
        self.url = url
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

        self.browser_manager = BrowserManager(headless=False)
        self.session = CrawlSession(
            session_info=SessionInfo(url=url),
        )

        self.network_capture = NetworkCapture(
            on_request=self._on_request,
            filter_pattern=filter_pattern,
            enable_overlay=True,
        )

        self._shutdown_event: asyncio.Event | None = None

    def _on_request(self, request: NetworkRequest) -> None:
        """네트워크 요청 콜백"""
        self.session.add_request(request)
        print_log(request)

    def _save_session(self) -> str:
        """세션 저장"""
        self.session.finalize()
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"revu_session_{timestamp}.json"
        filepath = self.output_dir / filename

        export_data = self.session.to_export_dict()

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(export_data, f, ensure_ascii=False, indent=2)

        return str(filepath)

    async def _wait_for_shutdown(self) -> None:
        """브라우저 종료 또는 shutdown 이벤트 대기"""
        if self._shutdown_event is None:
            self._shutdown_event = asyncio.Event()

        # 브라우저 종료와 shutdown 이벤트 중 먼저 발생하는 것을 대기
        browser_close_task = asyncio.create_task(
            self.browser_manager.wait_for_close(),
            name="browser_close"
        )
        shutdown_task = asyncio.create_task(
            self._shutdown_event.wait(),
            name="shutdown"
        )

        _, pending = await asyncio.wait(
            [browser_close_task, shutdown_task],
            return_when=asyncio.FIRST_COMPLETED,
        )

        # 완료되지 않은 태스크 취소
        for task in pending:
            task.cancel()
            try:
                await task
            except asyncio.CancelledError:
                pass

    async def run(self) -> None:
        """메인 실행"""
        print_header(self.url)

        # Signal handler 설정
        self._shutdown_event = asyncio.Event()
        loop = asyncio.get_running_loop()

        # SIGINT, SIGTERM 핸들러 등록
        for sig in (signal.SIGINT, signal.SIGTERM):
            loop.add_signal_handler(sig, self._shutdown_event.set)

        try:
            # 브라우저 시작
            console.print("[dim]Starting browser...[/dim]")
            page = await self.browser_manager.start()

            # 네트워크 캡처 연결
            await self.network_capture.attach(page)

            # URL로 이동
            console.print(f"[dim]Navigating to {self.url}...[/dim]")
            await self.browser_manager.goto(self.url)

            # 페이지 로드 후 오버레이 초기화
            try:
                await page.wait_for_load_state("domcontentloaded", timeout=5000)
            except Exception:
                pass  # 타임아웃 무시

            await asyncio.sleep(0.5)  # 추가 안전 대기
            await self.network_capture.init_overlay()

            console.print("[green]✓ Browser ready! Overlay is active.[/green]")
            console.print("[dim]─" * 50 + "[/dim]")
            console.print("[dim]API requests will be logged below:[/dim]\n")

            # 브라우저 종료 또는 Ctrl+C 대기
            await self._wait_for_shutdown()

        except asyncio.CancelledError:
            console.print("\n[yellow]Cancelled.[/yellow]")
        except Exception as e:
            console.print(f"\n[red]Error: {e}[/red]")
        finally:
            # Signal handler 제거
            for sig in (signal.SIGINT, signal.SIGTERM):
                loop.remove_signal_handler(sig)

            console.print("[dim]Closing browser...[/dim]")
            await self.browser_manager.close()

            # 세션 저장 및 요약 출력
            if self.session.requests:
                filepath = self._save_session()
                print_summary(self.session)
                console.print(Panel(
                    Text(f"📁 Saved to: {filepath}", style="green"),
                    border_style="green",
                ))
            else:
                console.print("\n[yellow]No requests captured.[/yellow]")


@click.command()
@click.option(
    "--url", "-u",
    default="https://www.revu.net/",
    help="URL to monitor",
)
@click.option(
    "--output", "-o",
    default="./output",
    help="Output directory for session files",
)
@click.option(
    "--filter", "-f",
    default=None,
    help="Filter pattern for URLs (e.g., '/api/')",
)
def main(url: str, output: str, filter: str | None):
    """
    Revu Network Monitor - Interactive Browser Network Capture Tool

    브라우저를 직접 조작하면서 실시간으로 네트워크 API 요청을 모니터링합니다.
    브라우저 내 오버레이 UI에서 요청을 확인할 수 있습니다.
    """
    monitor = NetworkMonitor(url=url, output_dir=output, filter_pattern=filter)
    try:
        asyncio.run(monitor.run())
    except (KeyboardInterrupt, SystemExit, asyncio.CancelledError):
        pass  # graceful shutdown already handled
    finally:
        console.print("[green]Bye![/green]")
        sys.exit(0)


if __name__ == "__main__":
    main()
