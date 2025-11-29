import os
import json
import time
from collections import OrderedDict
import requests
import numpy as np
import mss
import cv2
import easyocr

config_file = "config.json"

default_config = OrderedDict([
    ("max_hp", 100),
    ("_comment_max_hp", "最大血量"),

    ("max_strength", 20),
    ("_comment_max_strength", "最大强度"),

    ("api_url", "http://127.0.0.1:8920"),
    ("_comment_api_url", "DG-Lab-Coyote-Game-Hub服务器地址"),

    ("client_id", "all"),
    ("_comment_client_id", "客户端ID"),

    ("hp_region", [0, 0, 100, 50]),
    ("_comment_hp_region", "血量识别区域 [x1, y1, x2, y2]"),

    ("interval", 0.5),
    ("_comment_interval", "检测间隔（秒）")
])

if not os.path.exists(config_file):
    print(f"{config_file} 不存在，创建默认配置")
    with open(config_file, "w", encoding="utf-8") as f:
        json.dump(default_config, f, indent=4, ensure_ascii=False, separators=(',', ': '))
    cfg = default_config.copy()
else:
    with open(config_file, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    for k, v in default_config.items():
        if k not in cfg:
            cfg[k] = v

    ordered_cfg = OrderedDict()
    for k in default_config.keys():
        ordered_cfg[k] = cfg[k]
    with open(config_file, "w", encoding="utf-8") as f:
        json.dump(ordered_cfg, f, indent=4, ensure_ascii=False, separators=(',', ': '))

MAX_HP, MAX_STRENGTH = cfg["max_hp"], cfg["max_strength"]
API_URL, CLIENT_ID = cfg["api_url"], cfg["client_id"]
HP_REGION = cfg["hp_region"]
INTERVAL = cfg["interval"]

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

last_length = 0

def print_dynamic(text):
    global last_length
    padding = " " * max(0, last_length - len(text))
    print("\r" + text + padding, end="", flush=True)
    last_length = len(text)

def main():
    print("启动数字识别血量 -> 强度控制系统")
    while True:
        hp = read_hp()
        if hp is None:
            print_dynamic("未识别到血量")
        else:
            strength = hp_to_strength(hp)
            print_dynamic(f"当前血量: {hp} > 设置强度: {strength}")
            set_strength(strength)
        time.sleep(INTERVAL)

if __name__ == "__main__":
    main()