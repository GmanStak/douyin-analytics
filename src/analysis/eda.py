"""
探索性数据分析（Exploratory Data Analysis）
"""
import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, Any
from pathlib import Path
import json
from ..database.warehouse import DataWarehouse
from config.logging_config import logger


class EDAnalyzer:
    """EDA分析器"""

    def __init__(self):
        self.warehouse = DataWarehouse()
        self.report_data = {}

    def analyze_today(self) -> Dict[str, Any]:
        """分析今日数据"""
        df = self.warehouse.get_daily_stats()
        if df.empty:
            return {}

        stats = df.iloc[0]
        self.report_data['summary'] = {
            'total_records': int(stats['total_records']),
            'unique_keywords': int(stats['unique_keywords']),
            'avg_heat': float(stats['avg_heat']),
            'max_heat': float(stats['max_heat']),
            'viral_count': int(stats['viral_count'])
        }
        return self.report_data['summary']

    def distribution_analysis(self) -> Dict[str, Any]:
        """分布分析"""
        # 获取今天所有数据
        query = "SELECT hot_value FROM hot_events WHERE date = date('now')"
        df = self.warehouse.db.query_to_dataframe(query)

        if df.empty:
            return {}

        heat_values = df['hot_value']

        analysis = {
            'mean': float(heat_values.mean()),
            'median': float(heat_values.median()),
            'std': float(heat_values.std()),
            'skewness': float(heat_values.skew()),
            'kurtosis': float(heat_values.kurtosis()),
            'percentiles': {
                '25%': float(heat_values.quantile(0.25)),
                '50%': float(heat_values.quantile(0.50)),
                '75%': float(heat_values.quantile(0.75)),
                '90%': float(heat_values.quantile(0.90)),
                '95%': float(heat_values.quantile(0.95))
            }
        }

        # 正态性检验
        if len(heat_values) >= 8:  # shapiro需要至少8个样本
            statistic, p_value = stats.shapiro(heat_values.sample(min(5000, len(heat_values))))
            analysis['normality_test'] = {
                'shapiro_statistic': float(statistic),
                'p_value': float(p_value),
                'is_normal': p_value > 0.05
            }

        self.report_data['distribution'] = analysis
        return analysis

    def correlation_analysis(self) -> pd.DataFrame:
        """相关性分析"""
        query = """
        SELECT hot_value, video_count, rank, hour
        FROM hot_events 
        WHERE date = date('now')
        """
        df = self.warehouse.db.query_to_dataframe(query)

        if df.empty:
            return pd.DataFrame()

        corr_matrix = df.corr()
        self.report_data['correlation'] = corr_matrix.to_dict()
        return corr_matrix

    def trend_insights(self) -> Dict[str, Any]:
        """趋势洞察"""
        hourly = self.warehouse.get_hourly_distribution()

        if hourly.empty:
            return {}

        insights = {
            'peak_hour': int(hourly.loc[hourly['avg_heat'].idxmax(), 'hour']),
            'peak_hour_value': float(hourly['avg_heat'].max()),
            'lowest_hour': int(hourly.loc[hourly['avg_heat'].idxmin(), 'hour']),
            'busiest_hour': int(hourly.loc[hourly['event_count'].idxmax(), 'hour']),
            'hourly_pattern': hourly.to_dict(orient='records')
        }

        self.report_data['trends'] = insights
        return insights

    def generate_full_report(self, output_dir: Path):
        """生成完整EDA报告"""
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)

        logger.info("开始EDA分析...")

        self.analyze_today()
        self.distribution_analysis()
        self.correlation_analysis()
        self.trend_insights()

        # 保存JSON格式
        json_path = output_dir / f"eda_report_{pd.Timestamp.now().strftime('%Y%m%d')}.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(self.report_data, f, ensure_ascii=False, indent=2)

        # 生成Markdown报告
        md_path = output_dir / f"eda_report_{pd.Timestamp.now().strftime('%Y%m%d')}.md"
        self._generate_markdown(md_path)

        logger.info(f"EDA报告已生成: {md_path}")
        return md_path

    def _generate_markdown(self, path: Path):
        """生成Markdown格式报告"""
        with open(path, 'w', encoding='utf-8') as f:
            f.write("# 抖音热门事件 EDA 分析报告\n\n")
            f.write(f"生成时间: {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M')}\n\n")

            # 摘要
            if 'summary' in self.report_data:
                s = self.report_data['summary']
                f.write("## 数据摘要\n\n")
                f.write(f"- 总记录数: {s.get('total_records', 0)}\n")
                f.write(f"- 唯一关键词: {s.get('unique_keywords', 0)}\n")
                f.write(f"- 平均热度: {s.get('avg_heat', 0):,.0f}\n")
                f.write(f"- 最大热度: {s.get('max_heat', 0):,.0f}\n")
                f.write(f"- 高传播事件: {s.get('viral_count', 0)}\n\n")

            # 分布
            if 'distribution' in self.report_data:
                d = self.report_data['distribution']
                f.write("## 分布特征\n\n")
                f.write(f"- 偏度(Skewness): {d.get('skewness', 0):.2f}\n")
                f.write(f"- 峰度(Kurtosis): {d.get('kurtosis', 0):.2f}\n")
                if 'normality_test' in d:
                    is_normal = d['normality_test'].get('is_normal', False)
                    f.write(
                        f"- 正态性: {'符合' if is_normal else '不符合'} (p={d['normality_test'].get('p_value', 0):.4f})\n")
                f.write("\n### 分位数\n\n")
                for k, v in d.get('percentiles', {}).items():
                    f.write(f"- {k}: {v:,.0f}\n")
                f.write("\n")

            # 趋势
            if 'trends' in self.report_data:
                t = self.report_data['trends']
                f.write("## 趋势洞察\n\n")
                f.write(f"- 热度高峰时段: {t.get('peak_hour', 0)}:00\n")
                f.write(f"- 活跃度高峰: {t.get('busiest_hour', 0)}:00\n")
                f.write(f"- 低谷时段: {t.get('lowest_hour', 0)}:00\n\n")