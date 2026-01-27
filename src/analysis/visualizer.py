"""
可视化图表生成器
"""
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))
from config.settings import CHART_CONFIG, BASE_DIR
from ..database.connection import DatabaseManager


class ChartGenerator:
    """图表生成器"""

    def __init__(self):
        self.output_dir = Path(CHART_CONFIG["output_dir"])
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.db = DatabaseManager()

        # 设置matplotlib
        plt.rcParams['font.sans-serif'] = ['SimHei', 'DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False
        plt.rcParams['figure.dpi'] = CHART_CONFIG["dpi"]

    def generate_all_charts(self):
        """生成所有图表"""
        df = self.db.query_to_dataframe("""
            SELECT * FROM hot_events 
            WHERE date = date('now')
            ORDER BY fetch_time DESC
        """)

        if df.empty:
            print("无数据可可视化")
            return

        charts = []
        charts.append(self.plot_trend(df))
        charts.append(self.plot_distribution(df))
        charts.append(self.plot_top20(df))
        charts.append(self.plot_viral_matrix(df))

        print(f"生成 {len(charts)} 张图表到 {self.output_dir}")
        return charts

    def plot_trend(self, df: pd.DataFrame) -> Path:
        """24小时趋势图"""
        hourly = df.groupby('hour')['hot_value'].mean()

        fig, ax = plt.subplots(figsize=(12, 6))
        ax.plot(hourly.index, hourly.values, marker='o', linewidth=2, color='#FF6B6B')
        ax.fill_between(hourly.index, hourly.values, alpha=0.3, color='#FF6B6B')
        ax.set_title('抖音热榜24小时热度趋势', fontsize=16, fontweight='bold')
        ax.set_xlabel('小时')
        ax.set_ylabel('平均热度')
        ax.grid(True, alpha=0.3)
        ax.set_xticks(range(0, 24, 2))

        output_path = self.output_dir / "trend_daily.png"
        plt.tight_layout()
        plt.savefig(output_path)
        plt.close()
        return output_path

    def plot_top20(self, df: pd.DataFrame) -> Path:
        """Top20横向条形图"""
        latest_time = df['fetch_time'].max()
        latest_df = df[df['fetch_time'] == latest_time].sort_values('hot_value', ascending=True).tail(20)

        fig, ax = plt.subplots(figsize=(10, 12))
        colors = plt.cm.RdYlBu_r(latest_df['hot_value'] / latest_df['hot_value'].max())
        ax.barh(range(len(latest_df)), latest_df['hot_value'], color=colors)
        ax.set_yticks(range(len(latest_df)))
        ax.set_yticklabels([kw[:15] + '...' if len(kw) > 15 else kw for kw in latest_df['keyword']])
        ax.set_xlabel('热度值')
        ax.set_title(f'抖音实时热榜 Top 20\n{latest_time}', fontsize=16, fontweight='bold')

        output_path = self.output_dir / "top20_bar.png"
        plt.tight_layout()
        plt.savefig(output_path, bbox_inches='tight')
        plt.close()
        return output_path

    def plot_distribution(self, df: pd.DataFrame) -> Path:
        """热度分布直方图"""
        fig, ax = plt.subplots(figsize=(10, 6))
        ax.hist(df['hot_value'], bins=30, alpha=0.7, color='#6BFF6B', edgecolor='black')
        ax.set_title('热度值分布直方图', fontsize=16, fontweight='bold')
        ax.set_xlabel('热度值')
        ax.set_ylabel('频次')
        ax.grid(True, alpha=0.3)

        output_path = self.output_dir / "distribution_hist.png"
        plt.tight_layout()
        plt.savefig(output_path)
        plt.close()
        return output_path

    def plot_viral_matrix(self, df: pd.DataFrame) -> Path:
        """传播矩阵热力图"""
        # 计算相关性矩阵
        numeric_cols = df.select_dtypes(include=['number']).columns
        corr_matrix = df[numeric_cols].corr()

        fig, ax = plt.subplots(figsize=(10, 8))
        sns.heatmap(corr_matrix, annot=True, cmap='coolwarm', center=0,
                    square=True, fmt='.2f', cbar_kws={'shrink': 0.8})
        ax.set_title('特征相关性热力图', fontsize=16, fontweight='bold')

        output_path = self.output_dir / "correlation_heatmap.png"
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close()
        return output_path
