"""
数据模型定义（类似ORM）
"""
from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class HotEvent:
    """热度事件数据模型"""
    id: Optional[int] = None
    rank: int = 0
    keyword: str = ""
    hot_value: int = 0
    video_count: int = 0
    event_time: Optional[int] = None
    fetch_time: Optional[str] = None
    date: Optional[str] = None
    hour: int = 0
    heat_per_video: float = 0.0
    is_viral: bool = False
    created_at: Optional[str] = None

    def to_dict(self):
        """转换为字典"""
        return {
            'id': self.id,
            'rank': self.rank,
            'keyword': self.keyword,
            'hot_value': self.hot_value,
            'video_count': self.video_count,
            'event_time': self.event_time,
            'fetch_time': self.fetch_time,
            'date': self.date,
            'hour': self.hour,
            'heat_per_video': self.heat_per_video,
            'is_viral': self.is_viral,
            'created_at': self.created_at
        }

    @property
    def heat_level(self) -> str:
        """热度等级"""
        if self.hot_value > 10_000_000:
            return "爆火"
        elif self.hot_value > 5_000_000:
            return "高热"
        elif self.hot_value > 1_000_000:
            return "中热"
        else:
            return "一般"

    @property
    def popularity_score(self) -> float:
        """综合 popularity 分数（考虑热度和视频数）"""
        return (self.hot_value / 1_000_000) * (self.video_count / 1000 + 1) ** 0.5