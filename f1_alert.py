import requests
import os
import time

WEBHOOK_URL = os.environ['DISCORD_WEBHOOK_URL']

# 이미 알림을 보낸 race_control_id를 기록하는 셋(Set)
notified_ids = set()

print("🏁 F1 실시간 플래그 감시 시작 (1초 주기)...")

# 최초 실행 시 가장 마지막 메시지 1개는 이미 지난 간 걸로 간주하여 등록
try:
    init_res = requests.get("https://api.openf1.org/v1/race_control?latest=1", timeout=3)
    if init_res.status_code == 200 and init_res.json():
        notified_ids.add(init_res.json()[0]['race_control_id'])
except Exception as e:
    print(f"초기화 오류 (무시하고 진행): {e}")

# 수동으로 끄거나 6시간 타임아웃이 걸릴 때까지 무한 반복
while True:
    try:
        # 최신 레이스 컨트롤 메시지 1개 가져오기
        res = requests.get("https://api.openf1.org/v1/race_control?latest=1", timeout=3)
        if res.status_code == 200 and res.json():
            data = res.json()[0]
            current_id = data['race_control_id']
            
            # 처음 보는 ID이고 중요한 알림인 경우 바로 디스코드 전송
            if current_id not in notified_ids:
                content = f"🏁 **F1 레이스 컨트롤 알림**\n> {data['message']}\n*유형: {data['category']}*"
                requests.post(WEBHOOK_URL, json={"content": content})
                
                # 전송 완료 처리
                notified_ids.add(current_id)
                print(f"[알림 발송] {data['message']}")
                
    except Exception as e:
        print(f"연결 오류(1초 후 재시도): {e}")
        
    # 1초 대기 (완전한 실시간)
    time.sleep(1)
