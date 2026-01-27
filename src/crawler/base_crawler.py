"""
爬虫基类 - 定义通用接口
"""
from abc import ABC, abstractmethod
import pandas as pd
from typing import Optional
import requests
import time
from config.logging_config import logger


class BaseCrawler(ABC):
    """爬虫抽象基类"""

    def __init__(self, api_url: str, timeout: int = 10, retry: int = 3):
        self.api_url = api_url
        self.timeout = timeout
        self.retry = retry
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def fetch_with_retry(self, **kwargs) -> Optional[dict]:
        """带重试的请求"""
        for attempt in range(self.retry):
            try:
                response = self.session.get(
                    self.api_url,
                    timeout=self.timeout,
                    **kwargs
                )
                response.raise_for_status()
                return response.json()
            except requests.exceptions.RequestException as e:
                logger.error(f"请求失败 ({attempt + 1}/{self.retry}): {e}")
                if attempt < self.retry - 1:
                    time.sleep(2 ** attempt)  # 指数退避
        return None

    @abstractmethod
    def parse_data(self, raw_data: dict) -> pd.DataFrame:
        """解析数据 - 子类必须实现"""
        pass

    @abstractmethod
    def fetch(self) -> Optional[pd.DataFrame]:
        """主入口 - 子类必须实现"""
        pass