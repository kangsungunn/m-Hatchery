# Gateway 서비스 아키텍처 학습 가이드

## 📋 목차
1. [프로젝트 개요](#프로젝트-개요)
2. [단계별 구현 과정](#단계별-구현-과정)
3. [핵심 기술 및 패턴](#핵심-기술-및-패턴)
4. [최종 코드 구조](#최종-코드-구조)
5. [Docker 설정](#docker-설정)
6. [실행 방법](#실행-방법)

---

## 프로젝트 개요

### 목표
- FastAPI를 사용한 Gateway 서비스 구축
- 포트 9000번에서 "안녕하세요 주인님" 메시지 출력
- Swagger UI를 통한 API 문서화
- CORS 설정
- 서브라우터를 통한 마이크로서비스 연결

### 프로젝트 구조
```
ai.hatchery.kr/
├── gateway/
│   ├── app/
│   │   └── main.py          # Gateway 메인 애플리케이션
│   ├── Dockerfile
│   └── requirements.txt
├── services/
│   └── crawler_service/
│       ├── app/
│       │   └── main.py      # Crawler 서비스
│       ├── Dockerfile
│       └── requirements.txt
├── Dockerfile               # Gateway용 Dockerfile
├── docker-compose.yaml
└── requirements.txt
```

---

## 단계별 구현 과정

### 1단계: 기본 Gateway 서비스 생성

**목표**: 포트 9000번에서 간단한 메시지 출력

**구현 내용**:
- FastAPI 앱 생성
- 루트 경로(`/`)에서 "안녕하세요 주인님" 반환
- uvicorn으로 서버 실행

**핵심 코드**:
```python
from fastapi import FastAPI
import uvicorn

app = FastAPI()

@app.get("/")
async def root():
    return {"message": "안녕하세요 주인님"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=9000)
```

---

### 2단계: Docker 설정

**목표**: `docker-compose up`으로 서비스 실행

**구현 내용**:
- Dockerfile 작성
- docker-compose.yaml 설정
- requirements.txt 생성

**Dockerfile 구조**:
```dockerfile
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN pip install --no-cache-dir fastapi uvicorn

COPY gateway ./gateway
COPY services ./services

CMD ["uvicorn", "gateway.app.main:app", "--host", "0.0.0.0", "--port", "9000"]
```

**중요 포인트**:
- `COPY services ./services`: Gateway에서 다른 서비스의 라우터를 import하기 위해 필요
- `PYTHONUNBUFFERED=1`: 로그가 실시간으로 출력되도록 설정

---

### 3단계: Swagger UI 설정

**목표**: API 문서 자동 생성 및 테스트 가능한 UI 제공

**구현 내용**:
- FastAPI는 기본적으로 `/docs` 경로에서 Swagger UI 제공
- 앱에 제목, 설명, 버전 정보 추가 (선택사항)

**접근 경로**:
- Swagger UI: `http://localhost:9000/docs`
- ReDoc: `http://localhost:9000/redoc`

---

### 4단계: CORS 설정

**목표**: 다른 도메인에서 API 호출 가능하도록 설정

**구현 내용**:
- `CORSMiddleware` 추가
- 모든 origin, method, header 허용 (개발 환경)

**코드**:
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 프로덕션에서는 특정 origin만 허용
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

### 5단계: 메인 라우터 생성

**목표**: 코드 구조화 및 확장성 향상

**구현 내용**:
- `APIRouter`를 사용한 라우터 분리
- 메인 라우터 생성 및 앱에 등록

**코드**:
```python
from fastapi import FastAPI, APIRouter

app = FastAPI()

# 메인 라우터 생성
main_router = APIRouter()

@main_router.get("/")
async def read_root():
    return {"message": "안녕하세요 ...... 주인님"}

# 라우터를 앱에 포함
app.include_router(main_router)
```

---

### 6단계: 서브라우터 생성 및 연결

**목표**: Crawler 서비스를 Gateway에 연결

**구현 과정**:

#### 6-1. Crawler 서비스에 서브라우터 생성

**파일**: `services/crawler_service/app/main.py`

**코드 구조**:
```python
from fastapi import FastAPI, APIRouter
import uvicorn

# 서브라우터 생성 (라우터를 먼저 정의)
crawler_router = APIRouter(prefix="/crawler", tags=["crawler"])

@crawler_router.get("/")
async def crawler_root():
    return {"message": "Crawler Service", "status": "running"}

# 앱 생성 (라우터 정의 후)
app = FastAPI(
    title="Crawler Service API",
    description="Crawler 서비스 API 문서",
    version="1.0.0"
)

# 서브라우터를 앱에 포함
app.include_router(crawler_router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=9001)
```

**중요 포인트**:
- 라우터를 앱 생성 전에 정의
- `prefix="/crawler"`로 경로 prefix 설정
- `tags=["crawler"]`로 Swagger에서 그룹화

#### 6-2. Gateway에서 서브라우터 동적 import

**핵심 기술**: `importlib.util`을 사용한 동적 import

**왜 이 방식을 사용하는가?**
- `sys.path.append()` 방식의 문제점:
  - 전역 상태(`sys.path`)를 수정하여 다른 모듈에 영향
  - 모듈 이름 충돌 가능성
  - 동적 import에 부적합
- `importlib.util` 방식의 장점:
  - 전역 상태 변경 없이 안전한 import
  - 명시적이고 제어 가능
  - 모듈 이름 충돌 방지

**코드**:
```python
import sys
import importlib.util
from pathlib import Path

# 프로젝트 루트 경로 설정
project_root = Path(__file__).parent.parent.parent
crawler_main_path = project_root / "services" / "crawler_service" / "app" / "main.py"

# crawler-service의 라우터 동적 import
spec = importlib.util.spec_from_file_location("crawler_main", crawler_main_path)
crawler_main = importlib.util.module_from_spec(spec)
sys.modules["crawler_main"] = crawler_main
spec.loader.exec_module(crawler_main)
crawler_router = crawler_main.crawler_router

# 서브라우터를 앱에 연결
app.include_router(crawler_router)
```

**단계별 설명**:
1. `spec_from_file_location()`: 파일 경로로부터 모듈 spec 생성
2. `module_from_spec()`: spec으로부터 모듈 객체 생성
3. `sys.modules`에 등록: 모듈 충돌 방지
4. `exec_module()`: 모듈 실행
5. 라우터 추출: `crawler_main.crawler_router`

---

## 핵심 기술 및 패턴

### 1. 코드 구조 순서 (Best Practice)

**권장 순서**:
1. Import 문 (FastAPI 관련 → uvicorn)
2. 라우터 정의
3. 엔드포인트 함수 정의
4. 앱 생성
5. 미들웨어 설정
6. 라우터 등록
7. 실행 코드

**예시**:
```python
from fastapi import FastAPI, APIRouter
import uvicorn

# 1. 라우터 정의
main_router = APIRouter()

# 2. 엔드포인트 정의
@main_router.get("/")
async def read_root():
    return {"message": "Hello"}

# 3. 앱 생성
app = FastAPI()

# 4. 미들웨어 설정
app.add_middleware(...)

# 5. 라우터 등록
app.include_router(main_router)
```

### 2. 네이밍 컨벤션

- **라우터**: `{service}_router` (예: `crawler_router`, `main_router`)
- **함수명**: `{service}_root()` (예: `crawler_root()`, `read_root()`)
- **prefix**: `/crawler`, `/kakaomap` 등 서비스명 사용
- **tags**: Swagger에서 그룹화를 위한 태그 설정

### 3. 경로 설정 주의사항

- 실제 폴더명 확인: `crawler_service` (언더스코어) vs `crawler-service` (하이픈)
- `Path(__file__).parent.parent.parent`: 프로젝트 루트 경로 설정
- 상대 경로보다 절대 경로 사용 권장

---

## 최종 코드 구조

### Gateway 메인 파일 (`gateway/app/main.py`)

```python
import uvicorn
import sys
import importlib.util
from pathlib import Path
from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware

# 프로젝트 루트 경로 설정
project_root = Path(__file__).parent.parent.parent
crawler_main_path = project_root / "services" / "crawler_service" / "app" / "main.py"

# crawler-service의 라우터 동적 import
spec = importlib.util.spec_from_file_location("crawler_main", crawler_main_path)
crawler_main = importlib.util.module_from_spec(spec)
sys.modules["crawler_main"] = crawler_main
spec.loader.exec_module(crawler_main)
crawler_router = crawler_main.crawler_router

app = FastAPI()

# CORS 설정
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 프로덕션에서는 특정 origin만 허용하도록 변경
    allow_credentials=True,
    allow_methods=["*"],  # 모든 HTTP 메서드 허용
    allow_headers=["*"],  # 모든 헤더 허용
)

# 메인 라우터 생성
main_router = APIRouter()

@main_router.get("/")
async def read_root():
    return {"message": "안녕하세요 ...... 주인님"}

# 라우터를 앱에 포함
app.include_router(main_router)

# crawler-service 서브라우터 연결
app.include_router(crawler_router)

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=9000, reload=True)
```

### Crawler 서비스 파일 (`services/crawler_service/app/main.py`)

```python
from fastapi import FastAPI, APIRouter

import uvicorn

# 서브라우터 생성
crawler_router = APIRouter(prefix="/crawler", tags=["crawler"])

@crawler_router.get("/")
async def crawler_root():
    return {"message": "Crawler Service", "status": "running"}

app = FastAPI(
    title="Crawler Service API",
    description="Crawler 서비스 API 문서",
    version="1.0.0"
)

# 서브라우터를 앱에 포함
app.include_router(crawler_router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=9001)
```

---

## Docker 설정

### Gateway Dockerfile (`Dockerfile`)

```dockerfile
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN pip install --no-cache-dir fastapi uvicorn

# Gateway 파일 복사
COPY gateway ./gateway

# 다른 서비스 파일도 복사 (동적 import를 위해 필요)
COPY services ./services

CMD ["uvicorn", "gateway.app.main:app", "--host", "0.0.0.0", "--port", "9000"]
```

**중요 포인트**:
- `COPY services ./services`: Gateway에서 다른 서비스의 라우터를 import하기 위해 반드시 필요
- `PYTHONUNBUFFERED=1`: 로그 실시간 출력

### Crawler 서비스 Dockerfile (`services/crawler_service/Dockerfile`)

```dockerfile
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN pip install --no-cache-dir fastapi uvicorn

COPY app ./app

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "9001"]
```

### Docker Compose 설정 (`docker-compose.yaml`)

```yaml
version: '3.8'

services:
  gateway:
    build: .
    container_name: gateway-service
    ports:
      - "9000:9000"
    restart: unless-stopped
    depends_on:
      - crawler_service

  crawler_service:
    build: ./services/crawler_service
    container_name: crawler-service
    ports:
      - "9001:9001"
    restart: unless-stopped
```

**설명**:
- `depends_on`: Gateway가 Crawler 서비스 시작 후 실행되도록 설정
- 각 서비스는 독립적인 포트 사용

---

## 실행 방법

### 1. Docker Compose로 실행

```bash
# 빌드 및 실행
docker-compose up --build

# 백그라운드 실행
docker-compose up -d --build

# 로그 확인
docker-compose logs -f

# 중지
docker-compose down
```

### 2. 로컬에서 직접 실행

```bash
# 패키지 설치
pip install fastapi uvicorn

# Gateway 실행
cd gateway/app
python main.py

# Crawler 서비스 실행 (별도 터미널)
cd services/crawler_service/app
python main.py
```

### 3. 접속 확인

- **Gateway 메인**: `http://localhost:9000/`
- **Crawler 서비스 (Gateway 경유)**: `http://localhost:9000/crawler/`
- **Crawler 서비스 (직접 접속)**: `http://localhost:9001/crawler/`
- **Swagger UI**: `http://localhost:9000/docs`

---

## 학습 포인트 정리

### ✅ 권장 사항

1. **동적 import**: `importlib.util` 사용
2. **코드 구조**: 라우터 정의 → 앱 생성 → 라우터 등록 순서
3. **네이밍**: 일관된 네이밍 컨벤션 유지
4. **Docker**: 필요한 모든 파일 복사 확인
5. **경로**: 실제 폴더명과 코드의 경로 일치 확인

### ❌ 피해야 할 사항

1. `sys.path.append()` 사용 (전역 상태 변경)
2. 라우터를 별도 파일로 분리하지 않고 main.py에 통합
3. Dockerfile에서 필요한 폴더 복사 누락
4. 경로명 오타 (하이픈 vs 언더스코어)

---

## 문제 해결 체크리스트

### 문제: `/crawler` 경로에서 404 에러

**확인 사항**:
1. ✅ 경로명 확인: `crawler_service` (언더스코어) vs `crawler-service` (하이픈)
2. ✅ Dockerfile에 `COPY services ./services` 포함 여부
3. ✅ `crawler_router`가 올바르게 export되는지 확인
4. ✅ `app.include_router(crawler_router)` 호출 여부

### 문제: 모듈을 찾을 수 없음

**확인 사항**:
1. ✅ `project_root` 경로가 올바른지 확인
2. ✅ `crawler_main_path`가 실제 파일 경로와 일치하는지 확인
3. ✅ Docker 컨테이너 내부에서 파일이 복사되었는지 확인

### ⚠️ 문제: ModuleNotFoundError (동적 import 의존성 문제)

**문제 원인**:
- Gateway 컨테이너에서 `crawler_service`의 코드를 동적으로 import할 때
- `crawler_service`의 파일들이 import되면서 그 파일에서 사용하는 패키지들도 import됨
- 하지만 Gateway 컨테이너에는 해당 패키지들이 설치되어 있지 않아서 `ModuleNotFoundError` 발생

**발생 예시**:
```
ModuleNotFoundError: No module named 'requests'
ModuleNotFoundError: No module named 'selenium'
```

**해결 방법**:
1. ✅ **`gateway/requirements.txt`에 `crawler_service`에서 사용하는 모든 패키지 추가**
   - `crawler_service/requirements.txt`를 확인하여 필요한 패키지 파악
   - Gateway 컨테이너에도 동일한 패키지 설치 필요
   
2. ✅ **Lazy Import 사용** (현재 구현됨)
   - `crawler_service/app/main.py`에서 lazy import 래퍼 함수 사용
   - 함수 호출 시에만 실제 크롤링 모듈 import
   - 하지만 모듈 파일 자체가 import될 때는 여전히 의존성 필요

**예방 전략**:
- ✅ **새로운 크롤링 모듈 추가 시**: `crawler_service/requirements.txt`에 패키지 추가 → `gateway/requirements.txt`에도 동일하게 추가
- ✅ **패키지 추가 체크리스트**:
  1. `crawler_service/requirements.txt`에 패키지 추가
  2. `gateway/requirements.txt`에도 동일한 패키지 추가
  3. Gateway 컨테이너 재빌드: `docker compose up -d --build gateway`

**현재 Gateway requirements.txt에 포함된 패키지**:
```
requests==2.31.0          # bugsmusic.py에서 사용
beautifulsoup4==4.12.2    # bugsmusic.py에서 사용
lxml==5.1.0               # bugsmusic.py에서 사용
selenium>=4.15.2          # danawa.py에서 사용
```

**주의사항**:
- `crawler_service`에 새로운 크롤링 라이브러리 추가 시 반드시 `gateway/requirements.txt`에도 추가해야 함
- 예: `playwright`, `scrapy`, `pandas` 등 추가 시 Gateway에도 동일하게 추가 필요

---

## 다음 단계

1. 추가 서비스 연결 (kakaomap_service 등)
2. 환경 변수 관리
3. 로깅 설정
4. 에러 핸들링
5. 인증/인가 미들웨어 추가

---

## 참고 자료

- [FastAPI 공식 문서](https://fastapi.tiangolo.com/)
- [Python importlib 문서](https://docs.python.org/3/library/importlib.html)
- [Docker Compose 문서](https://docs.docker.com/compose/)

---

**작성일**: 2024
**버전**: 1.0.0

