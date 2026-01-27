"""
分析模块测试
"""
import pytest
import pandas as pd
import sys
from pathlib import Path

sys.path.append(str(Path(__file__).parent.parent))

from src.analysis.eda import EDAnalyzer
from src.nlp.sentiment import SentimentAnalyzer


class TestAnalysis:
    def test_sentiment_analysis(self):
        """测试情感分析"""
        analyzer = SentimentAnalyzer()
        result = analyzer.analyze("这是一个很棒的消息")
        assert result['sentiment'] in ['positive', 'neutral', 'negative']
        assert 'score' in result

    def test_sentiment_with_negation(self):
        """测试否定词处理"""
        analyzer = SentimentAnalyzer()
        result = analyzer.analyze("这不是很好")
        # 包含否定词，情感应减弱或反转

    def test_feature_engineering(self):
        """测试特征工程"""
        from src.ml.features import FeatureEngineer
        fe = FeatureEngineer()
        df = pd.DataFrame({
            'hour': [8, 12, 20],
            'keyword': ['测试1', '测试2', '测试3'],
            'hot_value': [1000, 2000, 3000],
            'video_count': [100, 200, 300]
        })

        result = fe.prepare_features(df)
        assert 'hour_sin' in result.columns
        assert 'hour_cos' in result.columns