"""
项目主入口
"""
import argparse
import sys
from pathlib import Path
import pandas as pd

# 添加项目根目录到路径
sys.path.append(str(Path(__file__).parent))

from config.settings import RAW_DATA_DIR
from src.crawler.douyin_api import DouyinCrawler
from src.database.connection import DatabaseManager
from src.analysis.visualizer import ChartGenerator
from src.nlp.wordcloud_gen import WordCloudGenerator


def run_crawler():
    """运行采集"""
    print("🚀 启动数据采集...")
    crawler = DouyinCrawler()
    df = crawler.fetch_hot_list()

    if df is not None:
        # 同时保存CSV和数据库
        csv_path = RAW_DATA_DIR / f"hot_{pd.Timestamp.now().strftime('%Y%m%d_%H%M')}.csv"
        df.to_csv(csv_path, index=False, encoding='utf-8-sig')
        print(f"CSV已保存: {csv_path}")

        # 保存到数据库
        db = DatabaseManager()
        db.insert_events(df)
        print("数据已入库")
    else:
        print("采集失败")


def run_analysis():
    """运行分析"""
    print("📊 生成分析图表...")
    viz = ChartGenerator()
    viz.generate_all_charts()
    print("图表生成完成")


def run_dashboard():
    """启动看板"""
    print("🌐 启动Web看板...")
    from dashboard.app import app
    app.run(debug=True, port=5000)


def run_pipeline():
    """完整流水线"""
    run_crawler()
    run_analysis()
    print("✅ 流水线执行完成，请访问 http://localhost:5000 查看看板")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='抖音热度分析系统')
    parser.add_argument('command', choices=['crawl', 'analyze', 'dashboard', 'all'],
                        help='选择运行模式: crawl-仅采集, analyze-仅分析, dashboard-仅看板, all-完整流程')

    args = parser.parse_args()

    if args.command == 'crawl':
        run_crawler()
    elif args.command == 'analyze':
        run_analysis()
    elif args.command == 'dashboard':
        run_dashboard()
    elif args.command == 'all':
        run_pipeline()