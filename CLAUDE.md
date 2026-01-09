# Revu Crawler - Project Rules

## Project Overview
Interactive Network Monitor - 브라우저를 직접 조작하면서 실시간으로 네트워크 API 요청을 모니터링하는 도구

## Architecture
- **domain/**: 비즈니스 로직 및 스키마 (Pydantic 모델)
- **dependency/**: 외부 라이브러리 래퍼 (Playwright)
- **application/**: 실행 가능한 애플리케이션 (CLI/TUI)

## Usage
```bash
# 가상환경 생성 및 활성화
cd revu-crawler
uv venv
source .venv/bin/activate

# 의존성 설치
uv pip install -e ./domain
uv pip install -e ./dependency/tagby_playwright
uv pip install -e ./application/crawler

# Playwright 브라우저 설치
playwright install chromium

# 실행
python -m src.main --url "https://www.revu.net/"
```

## Key Features
- Real-time network request monitoring
- Rich TUI with table/panel display
- cURL command generation
- Session export to JSON
- API endpoint summary on exit
