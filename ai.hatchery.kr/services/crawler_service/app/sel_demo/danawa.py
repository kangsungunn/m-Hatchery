"""
다나와 가격비교 동적 크롤링
Selenium을 사용한 동적 HTML 크롤링
"""

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import json
import time


def crawl_danawa_price_compare():
    """
    다나와 가격비교 페이지에서 상품 정보 크롤링
    
    Returns:
        list: title 속성 리스트
    """
    
    url = "https://prod.danawa.com/list/?cate=13254702&15main_13_02="
    
    # Chrome 옵션 설정
    chrome_options = Options()
    chrome_options.add_argument('--headless=new')  # 새로운 headless 모드 (더 안정적)
    chrome_options.add_argument('--no-sandbox')  # Docker 환경에서 필수
    chrome_options.add_argument('--disable-dev-shm-usage')  # /dev/shm 크기 제한 해결
    chrome_options.add_argument('--disable-gpu')  # GPU 비활성화
    chrome_options.add_argument('--disable-software-rasterizer')  # 소프트웨어 래스터라이저 비활성화
    chrome_options.add_argument('--disable-extensions')  # 확장 프로그램 비활성화
    chrome_options.add_argument('--disable-blink-features=AutomationControlled')  # 자동화 감지 방지
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--remote-debugging-port=9222')  # 디버깅 포트 (안정성 향상)
    chrome_options.add_argument('user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    # --single-process 제거: 이 옵션이 불안정성을 일으킬 수 있음
    
    driver = None
    
    try:
        print("=" * 60)
        print("🛒 다나와 가격비교 크롤링 시작")
        print("=" * 60)
        print()
        
        # WebDriver 초기화
        print("1. WebDriver 초기화 중...")
        service = Service()
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # 타임아웃 설정 (페이지 로드 및 요소 찾기 대기 시간)
        driver.set_page_load_timeout(30)  # 페이지 로드 타임아웃 30초
        driver.implicitly_wait(10)  # 암시적 대기 10초
        
        print("   ✓ WebDriver 초기화 완료")
        
        # 페이지 로드
        print(f"2. 페이지 로드 중: {url}")
        try:
            driver.get(url)
            print("   ✓ 페이지 로드 완료")
        except Exception as e:
            print(f"   ✗ 페이지 로드 실패: {e}")
            raise
        
        # 페이지 로딩 대기
        print("3. 페이지 로딩 대기 중...")
        time.sleep(5)  # JavaScript 로딩 대기 (시간 증가)
        
        # 페이지가 완전히 로드될 때까지 대기
        WebDriverWait(driver, 10).until(
            lambda d: d.execute_script('return document.readyState') == 'complete'
        )
        print("   ✓ 페이지 완전 로드 확인")
        
        # simpleSearchOptionpriceCompare 요소가 나타날 때까지 대기
        print("4. 타겟 요소 대기 중 (id='simpleSearchOptionpriceCompare')...")
        wait = WebDriverWait(driver, 10)
        parent_element = wait.until(
            EC.presence_of_element_located((By.ID, "simpleSearchOptionpriceCompare"))
        )
        print("   ✓ 타겟 요소 찾기 성공")
        
        # sub_item 클래스를 가진 자식 요소들 찾기
        print("5. sub_item 클래스 요소들 찾는 중...")
        sub_items = parent_element.find_elements(By.CSS_SELECTOR, ".sub_item")
        print(f"   ✓ 총 {len(sub_items)}개의 sub_item 발견")
        
        # 각 sub_item 내의 label 태그의 title 속성 수집
        print("6. label 태그의 title 속성 수집 중...")
        titles = []
        
        for idx, sub_item in enumerate(sub_items, 1):
            try:
                # sub_item 내의 label 태그 찾기
                label = sub_item.find_element(By.TAG_NAME, "label")
                title = label.get_attribute("title")
                
                if title:
                    titles.append({
                        "index": idx,
                        "title": title
                    })
                    print(f"   [{idx}] {title[:50]}..." if len(title) > 50 else f"   [{idx}] {title}")
                else:
                    print(f"   [{idx}] title 속성이 없습니다.")
                    
            except Exception as e:
                print(f"   [{idx}] 오류 발생: {e}")
                continue
        
        print()
        print(f"✓ 총 {len(titles)}개의 title 수집 완료")
        
        return titles
        
    except Exception as e:
        print(f"✗ 크롤링 오류: {e}")
        return []
        
    finally:
        # WebDriver 종료
        if driver:
            print()
            print("7. WebDriver 종료 중...")
            driver.quit()
            print("   ✓ WebDriver 종료 완료")


def main():
    """
    메인 실행 함수
    """
    print()
    
    # 크롤링 실행
    titles = crawl_danawa_price_compare()
    
    print()
    print("=" * 60)
    
    # JSON 형태로 출력
    if titles:
        print(f"✓ 총 {len(titles)}개의 title을 수집했습니다.")
        print("=" * 60)
        print()
        print("📊 크롤링 결과 (JSON):")
        print()
        print(json.dumps(titles, ensure_ascii=False, indent=2))
    else:
        print("✗ 데이터를 수집하지 못했습니다.")
    
    print()
    print("=" * 60)
    print("🎉 크롤링 완료")
    print("=" * 60)


if __name__ == "__main__":
    main()

