import requests
import os
import time
from datetime import datetime, timezone

WEBHOOK_URL = os.environ['DISCORD_WEBHOOK_URL']

def is_session_active():
    try:
        # 가장 최근 세션 정보 가져오기
        res = requests.get("https://api.openf1.org/v1/sessions?session_key=latest", timeout=3)
        if res.status_code == 200 and res.json():
            session = res.json()[0]
            start = datetime.fromisoformat(session['session_start'].replace('Z', '+00:00'))
            end = datetime.fromisoformat(session['session_end'].replace('Z', '+00:00'))
            now = datetime.now(timezone.utc)
            # 현재 시간이 세션 시작~종료 사이라면 True
            return start <= now <= end
    except:
        return False
    return False

# 1. 세션 확인
if not is_session_active():
    print("현재 진행 중인 세션 없음. 종료합니다.")
    exit()

# 2. 세션이 진행 중이라면 4분 30초 동안 실시간 감시 시작
print("세션 활성화 확인. 4분 30초간 실시간 감시 시작!")
notified_ids = set()
start_time = time.time()

while time.time() - start_time < 270:
    try:
        res = requests.get("https://api.openf1.org/v1/race_control?latest=1", timeout=3)
        if res.status_code == 200 and res.json():
            data = res.json()[0]
            if data['race_control_id'] not in notified_ids:
                content = f"🏁 **F1 실시간 알림**\n> {data['message']}\n*유형: {data['category']}*"
                requests.post(WEBHOOK_URL, json={"content": content})
                notified_ids.add(data['race_control_id'])
    except:
        pass
    time.sleep(3) # 3초마다 체크
