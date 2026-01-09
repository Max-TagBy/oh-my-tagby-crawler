# Revu Crawler

브라우저를 직접 조작하면서 실시간으로 네트워크 API 요청을 모니터링하는 익스텐션 스타일 도구

## Features

- **실시간 모니터링**: 브라우저에서 발생하는 모든 API 요청을 실시간으로 캡처
- **브라우저 오버레이 UI**: 브라우저 내에서 네트워크 요청을 실시간으로 확인
- **Inspector 모드**: 페이지 요소를 hover하면 해당 데이터를 제공하는 API를 자동으로 찾아줌
- **Rich TUI**: 테이블/패널 형태의 보기 좋은 터미널 UI
- **cURL 변환**: 각 요청을 cURL 명령어로 변환하여 복사 가능
- **세션 저장**: 모든 요청을 JSON 파일로 저장
- **Summary**: 종료 시 발견한 모든 API 엔드포인트 요약

## Installation

```bash
# 프로젝트 디렉토리 이동
cd revu-crawler

# 가상환경 생성
uv venv
source .venv/bin/activate

# 의존성 설치
uv pip install -e ./domain
uv pip install -e ./dependency/tagby_playwright
uv pip install -e ./application/crawler

# Playwright 브라우저 설치
playwright install chromium
```

## Usage

```bash
# 기본 실행
python -m src.main --url "https://www.revu.net/"

# 필터 적용 (특정 패턴만 캡처)
python -m src.main --url "https://www.revu.net/" --filter "/api/"

# 출력 디렉토리 지정
python -m src.main --url "https://www.revu.net/" -o ./my_output/
```

## Inspector Mode

브라우저 오버레이에서 🎯 Inspector 버튼을 클릭하면:
- 페이지의 모든 요소에 마우스를 hover할 수 있습니다
- 해당 요소의 데이터를 제공하는 API를 자동으로 찾아서 보여줍니다
- 매칭 스코어와 함께 상위 5개의 매칭 API를 표시합니다
- 클릭하면 해당 API의 상세 정보를 확인할 수 있습니다

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `↑/↓` | 요청 목록 탐색 |
| `Enter` | 선택한 요청 상세 보기 |
| `c` | cURL 명령어 복사 |
| `s` | 현재 세션 저장 |
| `f` | 필터 입력 |
| `q` | 종료 (Summary 표시) |

## Output Format

세션 종료 시 `output/` 디렉토리에 JSON 파일이 저장됩니다:

```json
{
  "session_info": {
    "url": "https://www.revu.net/",
    "started_at": "2026-01-08T12:30:00",
    "ended_at": "2026-01-08T12:45:30",
    "total_requests": 47
  },
  "endpoints_summary": [...],
  "requests": [...]
}
```

## Project Structure

```
revu-crawler/
├── application/crawler/    # CLI/TUI 애플리케이션
├── domain/                 # 스키마 및 비즈니스 로직
├── dependency/             # 외부 라이브러리 래퍼
└── output/                 # 크롤링 결과 저장
```
