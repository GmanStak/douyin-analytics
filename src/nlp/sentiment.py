"""
情感分析模块 - 基于词典
"""
import pandas as pd
from typing import Dict, List


class SentimentAnalyzer:
    """情感分析器"""

    def __init__(self):
        self.positive_words = self._load_sentiment_dict('positive')
        self.negative_words = self._load_sentiment_dict('negative')
        self.degree_words = self._load_sentiment_dict('degree')
        self.deny_words = {'不', '没', '无', '非', '莫', '弗', '勿', '未', '否', '别', '没有', '不是'}

    def _load_sentiment_dict(self, dict_type: str) -> set:
        """加载情感词典（简化版，实际项目中可加载文件）"""
        positive = {
            '恭喜', '夺冠', '成功', '喜欢', '爱', '精彩', '棒', '优秀', '美好', '幸福', '感动',
            '震撼', '惊喜', '赞', '完美', '快乐', '火', '爆', '赞', '好评', '推荐', '支持',
            '漂亮', '好吃', '好玩', '厉害', '牛', '强', '优秀', '精彩', '漂亮', '可爱', '暖心'
        }

        negative = {
            '悲剧', '死亡', '事故', '灾难', '难过', '伤心', '失败', '打架', '冲突', '痛苦',
            '失望', '差评', '崩塌', '诈骗', '假', '差', '烂', '恶心', '讨厌', '烦', '糟心',
            '遗憾', '愤怒', '可怕', '恐怖', '危险', '问题', '故障', 'bug', '错误'
        }

        degree = {
            '很', '非常', '十分', '特别', '极其', '极', '最', '太', '更', '比较', '稍微',
            '有点', '略微', '绝对', '完全', '简直'
        }

        if dict_type == 'positive':
            return positive
        elif dict_type == 'negative':
            return negative
        else:
            return degree

    def analyze(self, text: str) -> Dict[str, any]:
        """分析单条文本情感"""
        if not text or pd.isna(text):
            return {'sentiment': 'neutral', 'score': 0, 'details': {}}

        text = str(text)
        pos_score = 0
        neg_score = 0

        # 简单词典匹配（实际应使用更复杂的规则，如否定词反转、程度词加权）
        for word in self.positive_words:
            if word in text:
                pos_score += 1

        for word in self.negative_words:
            if word in text:
                neg_score += 1

        # 考虑否定词（简单处理：否定词+1长度范围内的情感词反转）
        for deny in self.deny_words:
            if deny in text:
                # 如果否定词附近（简化处理）有情感词，分数减半
                pos_score *= 0.5
                neg_score *= 0.5

        # 判断情感倾向
        if pos_score > neg_score:
            sentiment = 'positive'
            score = min((pos_score - neg_score) / max(len(text), 1), 1.0)
        elif neg_score > pos_score:
            sentiment = 'negative'
            score = -min((neg_score - pos_score) / max(len(text), 1), 1.0)
        else:
            sentiment = 'neutral'
            score = 0

        return {
            'sentiment': sentiment,
            'score': round(score, 3),
            'details': {
                'positive_words': pos_score,
                'negative_words': neg_score
            }
        }

    def analyze_batch(self, texts: List[str]) -> pd.DataFrame:
        """批量分析"""
        results = []
        for text in texts:
            result = self.analyze(text)
            results.append({
                'text': text,
                'sentiment': result['sentiment'],
                'score': result['score']
            })
        return pd.DataFrame(results)

    def get_sentiment_distribution(self, df: pd.DataFrame, text_column: str = 'keyword') -> pd.Series:
        """获取情感分布"""
        sentiments = df[text_column].apply(lambda x: self.analyze(x)['sentiment'])
        return sentiments.value_counts()