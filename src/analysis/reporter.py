"""
报告生成器 - 整合所有分析结果
"""
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import Dict
from ..database.warehouse import DataWarehouse
from config.logging_config import logger


class ReportGenerator:
    """报告生成器"""

    def __init__(self):
        self.warehouse = DataWarehouse()
        self.reports_dir = Path("reports")
        self.reports_dir.mkdir(exist_ok=True)

    def generate_daily_report(self) -> Path:
        """生成每日综合报告"""
        today = datetime.now().strftime("%Y%m%d")

        # 获取今日Top20
        top20 = self.warehouse.get_top_keywords(top_n=20)

        # 获取高传播事件
        viral = self.warehouse.get_viral_events()

        # 生成HTML报告
        html_content = self._build_html_report(top20, viral)

        filepath = self.reports_dir / f"daily_report_{today}.html"
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(html_content)

        logger.info(f"每日报告已生成: {filepath}")
        return filepath

    def _build_html_report(self, top20: pd.DataFrame, viral: pd.DataFrame) -> str:
        """构建HTML报告"""
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>日度分析报告 {datetime.now().strftime('%Y-%m-%d')}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }}
                .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; box-shadow: 0 0 10px rgba(0,0,0,0.1); }}
                h1 {{ color: #333; border-bottom: 3px solid #FF6B6B; padding-bottom: 10px; }}
                h2 {{ color: #666; margin-top: 30px; }}
                table {{ width: 100%; border-collapse: collapse; margin-top: 20px; }}
                th, td {{ padding: 12px; text-align: left; border-bottom: 1px solid #ddd; }}
                th {{ background-color: #FF6B6B; color: white; }}
                tr:nth-child(even) {{ background-color: #f9f9f9; }}
                .highlight {{ background-color: #fff3cd; padding: 15px; border-left: 4px solid #ffc107; margin: 20px 0; }}
                .viral {{ color: #dc3545; font-weight: bold; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>📊 抖音热门事件日报 ({datetime.now().strftime('%Y年%m月%d日')})</h1>

                <div class="highlight">
                    <strong>报告摘要：</strong>今日共监测 {len(top20)} 个热门话题，
                    其中高传播事件 {len(viral)} 个。
                </div>

                <h2>🏆 Top 20 热门事件</h2>
                {top20.to_html(index=False, classes='table', float_format=lambda x: f'{x:,.0f}')}

                <h2>🚀 高传播潜力事件</h2>
                {'<p>暂无高传播事件</p>' if viral.empty else viral[['keyword', 'hot_value', 'video_count', 'heat_per_video']].to_html(index=False, float_format=lambda x: f'{x:,.0f}')}

                <footer style="margin-top: 50px; padding-top: 20px; border-top: 1px solid #ddd; color: #999; text-align: center;">
                    生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | 
                    抖音热度分析系统自动生成
                </footer>
            </div>
        </body>
        </html>
        """
        return html