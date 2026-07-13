import requests
import os

WEBHOOK_URL = os.environ['DISCORD_WEBHOOK_URL']
LAST_ID_FILE = 'last_id.txt'

# 마지막으로 확인한 메시지 ID 불러오기
if os.path.exists(LAST_ID_FILE):
    with open(LAST_ID_FILE, 'r') as f:
        last_id = int(f.read().strip())
else:
    last_id = 0

# OpenF1에서 최신 레이스 컨트롤 정보 가져오기
res = requests.get("https://api.openf1.org/v1/race_control?latest=1")
if res.status_code == 200 and res.json():
    data = res.json()[0]
    current_id = data['race_control_id']
    
    if current_id > last_id:
        # 새로운 메시지 발견! 디스코드로 전송
        content = f"🏁 **F1 레이스 컨트롤 알림**\n> {data['message']}\n({data['category']})"
        requests.post(WEBHOOK_URL, json={"content": content})
        
        # ID 업데이트
        with open(LAST_ID_FILE, 'w') as f:
            f.write(str(current_id))
