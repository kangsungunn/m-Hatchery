# Static Web Crawling Strategy - BeautifulSoup4

## 📋 프로젝트 개요
Bugs Music 실시간 차트에서 음악 정보(곡명, 아티스트, 앨범)를 추출하여 JSON 형태로 출력하는 정적 크롤링 시스템

---

## 🎯 크롤링 목표

### 대상 URL
```
https://music.bugs.co.kr/chart/track/realtime/total?wl_ref=M_contents_03_01
```

### 추출 데이터
- `title` (곡명)
- `artist` (아티스트명)
- `album` (앨범명)

### 출력 형식
```json
[
  {
    "rank": 1,
    "title": "노래 제목",
    "artist": "가수 이름",
    "album": "앨범 이름"
  }
]
```

---

## 🔧 기술 스택

| 기술 | 역할 | 선택 이유 |
|-----|------|----------|
| `requests` | HTTP 요청 | 간단하고 안정적인 HTTP 클라이언트 |
| `BeautifulSoup4` | HTML 파싱 | 직관적인 API, 강력한 파싱 능력 |
| `lxml` | 파서 엔진 | 빠른 처리 속도 (C 기반) |
| `json` | 데이터 직렬화 | 표준 라이브러리, 한글 지원 |

---

## 📝 구현 전략 (7단계)

### 1단계: HTML 구조 분석

#### 방법
1. **브라우저 개발자 도구 (F12)** 열기
2. **Elements 탭**에서 차트 영역 검사
3. **Network 탭**에서 페이지 로딩 방식 확인

#### 확인 사항
- [ ] `<tbody>` 태그 존재 여부
- [ ] 각 곡이 `<tr>` 태그로 구성되는지
- [ ] `title`, `artist`, `album` 클래스의 정확한 위치
- [ ] JavaScript 동적 렌더링 여부 (Ctrl+U로 소스 보기)

#### 예상 HTML 구조
```html
<table>
  <tbody>
    <tr>
      <td>
        <p class="title">곡 제목</p>
        <p class="artist">아티스트</p>
        <a class="album">앨범명</a>
      </td>
    </tr>
  </tbody>
</table>
```

---

### 2단계: 정적 vs 동적 크롤링 판단

#### 정적 크롤링 (BeautifulSoup) 사용 조건 ✅
- HTML 소스 보기(Ctrl+U)에서 데이터가 보이는 경우
- JavaScript 비활성화 후에도 데이터가 표시되는 경우
- 첫 HTML 응답에 모든 데이터가 포함된 경우

#### 동적 크롤링 (Selenium/Playwright) 필요 조건 ❌
- HTML 소스에 데이터가 없고 JavaScript로 로딩
- AJAX/API 호출로 데이터를 가져오는 경우
- 무한 스크롤, 버튼 클릭 등 인터랙션 필요

---

### 3단계: HTTP 요청 전략

#### 코드 구조
```python
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) ...'
}
response = requests.get(url, headers=headers, timeout=10)
response.raise_for_status()
```

#### 핵심 포인트

| 항목 | 설정값 | 이유 |
|-----|-------|------|
| `User-Agent` | 최신 브라우저 문자열 | 봇 차단 방지 |
| `timeout` | 10초 | 네트워크 문제 시 무한 대기 방지 |
| `raise_for_status()` | 호출 | HTTP 오류 시 예외 발생 |

#### 검증 방법
```python
print(f"상태 코드: {response.status_code}")  # 200이면 성공
print(response.text[:500])  # HTML 일부 확인
```

---

### 4단계: HTML 파싱 전략

#### 파서 선택
```python
soup = BeautifulSoup(response.text, 'lxml')
```

#### 파서 비교

| 파서 | 속도 | 관대성 | 의존성 | 권장 사용 |
|-----|------|--------|--------|----------|
| `lxml` | ⚡⚡⚡ | 보통 | 필요 | ✅ 일반적 사용 |
| `html.parser` | ⚡⚡ | 보통 | 없음 | 간단한 HTML |
| `html5lib` | ⚡ | 높음 | 필요 | 깨진 HTML |

#### 검증 방법
```python
print(type(soup))  # <class 'bs4.BeautifulSoup'>
```

---

### 5단계: 데이터 추출 전략

#### 5.1 컨테이너 찾기
```python
tbody = soup.find('tbody')
if not tbody:
    print("Error: tbody 요소를 찾을 수 없습니다.")
    return []
```

**핵심**: 데이터 영역을 정확히 특정

---

#### 5.2 행(Row) 추출
```python
rows = tbody.find_all('tr')
print(f"총 {len(rows)}개의 행 발견")
```

**결과**: 각 곡 정보가 담긴 행들의 리스트

