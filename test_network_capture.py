"""NetworkCapture 테스트 - attach 후 핸들러 교체"""
import asyncio
import sys
import traceback
sys.path.insert(0, "dependency/tagby_playwright")
sys.path.insert(0, "domain")

from playwright.async_api import async_playwright
from tagby_playwright.network import NetworkCapture


async def main():
    print("Testing NetworkCapture with direct handler replacement...")
    
    # 디버깅을 위해 콜백 추가
    def on_capture(req):
        print(f"[CAPTURED] {req.method} {req.url[:60]}...")
    
    capture = NetworkCapture(on_request=on_capture, enable_overlay=False)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        
        # 직접 이벤트 핸들러 등록 (attach 대신)
        capture._page = page
        
        req_count = 0
        resp_count = 0
        
        async def debug_request_handler(request):
            nonlocal req_count
            req_count += 1
            try:
                await capture._handle_request_async(request)
                # print(f"[REQ OK] {request.url[:50]}")
            except Exception as e:
                print(f"[REQ ERR] {e}")
                traceback.print_exc()
        
        async def debug_response_handler(response):
            nonlocal resp_count
            resp_count += 1
            try:
                await capture._handle_response_async(response)
                # print(f"[RESP OK] {response.url[:50]}")
            except Exception as e:
                print(f"[RESP ERR] {e}")
                traceback.print_exc()
        
        page.on("request", lambda req: asyncio.create_task(debug_request_handler(req)))
        page.on("response", lambda resp: asyncio.create_task(debug_response_handler(resp)))
        
        print("Navigating to revu.net...")
        await page.goto("https://www.revu.net/", wait_until="networkidle")
        
        print("Waiting...")
        await asyncio.sleep(3)
        
        # 결과 출력
        print(f"\n{'='*60}")
        print(f"Request handler called: {req_count}")
        print(f"Response handler called: {resp_count}")
        print(f"Total captured: {len(capture.requests)}")
        print(f"API requests: {len(capture.get_api_requests())}")
        print(f"Pending requests: {len(capture._pending_requests)}")
        print(f"{'='*60}\n")
        
        # XHR/Fetch 요청 출력
        xhr_requests = [r for r in capture.requests if r.resource_type in ("xhr", "fetch")]
        print(f"XHR/Fetch requests: {len(xhr_requests)}")
        for req in xhr_requests[:10]:
            status = req.response_status or "pending"
            print(f"  [{status}] {req.method:6} {req.url[:80]}")
        
        # API 요청 출력
        print(f"\nAPI requests (is_api=True):")
        for req in capture.get_api_requests()[:10]:
            status = req.response_status or "pending"
            print(f"  [{status}] {req.method:6} {req.url[:80]}")
        
        await browser.close()
    
    print("\nTest complete!")


if __name__ == "__main__":
    asyncio.run(main())
