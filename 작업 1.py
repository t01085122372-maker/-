import time
import requests
from gpiozero import LED

# 1. LED 하드웨어 핀 설정
red_led = LED(21)     # 상승 시
blue_led = LED(20)    # 하락 시
green_led = LED(16)   # 보합(변동 없음) 시

# 2. API 요청 설정
TICKER = "005930.KS"
API_URL = f"https://query1.finance.yahoo.com/v8/finance/chart/{TICKER}"
UPDATE_INTERVAL = 60  # 60초마다 자동 갱신

def get_stock_by_api():
    headers = {'User-Agent': 'Mozilla/5.0'}
    try:
        response = requests.get(API_URL, headers=headers)
        stock_data = response.json()
        meta_data = stock_data['chart']['result'][0]['meta']
        current_price = int(meta_data['regularMarketPrice'])
        prev_close = int(meta_data['previousClose'])
        return current_price, prev_close
    except Exception as e:
        print(f"API 데이터 호출 중 오류 발생: {e}")
        return None, None

# ==========================================
# 메인 프로그램 루프
# ==========================================
print("=========================================")
print(" [API 방식] 실시간 주가 분석 및 LED 알림 시스템")
print("=========================================")

try:
    while True:
        current, prev = get_stock_by_api()
        
        if current is not None and prev is not None:
            red_led.off()
            blue_led.off()
            green_led.off()
            time.sleep(0.5) 
            print(f"\n[확인 시간: {time.strftime('%H:%M:%S')}]")
            print(f"▶ 현재가: {current:,}원 / 전일 종가: {prev:,}원")
            
            # 가격 비교 후 LED 제어
            if current > prev:
                print("결과: 전일 대비 상승 ▲ [빨간색 LED ON]")
                red_led.on()
            elif current < prev:
                print("결과: 전일 대비 하락 ▼ [파란색 LED ON]")
                blue_led.on()
            else:
                print("결과: 변동 없음 ─ [초록색 LED ON]")
                green_led.on()
                
        # 대기 상태
        print(f"{UPDATE_INTERVAL}초 후 자동으로 데이터를 다시 가져옵니다...")
        time.sleep(UPDATE_INTERVAL)

except KeyboardInterrupt:
    print("\n프로그램을 종료합니다.")
    
finally:
    red_led.off()
    blue_led.off()
    green_led.off()
    print("하드웨어 가동이 안전하게 중지되었습니다.")