"""
数据仓库 - 高级查询和分析
"""
import pandas as pd
import sqlite3
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from .connection import DatabaseManager
from config.logging_config import logger


class DataWarehouse:
    """数据仓库类"""

    def __init__(self):
        self.db = DatabaseManager()

    def get_daily_stats(self, date: Optional[str] = None) -> pd.DataFrame:
        """获取每日统计"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        query = """
        SELECT 
            date,
            COUNT(*) as total_records,
            COUNT(DISTINCT keyword) as unique_keywords,
            AVG(hot_value) as avg_heat,
            MAX(hot_value) as max_heat,
            AVG(video_count) as avg_videos,
            SUM(CASE WHEN is_viral=1 THEN 1 ELSE 0 END) as viral_count
        FROM hot_events
        WHERE date = ?
        GROUP BY date
        """
        return self.db.query_to_dataframe(query, params=(date,))

    def get_keyword_trend(self, keyword: str, days: int = 7) -> pd.DataFrame:
        """查询关键词趋势"""
        query = """
        SELECT 
            date,
            hour,
            AVG(hot_value) as avg_hot,
            AVG(rank) as avg_rank,
            SUM(video_count) as total_videos
        FROM hot_events 
        WHERE keyword LIKE ? 
        AND date >= date('now', '-{} days')
        GROUP BY date, hour
        ORDER BY date, hour
        """.format(days)

        return self.db.query_to_dataframe(query, params=(f'%{keyword}%',))

    def get_top_keywords(self, date: Optional[str] = None, top_n: int = 20) -> pd.DataFrame:
        """获取Top关键词"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        query = """
        SELECT 
            keyword,
            AVG(hot_value) as avg_hot,
            MAX(hot_value) as peak_hot,
            MIN(rank) as best_rank,
            COUNT(*) as appearance_count,
            AVG(video_count) as avg_videos
        FROM hot_events
        WHERE date = ?
        GROUP BY keyword
        ORDER BY avg_hot DESC
        LIMIT ?
        """
        return self.db.query_to_dataframe(query, params=(date, top_n))

    def get_hourly_distribution(self, date: Optional[str] = None) -> pd.DataFrame:
        """获取24小时分布"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        query = """
        SELECT 
            hour,
            COUNT(*) as event_count,
            AVG(hot_value) as avg_heat,
            MAX(hot_value) as max_heat
        FROM hot_events
        WHERE date = ?
        GROUP BY hour
        ORDER BY hour
        """
        return self.db.query_to_dataframe(query, params=(date,))

    def get_viral_events(self, date: Optional[str] = None) -> pd.DataFrame:
        """获取高传播事件"""
        if date is None:
            date = datetime.now().strftime("%Y-%m-%d")

        query = """
        SELECT *
        FROM hot_events
        WHERE is_viral = 1 AND date = ?
        ORDER BY heat_per_video DESC
        """
        return self.db.query_to_dataframe(query, params=(date,))

    def export_to_csv(self, filepath: str, query: str):
        """导出查询结果到CSV"""
        df = self.db.query_to_dataframe(query)
        df.to_csv(filepath, index=False, encoding='utf-8-sig')
        logger.info(f"数据已导出到: {filepath}")
        return filepath