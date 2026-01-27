"""
抖音API接口封装
"""
import requests
import pandas as pd
from datetime import datetime
import time
from typing import Optional, Dict, List
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent.parent))
from config.settings import API_CONFIG


class DouyinCrawler:
    """抖音热榜爬虫"""

    def __init__(self):
        self.api_url = API_CONFIG["douyin_hot"]
        self.timeout = API_CONFIG["timeout"]
        self.retry = API_CONFIG["retry"]
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": API_CONFIG["user_agent"]
        })

    def fetch_hot_list(self) -> Optional[pd.DataFrame]:
        """获取热榜数据"""
        for attempt in range(self.retry):
            try:
                print(f"尝试获取数据 ({attempt + 1}/{self.retry})...")
                response = self.session.get(
                    self.api_url,
                    timeout=self.timeout
                )
                response.raise_for_status()
                data = response.json()

                if data.get("code") == 200:
                    return self._parse_response(data["data"])
                else:
                    print(f"API返回错误: {data.get('msg')}")

            except requests.exceptions.RequestException as e:
                print(f"请求失败: {e}")
                if attempt < self.retry - 1:
                    time.sleep(2)

        # 所有重试失败，使用模拟数据
        print("所有重试失败，使用模拟数据")
        return self._mock_data()

    def _parse_response(self, raw_data: List[Dict]) -> pd.DataFrame:
        """解析API响应"""
        processed = []
        fetch_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for item in raw_data:
            processed.append({
                "rank": int(item.get("position", 0)),
                "keyword": str(item.get("word", "")),
                "hot_value": int(item.get("hot_value", 0)),
                "video_count": int(item.get("video_count", 0)),
                "event_time": item.get("event_time"),
                "fetch_time": fetch_time,
                "date": fetch_time.split()[0],
                "hour": int(fetch_time.split()[1].split(":")[0])
            })

        return pd.DataFrame(processed)

    def _mock_data(self) -> pd.DataFrame:
        """生成模拟数据（演示用）"""
        import random
        keywords = [
            "春节返乡政策更新", "新电影票房破纪录", "科技新品发布会",
            "明星婚礼现场", "美食探店推荐", "旅游景点推荐",
            "职场干货分享", "健身打卡挑战", "宠物可爱视频",
            "春节晚会节目单", "新年穿搭指南", "房屋装修攻略"
        ]

        data = []
        fetch_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for i, kw in enumerate(keywords, 1):
            data.append({
                "rank": i,
                "keyword": kw,
                "hot_value": random.randint(500000, 15000000),
                "video_count": random.randint(1000, 50000),
                "event_time": int(time.time()),
                "fetch_time": fetch_time,
                "date": fetch_time.split()[0],
                "hour": int(fetch_time.split()[1].split(":")[0])
            })

        return pd.DataFrame(data)