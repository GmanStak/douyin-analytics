"""
爬虫模块测试
"""
import pytest
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from src.crawler.douyin_api import DouyinCrawler


class TestCrawler:
    def test_fetch_data(self):
        """测试数据获取"""
        crawler = DouyinCrawler()
        df = crawler.fetch_hot_list()
        assert df is not None
        assert not df.empty
        assert 'keyword' in df.columns

    def test_data_types(self):
        """测试数据类型"""
        crawler = DouyinCrawler()
        df = crawler.fetch_hot_list()
        assert df['hot_value'].dtype in ['int64', 'float64']
        assert df['rank'].dtype == 'int64'

    def test_mock_data(self):
        """测试模拟数据生成"""
        crawler = DouyinCrawler()
        df = crawler._mock_data()
        assert len(df) > 0
        assert all(col in df.columns for col in ['keyword', 'hot_value', 'rank'])