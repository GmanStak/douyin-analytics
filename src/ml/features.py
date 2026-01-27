"""
特征工程
"""
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler, LabelEncoder
from typing import Union


class FeatureEngineer:
    """特征工程类"""

    def __init__(self):
        self.scaler = StandardScaler()
        self.label_encoders = {}

    def create_time_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """创建时间相关特征"""
        df = df.copy()

        # 提取时间特征
        df['hour_sin'] = np.sin(2 * np.pi * df['hour'] / 24)
        df['hour_cos'] = np.cos(2 * np.pi * df['hour'] / 24)

        # 是否工作时间
        df['is_work_time'] = df['hour'].between(9, 18).astype(int)

        # 是否深夜
        df['is_night'] = ((df['hour'] >= 23) | (df['hour'] <= 5)).astype(int)

        return df

    def create_text_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """创建文本特征"""
        df = df.copy()

        # 关键词长度
        df['kw_length'] = df['keyword'].str.len()

        # 是否包含数字
        df['has_number'] = df['keyword'].str.contains(r'\d').astype(int)

        # 是否包含英文
        df['has_english'] = df['keyword'].str.contains(r'[a-zA-Z]').astype(int)

        # 特殊符号数量
        df['special_chars'] = df['keyword'].str.count(r'[^\w\s]')

        return df

    def create_interaction_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """创建交互特征"""
        df = df.copy()

        # 热度/排名比
        df['heat_rank_ratio'] = df['hot_value'] / (df['rank'] + 1)

        # 视频效率
        df['video_efficiency'] = df['hot_value'] / (df['video_count'] + 1)

        # 热度等级（分箱）
        df['heat_level'] = pd.cut(
            df['hot_value'],
            bins=[0, 1e6, 5e6, 10e6, float('inf')],
            labels=['low', 'medium', 'high', 'super']
        )

        return df

    def prepare_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """完整的特征准备流程"""
        df = self.create_time_features(df)
        df = self.create_text_features(df)
        df = self.create_interaction_features(df)
        return df

    def scale_features(self, df: pd.DataFrame, feature_cols: list, fit: bool = True):
        """标准化特征"""
        if fit:
            scaled = self.scaler.fit_transform(df[feature_cols])
        else:
            scaled = self.scaler.transform(df[feature_cols])

        scaled_df = pd.DataFrame(scaled, columns=[f"{col}_scaled" for col in feature_cols])
        return pd.concat([df, scaled_df], axis=1)