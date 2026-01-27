"""
热度预测模型
"""
import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
from typing import Dict, Tuple
from config.logging_config import logger
from .features import FeatureEngineer


class HeatPredictor:
    """热度预测器"""

    def __init__(self, model_type: str = 'rf'):
        self.model_type = model_type
        self.model = None
        self.feature_eng = FeatureEngineer()
        self.features = [
            'video_count', 'hour_sin', 'hour_cos',
            'kw_length', 'has_number', 'is_work_time'
        ]
        self.target = 'hot_value'

    def prepare_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """准备训练数据"""
        df = self.feature_eng.prepare_features(df)
        return df

    def train(self, df: pd.DataFrame) -> Dict:
        """训练模型"""
        df = self.prepare_data(df)

        # 过滤有效数据
        model_df = df[self.features + [self.target]].dropna()

        if len(model_df) < 10:
            logger.warning("数据量不足，无法训练模型")
            return {'error': 'Insufficient data'}

        X = model_df[self.features]
        y = model_df[self.target]

        # 对热度取对数（处理右偏分布）
        y_log = np.log1p(y)

        X_train, X_test, y_train, y_test = train_test_split(
            X, y_log, test_size=0.2, random_state=42
        )

        # 选择模型
        if self.model_type == 'rf':
            self.model = RandomForestRegressor(
                n_estimators=100,
                max_depth=10,
                random_state=42,
                n_jobs=-1
            )
        else:
            self.model = GradientBoostingRegressor(
                n_estimators=100,
                max_depth=6,
                random_state=42
            )

        self.model.fit(X_train, y_train)

        # 评估
        y_pred_log = self.model.predict(X_test)
        y_pred = np.expm1(y_pred_log)  # 转回原始尺度
        y_test_orig = np.expm1(y_test)

        mae = mean_absolute_error(y_test_orig, y_pred)
        r2 = r2_score(y_test_orig, y_pred)

        # 特征重要性
        importance = dict(zip(self.features, self.model.feature_importances_))

        results = {
            'mae': mae,
            'r2': r2,
            'feature_importance': importance,
            'test_samples': len(y_test)
        }

        logger.info(f"模型训练完成，MAE: {mae:,.0f}, R²: {r2:.3f}")
        return results

    def predict(self, df: pd.DataFrame) -> pd.DataFrame:
        """预测热度"""
        if self.model is None:
            raise ValueError("模型尚未训练")

        df = self.prepare_data(df)
        X = df[self.features].fillna(0)

        # 预测对数值并转回
        pred_log = self.model.predict(X)
        df['predicted_heat'] = np.expm1(pred_log)
        df['prediction_error'] = df['predicted_heat'] - df['hot_value']

        return df

    def find_potential_hits(self, df: pd.DataFrame) -> pd.DataFrame:
        """找出可能爆火的事件（预测值远高于当前值）"""
        df_pred = self.predict(df)

        # 计算潜力指数
        df_pred['potential_score'] = (
                df_pred['predicted_heat'] / (df_pred['hot_value'] + 1) - 1
        )

        # 筛选高潜力事件（当前中低热度但预测高热度）
        potential = df_pred[
            (df_pred['hot_value'] < df_pred['hot_value'].quantile(0.7)) &
            (df_pred['predicted_heat'] > df_pred['predicted_heat'].quantile(0.8))
            ].sort_values('potential_score', ascending=False)

        return potential.head(10)