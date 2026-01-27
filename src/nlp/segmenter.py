"""
中文分词与文本处理
"""
import jieba
import jieba.analyse
import re
from typing import List, Dict
from collections import Counter
import pandas as pd
from config.logging_config import logger


class TextSegmenter:
    """中文分词器"""

    def __init__(self):
        # 添加自定义词典（如果需要）
        self.stop_words = self._load_stop_words()

    def _load_stop_words(self) -> set:
        """加载停用词"""
        base_stops = {
            '的', '了', '在', '是', '我', '有', '和', '就', '不', '人', '都', '一', '一个', '上',
            '也', '很', '到', '说', '要', '去', '你', '会', '着', '没有', '看', '好', '自己', '这',
            '年', '月', '日', '万', '亿', '多', '个', '与', '及', '等', '对', '从', '以', '但', '而',
            '抖音', '视频', '热门', '点击', '播放', '分享', '评论', '点赞', '抖音小助手'
        }
        return base_stops

    def segment(self, text: str) -> List[str]:
        """分词主函数"""
        if not text or pd.isna(text):
            return []

        # 清洗文本
        text = re.sub(r'[^\w\s]', ' ', str(text))
        text = re.sub(r'\s+', ' ', text)

        # 精确模式分词
        words = jieba.lcut(text, cut_all=False)

        # 过滤停用词和单字
        filtered = [w for w in words if len(w) > 1 and w not in self.stop_words]
        return filtered

    def extract_keywords(self, text: str, top_k: int = 10) -> List[tuple]:
        """提取关键词（TF-IDF）"""
        if not text:
            return []
        keywords = jieba.analyse.extract_tags(
            text,
            topK=top_k,
            withWeight=True,
            allowPOS=('n', 'nz', 'v', 'vn', 'ns')  # 名词、动词等实词
        )
        return keywords

    def batch_segment(self, texts: List[str]) -> Dict[str, int]:
        """批量分词并统计词频"""
        all_words = []
        for text in texts:
            all_words.extend(self.segment(text))

        word_freq = Counter(all_words)
        return dict(word_freq)