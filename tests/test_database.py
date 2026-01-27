"""
数据库测试
"""
import pytest
import pandas as pd
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from src.database.connection import DatabaseManager


class TestDatabase:
    def setup_method(self):
        self.db = DatabaseManager()

    def test_insert_and_query(self):
        """测试插入和查询"""
        test_data = pd.DataFrame([
            {'rank': 1, 'keyword': '测试', 'hot_value': 1000, 'video_count': 100,
             'event_time': 1234567890, 'fetch_time': '2024-01-01 12:00:00',
             'date': '2024-01-01', 'hour': 12}
        ])

        self.db.insert_events(test_data)

        result = self.db.query_to_dataframe(
            "SELECT * FROM hot_events WHERE keyword = '测试'"
        )
        assert not result.empty
        assert result.iloc[0]['keyword'] == '测试'