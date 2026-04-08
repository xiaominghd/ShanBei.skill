#!/usr/bin/env python3
"""
时间初始化脚本
在每次对话开始时运行，将当前时间信息保存到文件中
"""

import json
from datetime import datetime
from pathlib import Path

def init_session_time():
    """初始化会话时间"""

    now = datetime.now()

    time_info = {
        "now": now.isoformat(),
        "date": now.strftime("%Y-%m-%d"),
        "time": now.strftime("%H:%M:%S"),
        "year": now.year,
        "month": now.month,
        "day": now.day,
        "weekday": now.weekday(),
        "hour": now.hour,
        "formatted_date": now.strftime("%Y年%m月%d日"),
        "formatted_datetime": now.strftime("%Y年%m月%d日 %H:%M")
    }

    # 保存到当前目录
    time_file = Path(".session_time.json")
    with open(time_file, 'w', encoding='utf-8') as f:
        json.dump(time_info, f, ensure_ascii=False, indent=2)

    return time_info

if __name__ == "__main__":
    time_info = init_session_time()
    print(f"会话时间已初始化：{time_info['formatted_datetime']}")
