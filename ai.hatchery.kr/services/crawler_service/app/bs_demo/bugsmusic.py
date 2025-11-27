"""
Bugs Music 실시간 차트 정적 크롤링
BeautifulSoup4를 사용한 정적 HTML 파싱
"""

import requests
from bs4 import BeautifulSoup
import json


def crawl_bugs_chart():
    """
    Bugs Music 실시간 차트에서 곡 정보를 크롤링
    
    Returns:
        list: 곡 정보 리스트 (title, artist, album)
    """
    
    # 1. URL 설정
    url = "https://music.bugs.co.kr/chart/track/realtime/total?wl_ref=M_contents_03_01"
    
    # 2. HTTP 요청 헤더 설정 (웹사이트가 봇을 차단하지 않도록)
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    }
    
    try:
        # 3. HTTP GET 요청
        print("HTTP 요청 시작...")
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()  # 오류 발생 시 예외 발생
        print(f"✓ HTTP 응답 성공 (상태 코드: {response.status_code})")
        
        # 4. BeautifulSoup으로 HTML 파싱
        print("HTML 파싱 중...")
        soup = BeautifulSoup(response.text, 'lxml')
        
        # 5. tbody 요소 찾기
        tbody = soup.find('tbody')
    
        if not tbody:
            print("✗ Error: tbody 요소를 찾을 수 없습니다.")
            return []
        
        print("✓ tbody 요소 찾기 성공")
        
        # 6. 데이터 추출
        chart_data = []
        rows = tbody.find_all('tr')
        print(f"✓ 총 {len(rows)}개의 행 발견")
        
        for idx, row in enumerate(rows, 1):
            try:
                # title 클래스에서 곡명 추출
                title_elem = row.find('p', class_='title')
                title = title_elem.get_text(strip=True) if title_elem else "N/A"
                
                # artist 클래스에서 아티스트명 추출
                artist_elem = row.find('p', class_='artist')
                artist = artist_elem.get_text(strip=True) if artist_elem else "N/A"
                
                # album 클래스에서 앨범명 추출
                album_elem = row.find('a', class_='album')
                album = album_elem.get_text(strip=True) if album_elem else "N/A"
                
                # 데이터 저장
                chart_data.append({
                    "rank": idx,
                    "title": title,
                    "artist": artist,
                    "album": album
                })
                
            except Exception as e:
                print(f"✗ {idx}번째 행 처리 중 오류: {e}")
                continue
        
        print(f"✓ 데이터 추출 완료: {len(chart_data)}곡")
        return chart_data
        
    except requests.Timeout:
        print("✗ HTTP 요청 타임아웃: 서버 응답이 너무 느립니다.")
        return []
    except requests.RequestException as e:
        print(f"✗ HTTP 요청 오류: {e}")
        return []
    except Exception as e:
        print(f"✗ 크롤링 오류: {e}")
        return []


def main():
    """
    메인 실행 함수
    """
    print("=" * 60)
    print("🎵 Bugs Music 실시간 차트 크롤링 시작")
    print("=" * 60)
    print()
    
    # 크롤링 실행
    chart_data = crawl_bugs_chart()
    
    print()
    print("=" * 60)
    
    # JSON 형태로 출력
    if chart_data:
        print(f"✓ 총 {len(chart_data)}곡의 데이터를 수집했습니다.")
        print("=" * 60)
        print()
        print("📊 크롤링 결과 (JSON):")
        print()
        print(json.dumps(chart_data, ensure_ascii=False, indent=2))
    else:
        print("✗ 데이터를 수집하지 못했습니다.")
    
    print()
    print("=" * 60)
    print("🎉 크롤링 완료")
    print("=" * 60)


if __name__ == "__main__":
    main()
