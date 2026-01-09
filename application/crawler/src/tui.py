import json
from datetime import datetime

from rich.console import Console, Group
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.syntax import Syntax

from domain.schema.request import NetworkRequest
from domain.schema.session import CrawlSession, EndpointSummary


class NetworkMonitorTUI:
    """Rich 기반 TUI 컴포넌트"""

    def __init__(self, console: Console | None = None):
        self.console = console or Console()
        self.requests: list[NetworkRequest] = []
        self.selected_index: int = 0
        self.filter_text: str = ""
        self.is_running: bool = True

    def get_filtered_requests(self) -> list[NetworkRequest]:
        """필터링된 요청 목록 반환"""
        if not self.filter_text:
            return [r for r in self.requests if r.is_api]
        return [r for r in self.requests if r.is_api and r.matches_filter(self.filter_text)]

    def add_request(self, request: NetworkRequest) -> None:
        """요청 추가"""
        self.requests.append(request)

    def create_header(self, url: str) -> Panel:
        """헤더 패널 생성"""
        status = "[green]Running[/green]" if self.is_running else "[red]Stopped[/red]"
        header_text = Text()
        header_text.append("  Revu Network Monitor", style="bold cyan")
        header_text.append(f"  [{status}]")
        header_text.append(f"\n  URL: {url}", style="dim")

        filter_info = f"  Filter: {self.filter_text}" if self.filter_text else ""
        if filter_info:
            header_text.append(f"\n{filter_info}", style="yellow")

        return Panel(header_text, border_style="cyan")

    def create_requests_table(self) -> Panel:
        """요청 목록 테이블 생성"""
        table = Table(
            show_header=True,
            header_style="bold magenta",
            expand=True,
            box=None,
        )

        table.add_column("TIME", style="dim", width=10)
        table.add_column("", width=3)  # Status emoji
        table.add_column("METHOD", width=8)
        table.add_column("STATUS", width=8)
        table.add_column("ENDPOINT", ratio=3)
        table.add_column("SIZE", width=10, justify="right")
        table.add_column("TIME(ms)", width=10, justify="right")

        filtered_requests = self.get_filtered_requests()

        # 최근 20개만 표시
        display_requests = filtered_requests[-20:]
        start_idx = len(filtered_requests) - len(display_requests)

        for idx, req in enumerate(display_requests):
            actual_idx = start_idx + idx
            is_selected = actual_idx == self.selected_index

            # 스타일 설정
            row_style = "reverse" if is_selected else ""

            # 상태 코드 색상
            status_style = "green"
            if req.response_status:
                if req.response_status >= 400:
                    status_style = "red"
                elif req.response_status >= 300:
                    status_style = "yellow"

            # 메서드 색상
            method_style = {
                "GET": "green",
                "POST": "blue",
                "PUT": "yellow",
                "DELETE": "red",
                "PATCH": "magenta",
            }.get(req.method, "white")

            table.add_row(
                req.timestamp.strftime("%H:%M:%S"),
                req.status_emoji,
                f"[{method_style}]{req.method}[/{method_style}]",
                f"[{status_style}]{req.response_status or 'pending'}[/{status_style}]",
                req.endpoint[:50] + "..." if len(req.endpoint) > 50 else req.endpoint,
                req.response_size_formatted,
                f"{req.response_time_ms:.0f}" if req.response_time_ms else "-",
                style=row_style,
            )

        title = f" Live Requests ({len(filtered_requests)} API calls) "
        return Panel(table, title=title, border_style="green")

    def create_detail_panel(self) -> Panel:
        """선택된 요청 상세 정보 패널"""
        filtered_requests = self.get_filtered_requests()

        if not filtered_requests or self.selected_index >= len(filtered_requests):
            return Panel(
                Text("No request selected\n\nUse arrow keys to navigate", style="dim"),
                title=" Request Detail ",
                border_style="blue",
            )

        req = filtered_requests[self.selected_index]

        content = Text()

        # URL
        content.append("URL: ", style="bold")
        content.append(f"{req.url}\n\n", style="cyan")

        # Method & Status
        content.append("Method: ", style="bold")
        content.append(f"{req.method}  ", style="green")
        content.append("Status: ", style="bold")
        status_style = "green" if req.response_status and req.response_status < 400 else "red"
        content.append(f"{req.response_status}\n\n", style=status_style)

        # Response Time & Size
        content.append("Response Time: ", style="bold")
        content.append(f"{req.response_time_ms:.2f}ms  ", style="yellow")
        content.append("Size: ", style="bold")
        content.append(f"{req.response_size_formatted}\n\n", style="yellow")

        # Response Body (일부만)
        if req.response_body:
            content.append("Response Body:\n", style="bold")
            if isinstance(req.response_body, dict):
                body_str = json.dumps(req.response_body, indent=2, ensure_ascii=False)
                # 최대 15줄만 표시
                lines = body_str.split("\n")
                if len(lines) > 15:
                    body_str = "\n".join(lines[:15]) + "\n... (truncated)"
            else:
                body_str = str(req.response_body)[:500]

            content.append(body_str, style="dim")

        return Panel(content, title=" Request Detail ", border_style="blue")

    def create_commands_panel(self) -> Panel:
        """명령어 도움말 패널"""
        commands = Text()
        commands.append(" [↑/↓] ", style="bold yellow")
        commands.append("Navigate  ")
        commands.append("[Enter] ", style="bold yellow")
        commands.append("View Detail  ")
        commands.append("[c] ", style="bold yellow")
        commands.append("Copy cURL  ")
        commands.append("[f] ", style="bold yellow")
        commands.append("Filter  ")
        commands.append("[s] ", style="bold yellow")
        commands.append("Save  ")
        commands.append("[q] ", style="bold yellow")
        commands.append("Quit")

        return Panel(commands, border_style="dim")

    def create_layout(self, url: str) -> Layout:
        """전체 레이아웃 생성"""
        layout = Layout()

        layout.split_column(
            Layout(name="header", size=5),
            Layout(name="main"),
            Layout(name="commands", size=3),
        )

        layout["main"].split_row(
            Layout(name="requests", ratio=2),
            Layout(name="detail", ratio=1),
        )

        layout["header"].update(self.create_header(url))
        layout["requests"].update(self.create_requests_table())
        layout["detail"].update(self.create_detail_panel())
        layout["commands"].update(self.create_commands_panel())

        return layout

    def print_summary(self, session: CrawlSession) -> None:
        """세션 종료 시 요약 출력"""
        self.console.print()
        self.console.print(Panel(
            Text("  Session Summary", style="bold cyan"),
            border_style="cyan",
        ))

        # 세션 정보
        info_table = Table(show_header=False, box=None, padding=(0, 2))
        info_table.add_column("Key", style="bold")
        info_table.add_column("Value")

        info_table.add_row("URL", session.session_info.url)
        info_table.add_row("Duration", session.session_info.duration_formatted)
        info_table.add_row("Total API Requests", str(len([r for r in session.requests if r.is_api])))
        info_table.add_row("Unique Endpoints", str(len(session.endpoints_summary)))

        self.console.print(Panel(info_table, title=" Session Info ", border_style="green"))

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

            self.console.print(Panel(
                endpoint_table,
                title=f" API Endpoints ({len(session.endpoints_summary)} found) ",
                border_style="yellow",
            ))

    def print_curl(self, request: NetworkRequest) -> None:
        """cURL 명령어 출력"""
        curl_cmd = request.to_curl()
        self.console.print()
        self.console.print(Panel(
            Syntax(curl_cmd, "bash", theme="monokai", line_numbers=False),
            title=" cURL Command ",
            border_style="cyan",
        ))

    def print_saved(self, filepath: str) -> None:
        """저장 완료 메시지 출력"""
        self.console.print()
        self.console.print(Panel(
            Text(f"  Saved to: {filepath}", style="green"),
            border_style="green",
        ))
