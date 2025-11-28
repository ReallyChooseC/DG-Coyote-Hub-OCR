# DG-Coyote-Hub-OCR

**DG-Coyote-Hub-OCR** 是一个 Python 插件，
它通过屏幕截图实时识别游戏血量（HP），并自动将血量映射成“强度”值发送到 **DG-Lab-Coyote-Game-Hub API**，实现自动化控制。

---

## 功能概述

- OCR 实时识别血量  
- 根据血量计算强度值  
- 向 DG-Lab-Coyote-Game-Hub API 发送强度配置请求  
- 可自定义血量上限、最大强度、API 地址及截图区域

---

## 使用方法

### 安装

安装依赖

```bash
git clone https://github.com/ReallyChooseC/DG-Coyote-Hub-OCR.git
cd DG-Coyote-Hub-OCR
pip install -r requirements.txt
```

运行程序：

```bash
python main.py
```

### 配置

程序首次运行会生成默认 config.json：
```json
{
    "max_hp": 100,
    "max_strength": 20,
    "api_url": "http://127.0.0.1:8920",
    "client_id": "all",
    "hp_region": [0, 0, 100, 50]
}
```

- `max_hp`：血量上限
- `max_strength`：最大强度
- `api_url`：DG-Lab-Coyote-Game-Hub API 地址
- `client_id`：客户端 ID，可设为 `all`
- `hp_region`：屏幕截图区域 `[x1, y1, x2, y2]`

---

## 构建为 Windows 可执行文件

使用 PyInstaller 构建：

```bash
pyinstaller --onefile main.py
```

生成的文件位于 `dist/main.exe`。
也可使用 GitHub Actions 自动构建，每次 push 或 PR 都会生成 artifact。
