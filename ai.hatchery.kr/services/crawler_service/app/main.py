from fastapi import FastAPI, APIRouter
import sys
from pathlib import Path

import uvicorn

# import 경로 처리 (독립 실행 vs 동적 import 모두 지원)
# 현재 파일의 디렉토리를 sys.path에 추가하여 import 경로 문제 해결
current_dir = Path(__file__).parent
if str(current_dir) not in sys.path:
    sys.path.insert(0, str(current_dir))

# lazy import: 함수 호출 시에만 import하여 gateway 컨테이너에서의 의존성 문제 방지
def get_crawl_bugs_chart():
    """lazy import를 위한 래퍼 함수"""
    from bs_demo.bugsmusic import crawl_bugs_chart
    return crawl_bugs_chart

def get_crawl_danawa_price_compare():
    """lazy import를 위한 래퍼 함수"""
    from sel_demo.danawa import crawl_danawa_price_compare
    return crawl_danawa_price_compare

# 서브라우터 생성
crawler_router = APIRouter(prefix="/crawler", tags=["crawler"])

@crawler_router.get("/")
async def crawler_root():
    return {"message": "Crawler Service", "status": "running"}

@crawler_router.get("/bugsmusic")
async def get_bugs_chart():
    """
    Bugs Music 실시간 차트 크롤링
    
    Returns:
        dict: 크롤링 결과 (success, count, data)
    """
    crawl_bugs_chart = get_crawl_bugs_chart()
    chart_data = crawl_bugs_chart()
    
    if chart_data:
        return {
            "success": True,
            "count": len(chart_data),
            "data": chart_data
        }
    else:
        return {
            "success": False,
            "count": 0,
            "data": [],
            "message": "데이터를 수집하지 못했습니다."
        }

@crawler_router.get("/danawa")
async def get_danawa_price_compare():
    """
    다나와 가격비교 크롤링
    
    Returns:
        dict: 크롤링 결과 (success, count, data)
    """
    crawl_danawa = get_crawl_danawa_price_compare()
    titles = crawl_danawa()
    
    if titles:
        return {
            "success": True,
            "count": len(titles),
            "data": titles
        }
    else:
        return {
            "success": False,
            "count": 0,
            "data": [],
            "message": "데이터를 수집하지 못했습니다."
        }

app = FastAPI(
    title="Crawler Service API",
    description="Crawler 서비스 API 문서",
    version="1.0.0"
)

# 서브라우터를 앱에 포함
app.include_router(crawler_router)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=9001)

