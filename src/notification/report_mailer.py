"""
分析报告专用邮件发送器
自动生成HTML报告并发送
"""
import pandas as pd
from pathlib import Path
from datetime import datetime
from typing import List, Optional
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))
from src.notification.mailer import MailSender
from src.database.warehouse import DataWarehouse
from config.logging_config import logger


class ReportMailer:
    """
    分析报告邮件发送器
    自动获取数据并生成HTML邮件
    """

    def __init__(self, recipient_emails: Optional[List[str]] = None):
        self.mailer = MailSender()
        self.warehouse = DataWarehouse()
        self.recipients = recipient_emails or self._load_default_recipients()

    def _load_default_recipients(self) -> List[str]:
        """从配置加载默认收件人"""
        try:
            import yaml
            with open("config.yaml", 'r', encoding='utf-8') as f:
                config = yaml.safe_load(f)
            return config.get('email', {}).get('recipients', [])
        except Exception as e:
            logger.warning(f"加载收件人配置失败: {e}")
            return []

    def send_daily_report(self, include_charts: bool = True) -> bool:
        """
        发送每日分析报告
        包含今日汇总、Top10列表、趋势图附件
        """
        # 获取数据
        summary = self.warehouse.get_daily_stats()
        top10 = self.warehouse.get_top_keywords(top_n=10)
        # 在 send_daily_report 方法中的第45行后添加以下代码进行调试
        print(f"Top10 DataFrame columns: {list(top10.columns)}")
        print(f"Top10 DataFrame shape: {top10.shape}")
        print(f"Top10 sample data:\n{top10.head(2)}")

        if summary.empty:
            logger.warning("今日无数据，跳过发送报告")
            return False

        stats = summary.iloc[0]

        # 构建HTML邮件内容
        html_content = self._build_daily_email_html(stats, top10)

        # 准备附件
        attachments = []
        if include_charts:
            chart_dir = Path("dashboard/static/images")
            for chart in ["trend_daily.png", "top20_bar.png", "wordcloud.png"]:
                chart_path = chart_dir / chart
                if chart_path.exists():
                    attachments.append(chart_path)

        # 添加CSV数据附件
        csv_path = Path("data/raw/hot_20260128_1219.csv")
        top10.to_csv(csv_path, index=False, encoding='utf-8-sig')
        attachments.append(csv_path)

        # 发送邮件
        subject = f"【抖音日报】{datetime.now().strftime('%Y年%m月%d日')}热点分析"

        success = self.mailer.send_email(
            to_emails=self.recipients,
            subject=subject,
            body=html_content,
            body_type='html',
            attachments=attachments
        )

        return success

    def send_alert(self, keyword: str, heat_value: int, threshold: int = 10000000):
        """
        发送热点预警邮件
        当某个关键词热度超过阈值时触发
        """
        subject = f"🚨 热点预警：{keyword} 热度突破{threshold / 10000:.0f}万"

        html_content = f"""
        <html>
        <body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333;">
            <div style="max-width: 600px; margin: 0 auto; padding: 20px;">
                <h2 style="color: #e74c3c;">🔥 热点事件预警</h2>

                <div style="background: #fff3cd; padding: 15px; border-left: 4px solid #ffc107; margin: 20px 0;">
                    <h3 style="margin: 0 0 10px 0;">{keyword}</h3>
                    <p style="font-size: 24px; font-weight: bold; color: #e74c3c; margin: 0;">
                        热度值：{heat_value:,}
                    </p>
                    <p style="margin: 10px 0 0 0; color: #856404;">
                        超过预警阈值：{threshold:,}
                    </p>
                </div>

                <p style="color: #666; font-size: 12px;">
                    发送时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                </p>
            </div>
        </body>
        </html>
        """

        return self.mailer.send_email(
            to_emails=self.recipients,
            subject=subject,
            body=html_content,
            body_type='html'
        )

    def _build_daily_email_html(self, stats, top10_df) -> str:
        """构建日报HTML"""
        date_str = datetime.now().strftime('%Y年%m月%d日')

        # 动态检查DataFrame中存在的列
        available_columns = []
        expected_columns = ['keyword', 'avg_hot', 'peak_hot', 'best_rank', 'appearance_count', 'avg_videos']

        for col in expected_columns:
            if col in top10_df.columns:
                available_columns.append(col)

        # 如果没有可用的列，至少展示所有现有的列
        if not available_columns:
            available_columns = list(top10_df.columns)

        # 生成Top10表格HTML - 只使用实际存在的列
        top10_html = top10_df.to_html(
            index=False,
            columns=available_columns,
            classes='data-table',
            float_format=lambda x: f'{x:,.0f}' if isinstance(x, (int, float)) else x
        )

        # 更新统计数据计算逻辑，确保只使用存在的列
        total_events = len(top10_df)
        avg_hot_value = top10_df['hot_value'].mean() if 'hot_value' in top10_df.columns else 0
        high_heat_events = len(top10_df[top10_df['hot_value'] > 1000000]) if 'hot_value' in top10_df.columns else 0

        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>
                /* CSS样式保持不变 */
                body {{
                    font-family: 'Microsoft YaHei', Arial, sans-serif;
                    background: #f5f5f5;
                    margin: 0;
                    padding: 20px;
                }}
                .container {{
                    max-width: 800px;
                    margin: 0 auto;
                    background: white;
                    padding: 30px;
                    border-radius: 10px;
                    box-shadow: 0 2px 10px rgba(0,0,0,0.1);
                }}
                .header {{
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    color: white;
                    padding: 30px;
                    border-radius: 10px;
                    text-align: center;
                    margin-bottom: 30px;
                }}
                .stats-grid {{
                    display: grid;
                    grid-template-columns: repeat(3, 1fr);
                    gap: 20px;
                    margin: 30px 0;
                }}
                .stat-box {{
                    background: #f8f9fa;
                    padding: 20px;
                    border-radius: 8px;
                    text-align: center;
                }}
                .stat-value {{
                    font-size: 28px;
                    font-weight: bold;
                    color: #667eea;
                }}
                .stat-label {{
                    color: #666;
                    margin-top: 5px;
                }}
                table {{
                    width: 100%;
                    border-collapse: collapse;
                    margin-top: 20px;
                }}
                th, td {{
                    padding: 12px;
                    text-align: left;
                    border-bottom: 1px solid #ddd;
                }}
                th {{
                    background: #667eea;
                    color: white;
                }}
                tr:hover {{
                    background: #f5f5f5;
                }}
                .footer {{
                    margin-top: 30px;
                    padding-top: 20px;
                    border-top: 2px solid #eee;
                    color: #999;
                    font-size: 12px;
                    text-align: center;
                }}
                .highlight {{
                    color: #e74c3c;
                    font-weight: bold;
                }}
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>📊 抖音热点日报</h1>
                    <p>{date_str}</p>
                </div>

                <div class="stats-grid">
                    <div class="stat-box">
                        <div class="stat-value">{total_events:,}</div>
                        <div class="stat-label">监测事件</div>
                    </div>
                    <div class="stat-box">
                        <div class="stat-value">{avg_hot_value:,.0f}</div>
                        <div class="stat-label">平均热度</div>
                    </div>
                    <div class="stat-box">
                        <div class="stat-value">{high_heat_events:,}</div>
                        <div class="stat-label">高传播事件</div>
                    </div>
                </div>

                <h2>🏆 今日Top10热点</h2>
                {top10_html}

                <div class="footer">
                    <p>本邮件由抖音热度分析系统自动生成</p>
                    <p>发送时间：{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                    <p>如不想接收此类邮件，请在配置文件中取消订阅</p>
                </div>
            </div>
        </body>
        </html>
        """
        return html

    def send_custom_report(
            self,
            subject: str,
            content: str,
            attachments: Optional[List[str]] = None
    ) -> bool:
        """发送自定义报告"""
        return self.mailer.send_email(
            to_emails=self.recipients,
            subject=subject,
            body=content,
            body_type='html',
            attachments=attachments
        )


# 便捷函数
def send_test_email(to_email: str):
    """发送测试邮件"""
    mailer = ReportMailer(recipient_emails=[to_email])
    return mailer.mailer.send_simple_text(
        to_email=to_email,
        subject="【测试】抖音分析系统邮件配置测试",
        content="这是一封测试邮件。如果您收到此邮件，说明邮件配置正确！"
    )


if __name__ == "__main__":
    # 测试发送日报
    reporter = ReportMailer()
    result = reporter.send_daily_report()
    print(f"日报发送{'成功' if result else '失败'}")