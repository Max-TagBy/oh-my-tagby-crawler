import asyncio
from typing import Callable

from playwright.async_api import Browser, BrowserContext, Page, Playwright, async_playwright


class BrowserManager:
    """Playwright 브라우저 관리자"""

    def __init__(
        self,
        headless: bool = False,
        slow_mo: int = 0,
        viewport_width: int = 1280,
        viewport_height: int = 800,
    ):
        self.headless = headless
        self.slow_mo = slow_mo
        self.viewport_width = viewport_width
        self.viewport_height = viewport_height

        self._playwright: Playwright | None = None
        self._browser: Browser | None = None
        self._context: BrowserContext | None = None
        self._page: Page | None = None

    async def start(self) -> Page:
        """브라우저 시작"""
        self._playwright = await async_playwright().start()
        self._browser = await self._playwright.chromium.launch(
            headless=self.headless,
            slow_mo=self.slow_mo,
        )
        self._context = await self._browser.new_context(
            viewport={"width": self.viewport_width, "height": self.viewport_height},
            user_agent=(
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
        )
        self._page = await self._context.new_page()
        return self._page

    async def goto(self, url: str) -> None:
        """URL로 이동"""
        if self._page is None:
            raise RuntimeError("Browser not started. Call start() first.")
        await self._page.goto(url, wait_until="domcontentloaded")

    async def wait_for_close(self) -> None:
        """브라우저가 닫힐 때까지 대기"""
        if self._page is None:
            return

        try:
            # 페이지가 닫힐 때까지 대기
            await self._page.wait_for_event("close", timeout=0)
        except Exception:
            pass

    async def close(self) -> None:
        """브라우저 종료"""
        if self._context:
            await self._context.close()
        if self._browser:
            await self._browser.close()
        if self._playwright:
            await self._playwright.stop()

    @property
    def page(self) -> Page | None:
        return self._page

    @property
    def context(self) -> BrowserContext | None:
        return self._context

    async def __aenter__(self):
        await self.start()
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        await self.close()