---

#### 5.3 각 행에서 데이터 추출

##### BeautifulSoup 탐색 메서드

| 메서드 | 사용법 | 반환 | 용도 |
|--------|--------|------|------|
| `find()` | `row.find('p', class_='title')` | 첫 번째 요소 | 단일 요소 |
| `find_all()` | `tbody.find_all('tr')` | 모든 요소 리스트 | 여러 요소 |
| `select()` | `row.select('.title')` | CSS 선택자 | 복잡한 선택 |

##### 추출 코드
```python
title = row.find('p', class_='title').get_text(strip=True)
artist = row.find('p', class_='artist').get_text(strip=True)
album = row.find('a', class_='album').get_text(strip=True)
```

##### 안전한 추출 (None 체크)
```python
title_elem = row.find('p', class_='title')
title = title_elem.get_text(strip=True) if title_elem else "N/A"
```

---

#### 5.4 텍스트 정제

| 메서드 | 설명 | 예시 |
|--------|------|------|
| `get_text()` | HTML 태그 제거 | `<p>Hello</p>` → `"Hello"` |
| `strip=True` | 앞뒤 공백 제거 | `"  Hello  "` → `"Hello"` |

---

### 6단계: 데이터 구조화 전략

#### 데이터 저장
```python
chart_data = []
for idx, row in enumerate(rows, 1):
    chart_data.append({
        "rank": idx,
        "title": title,
        "artist": artist,
        "album": album
    })
```

#### 데이터 구조
- **리스트**: 여러 곡 저장
- **딕셔너리**: 각 곡의 정보
- **일관된 키**: 예측 가능한 구조

---

### 7단계: JSON 출력 전략

#### 출력 코드
```python
json.dumps(chart_data, ensure_ascii=False, indent=2)
```

#### 파라미터 설명

| 파라미터 | 값 | 효과 |
|---------|---|------|
| `ensure_ascii` | `False` | 한글 정상 표시 (유니코드 이스케이프 안함) |
| `indent` | `2` | 들여쓰기로 가독성 향상 |

#### 출력 예시
```json
[
  {
    "rank": 1,
    "title": "Supernova",
    "artist": "aespa",
    "album": "Armageddon"
  }
]
```

---

## ⚠️ 예외 처리 전략

### 예상 오류 시나리오 및 대응

| 오류 유형 | 원인 | 예외 처리 | 대응 방법 |
|----------|------|-----------|----------|
| 네트워크 오류 | 인터넷 끊김 | `requests.RequestException` | 에러 메시지 출력 |
| 타임아웃 | 서버 응답 지연 | `requests.Timeout` | 10초 timeout 설정 |
| HTML 구조 변경 | 웹사이트 리뉴얼 | `None` 체크 | 기본값 "N/A" |
| 봇 차단 | User-Agent 미설정 | HTTP 403/429 | 적절한 헤더 설정 |
| 파싱 오류 | 잘못된 HTML | `try-except` | 해당 행 스킵 |

### 예외 처리 코드 구조
```python
try:
    # 메인 로직
    response = requests.get(url, headers=headers, timeout=10)
    response.raise_for_status()
    # ...
except requests.Timeout:
    print("타임아웃 오류")
    return []
except requests.RequestException as e:
    print(f"HTTP 요청 오류: {e}")
    return []
except Exception as e:
    print(f"크롤링 오류: {e}")
    return []
```

---

## 🔍 검증 전략

### 단계별 검증 체크리스트

#### 1. HTTP 요청 검증
```python
✓ print(response.status_code)  # 200 확인
✓ print(response.text[:500])   # HTML 일부 확인
```

#### 2. 파싱 검증
```python
✓ print(type(soup))  # BeautifulSoup 객체 확인
✓ print(tbody)       # tbody 요소 존재 확인
```

#### 3. 데이터 추출 검증
```python
✓ print(len(rows))           # 행 개수 확인
✓ print(chart_data[0])       # 첫 번째 데이터 확인
```

#### 4. 전체 프로세스 검증
```python
✓ print(json.dumps(chart_data[:3], ensure_ascii=False, indent=2))
✓ print(f"총 {len(chart_data)}곡 수집")
```

---

## 🚀 실행 방법

### 로컬 환경에서 실행

```bash
# 1. 디렉토리 이동
cd services/crawler_service

# 2. 패키지 설치
pip install -r requirements.txt

# 3. 스크립트 실행
python app/bs_demo/bugsmusic.py
```

### Docker 환경에서 실행

```bash
# 1. Docker Compose로 컨테이너 빌드 및 실행
docker compose up -d crawler_service

# 2. 컨테이너 접속
docker exec -it crawler-service bash

# 3. 스크립트 실행
python app/bs_demo/bugsmusic.py

# 또는 한 줄로 실행
docker exec -it crawler-service python app/bs_demo/bugsmusic.py
```

