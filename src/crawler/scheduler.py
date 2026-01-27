"""
定时任务调度器
"""
import schedule
import time
import threading
from datetime import datetime
from typing import Callable
from config.logging_config import logger


class TaskScheduler:
    """任务调度器"""

    def __init__(self):
        self.jobs = []
        self.running = False
        self.thread = None

    def add_crawler_job(self, crawler_func: Callable, interval_minutes: int = 60):
        """添加采集任务"""
        schedule.every(interval_minutes).minutes.do(self._run_crawler, crawler_func)
        logger.info(f"添加采集任务: 每{interval_minutes}分钟执行一次")

    def add_report_job(self, report_func: Callable, time_str: str = "20:00"):
        """添加报告生成任务（每日固定时间）"""
        schedule.every().day.at(time_str).do(self._run_report, report_func)
        logger.info(f"添加报告任务: 每日{time_str}执行")

    def _run_crawler(self, func: Callable):
        """包装采集函数"""
        logger.info("执行定时采集任务...")
        try:
            func()
            logger.info("采集任务完成")
        except Exception as e:
            logger.error(f"采集任务失败: {e}")

    def _run_report(self, func: Callable):
        """包装报告函数"""
        logger.info("执行定时报告任务...")
        try:
            func()
            logger.info("报告任务完成")
        except Exception as e:
            logger.error(f"报告任务失败: {e}")

    def start(self):
        """启动调度（非阻塞）"""
        self.running = True
        self.thread = threading.Thread(target=self._run)
        self.thread.daemon = True
        self.thread.start()
        logger.info("调度器已启动")

    def _run(self):
        """运行循环"""
        while self.running:
            schedule.run_pending()
            time.sleep(60)

    def stop(self):
        """停止调度"""
        self.running = False
        if self.thread:
            self.thread.join()
        logger.info("调度器已停止")