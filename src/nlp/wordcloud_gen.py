"""
词云生成器
"""
from wordcloud import WordCloud
import matplotlib.pyplot as plt
import jieba
from pathlib import Path
import pandas as pd
from config.settings import CHART_CONFIG, BASE_DIR
from config.logging_config import logger


class WordCloudGenerator:
    """词云生成器"""

    def __init__(self):
        self.output_dir = Path(CHART_CONFIG["output_dir"])
        self.output_dir.mkdir(parents=True, exist_ok=True)
        self.stop_words = {'的', '了', '是', '在', '我', '有', '和', '就', '不', '人', '都', '一', '抖音', '视频'}

        # 中文字体路径（根据不同系统调整）
        self.font_path = self._get_font_path()

    def _get_font_path(self):
        """获取中文字体路径"""
        import platform
        system = platform.system()

        if system == 'Windows':
            return 'C:/Windows/Fonts/simhei.ttf'
        elif system == 'Darwin':  # macOS
            return '/System/Library/Fonts/PingFang.ttc'
        else:  # Linux
            return '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'

    def generate_from_texts(self, texts: list, filename: str = "wordcloud.png", max_words: int = 100):
        """从文本列表生成词云"""
        # 分词处理
        all_words = []
        for text in texts:
            if pd.notna(text):
                words = jieba.lcut(str(text))
                all_words.extend([w for w in words if len(w) > 1 and w not in self.stop_words])

        text_content = ' '.join(all_words)

        if not text_content.strip():
            logger.warning("文本内容为空，无法生成词云")
            return None

        # 生成词云
        wordcloud = WordCloud(
            font_path=self.font_path,
            width=1200,
            height=800,
            background_color='white',
            max_words=max_words,
            colormap='Spectral',
            relative_scaling=0.5,
            min_font_size=10
        ).generate(text_content)

        # 保存
        output_path = self.output_dir / filename
        plt.figure(figsize=(15, 10))
        plt.imshow(wordcloud, interpolation='bilinear')
        plt.axis('off')
        plt.title('热门事件关键词云', fontsize=20, fontweight='bold', pad=20)
        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()

        logger.info(f"词云已保存: {output_path}")
        return output_path

    def generate_from_frequencies(self, word_freq: dict, filename: str = "wordcloud_freq.png"):
        """从词频字典生成"""
        if not word_freq:
            return None

        wordcloud = WordCloud(
            font_path=self.font_path,
            width=1200,
            height=800,
            background_color='white'
        ).generate_from_frequencies(word_freq)

        output_path = self.output_dir / filename
        plt.figure(figsize=(15, 10))
        plt.imshow(wordcloud, interpolation='bilinear')
        plt.axis('off')
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()

        return output_path