---

## 📊 성능 및 선택 기준

### 정적 크롤링 (BeautifulSoup) 장점
✅ 빠른 처리 속도 (브라우저 불필요)  
✅ 낮은 리소스 사용  
✅ 간단한 코드 구조  
✅ 안정적인 동작  

### 정적 크롤링 한계
❌ JavaScript 렌더링 페이지 불가  
❌ 사용자 인터랙션 불가  
❌ AJAX 동적 로딩 불가  

### 동적 크롤링 필요 시
- **Selenium**: 실제 브라우저 제어, 안정적
- **Playwright**: 빠른 속도, 현대적인 API
- **API 직접 호출**: 가장 빠르고 효율적 (가능한 경우)

---

## 🔄 확장 가능성

### 1. FastAPI 엔드포인트로 변환
```python
from fastapi import APIRouter

crawler_router = APIRouter(prefix="/crawler", tags=["crawler"])

@crawler_router.get("/bugs-chart")
async def get_bugs_chart():
    chart_data = crawl_bugs_chart()
    return {
        "success": True,
        "count": len(chart_data),
        "data": chart_data
    }
```

### 2. 데이터베이스 저장
- PostgreSQL: 관계형 데이터 저장
- MongoDB: JSON 직접 저장
- Redis: 캐싱으로 성능 향상

### 3. 스케줄링
```python
from apscheduler.schedulers.asyncio import AsyncIOScheduler

scheduler = AsyncIOScheduler()
scheduler.add_job(crawl_bugs_chart, 'interval', hours=1)
```

### 4. 페이지네이션
- 여러 페이지 순회
- 비동기 처리로 병렬 크롤링

---

## 🎓 학습 포인트

### BeautifulSoup 핵심 메서드

| 메서드 | 설명 | 예시 |
|--------|------|------|
| `find()` | 첫 번째 요소 찾기 | `soup.find('tbody')` |
| `find_all()` | 모든 요소 찾기 | `tbody.find_all('tr')` |
| `select()` | CSS 선택자 사용 | `soup.select('.title')` |
| `get_text()` | 텍스트 추출 | `elem.get_text(strip=True)` |

### CSS 선택자 문법

| 선택자 | 의미 | 예시 |
|--------|------|------|
| `.class` | 클래스 | `.title` |
| `#id` | ID | `#header` |
| `tag` | 태그 | `tbody` |
| `[attr]` | 속성 | `[href]` |
| `tag.class` | 태그+클래스 | `p.title` |

---

## ⚖️ 법적/윤리적 고려사항

### 필수 확인 사항
1. **robots.txt 확인**
   ```
   https://music.bugs.co.kr/robots.txt
   ```

2. **이용약관 준수**
   - 크롤링 금지 여부 확인
   - 데이터 사용 목적 명확히

3. **Rate Limiting**
   - 1초당 1요청 권장
   - 서버 부하 최소화

4. **데이터 사용 범위**
   - 개인 학습용에 한정
   - 상업적 이용 금지

---

## 📁 파일 구조

```
services/crawler_service/
├── app/
│   ├── bs_demo/
│   │   └── bugsmusic.py          # ← 크롤링 스크립트
│   └── main.py                    # FastAPI 메인
├── requirements.txt               # 의존성 패키지
└── Dockerfile                     # Docker 설정
```

---

## 🐛 트러블슈팅

### 문제 1: "tbody 요소를 찾을 수 없습니다"
**원인**: HTML 구조가 예상과 다름  
**해결**: 브라우저 개발자 도구로 실제 구조 재확인

### 문제 2: 한글이 깨져서 출력됨
**원인**: `ensure_ascii=True` 기본값  
**해결**: `json.dumps(..., ensure_ascii=False)`

### 문제 3: 타임아웃 오류
**원인**: 네트워크 느림 또는 서버 응답 지연  
**해결**: `timeout` 값 증가 (예: 20초)

### 문제 4: 403 Forbidden 오류
**원인**: 봇으로 인식되어 차단  
**해결**: User-Agent 헤더 업데이트

---

## 📚 참고 자료

- **BeautifulSoup 공식 문서**: https://www.crummy.com/software/BeautifulSoup/bs4/doc/
- **Requests 공식 문서**: https://docs.python-requests.org/
- **Python JSON 모듈**: https://docs.python.org/3/library/json.html

---

**작성일**: 2025-11-27  
**버전**: 1.0.0  
**작성자**: AI Assistant  
**프로젝트**: ai.hatchery.kr - Crawler Service

