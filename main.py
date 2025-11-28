import os
import json
import time
import requests
import numpy as np
import mss
import cv2
import easyocr

config_file = "config.json"
default_config = {
    "max_hp": 100,
    "max_strength": 20,
    "api_url": "http://127.0.0.1:8920",
    "client_id": "all",
    "hp_region": [0, 0, 100, 50]
}

if not os.path.exists(config_file):
    print(f"{config_file} 不存在，创建默认配置")
    with open(config_file, "w", encoding="utf-8") as f:
        json.dump(default_config, f, indent=4)

with open(config_file, "r", encoding="utf-8") as f:
    cfg = json.load(f)

MAX_HP, MAX_STRENGTH = cfg["max_hp"], cfg["max_strength"]
API_URL, CLIENT_ID = cfg["api_url"], cfg["client_id"]
HP_REGION = cfg["hp_region"]

reader = easyocr.Reader(['en'])

def get_game_screenshot():
    x1, y1, x2, y2 = HP_REGION
    left, right = sorted([x1, x2])
    top, bottom = sorted([y1, y2])
    with mss.mss() as sct:
        img = np.array(sct.grab({"top": top, "left": left, "width": right-left, "height": bottom-top}))
        return cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

def read_hp():
    img = get_game_screenshot()
    result = reader.readtext(img, detail=0)  # detail=0 只返回文本
    for text in result:
        digits = "".join(filter(str.isdigit, text))
        if digits:
            return int(digits)
    return None

def hp_to_strength(hp):
    return 0 if hp is None or hp >= MAX_HP else int((MAX_HP - hp) / MAX_HP * MAX_STRENGTH)

def set_strength(value):
    try:
        requests.post(f"{API_URL}/api/v2/game/{CLIENT_ID}/strength", json={"strength":{"set":value}}, timeout=1)
    except requests.RequestException:
        pass

def main():
    print("启动数字识别血量 -> 强度控制系统")
    while True:
        hp = read_hp()
        if hp is None:
            print("未识别到血量")
        else:
            strength = hp_to_strength(hp)
            print(f"当前血量: {hp} > 设置强度: {strength}")
            set_strength(strength)
        time.sleep(0.5)

if __name__ == "__main__":
    main()