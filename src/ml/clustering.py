"""
事件聚类分析
"""
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
import matplotlib.pyplot as plt
from pathlib import Path
from config.settings import CHART_CONFIG
from config.logging_config import logger


class EventClustering:
    """事件聚类器"""

    def __init__(self, n_clusters: int = 4):
        self.n_clusters = n_clusters
        self.model = None
        self.labels = None
        self.features = ['hot_value', 'video_count', 'hour']

    def fit(self, df: pd.DataFrame) -> np.ndarray:
        """训练聚类模型"""
        X = df[self.features].fillna(0)

        self.model = KMeans(
            n_clusters=self.n_clusters,
            random_state=42,
            n_init=10,
            max_iter=300
        )

        self.labels = self.model.fit_predict(X)

        # 计算轮廓系数
        score = silhouette_score(X, self.labels)
        logger.info(f"聚类完成，轮廓系数: {score:.3f}")

        return self.labels

    def assign_cluster_names(self, df: pd.DataFrame, labels: np.ndarray) -> pd.DataFrame:
        """为聚类分配语义化名称"""
        df = df.copy()
        df['cluster'] = labels

        # 分析每个聚类的特征
        cluster_profiles = df.groupby('cluster')[self.features].mean()

        cluster_names = {}
        for idx, row in cluster_profiles.iterrows():
            if row['hot_value'] > df['hot_value'].quantile(0.75):
                if row['video_count'] > df['video_count'].quantile(0.75):
                    name = "高热度高参与"
                else:
                    name = "高热度低参与"
            else:
                if row['video_count'] > df['video_count'].quantile(0.75):
                    name = "低热度高参与"
                else:
                    name = "普通事件"
            cluster_names[idx] = name

        df['cluster_name'] = df['cluster'].map(cluster_names)
        return df

    def plot_clusters(self, df: pd.DataFrame, labels: np.ndarray, output_path: Path):
        """可视化聚类结果"""
        from sklearn.decomposition import PCA

        X = df[self.features].fillna(0)

        # PCA降维到2D用于可视化
        pca = PCA(n_components=2)
        X_pca = pca.fit_transform(X)

        plt.figure(figsize=(12, 8))
        scatter = plt.scatter(
            X_pca[:, 0],
            X_pca[:, 1],
            c=labels,
            cmap='viridis',
            alpha=0.6,
            s=100
        )
        plt.colorbar(scatter)
        plt.title('事件聚类可视化 (PCA)', fontsize=16, fontweight='bold')
        plt.xlabel(f'第一主成分 ({pca.explained_variance_ratio_[0]:.1%}方差)')
        plt.ylabel(f'第二主成分 ({pca.explained_variance_ratio_[1]:.1%}方差)')

        # 标记聚类中心
        centers = pca.transform(self.model.cluster_centers_)
        plt.scatter(centers[:, 0], centers[:, 1], c='red', marker='x', s=200, linewidths=3)

        plt.tight_layout()
        plt.savefig(output_path)
        plt.close()

        logger.info(f"聚类可视化已保存: {output_path}")

    def find_optimal_k(self, df: pd.DataFrame, max_k: int = 6) -> int:
        """寻找最优聚类数"""
        X = df[self.features].fillna(0)

        inertias = []
        silhouettes = []

        for k in range(2, max_k + 1):
            kmeans = KMeans(n_clusters=k, random_state=42, n_init=10)
            labels = kmeans.fit_predict(X)
            inertias.append(kmeans.inertia_)
            silhouettes.append(silhouette_score(X, labels))

        # 绘制肘部法则和轮廓系数
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

        ax1.plot(range(2, max_k + 1), inertias, 'bo-')
        ax1.set_xlabel('聚类数 (k)')
        ax1.set_ylabel('惯性 (Inertia)')
        ax1.set_title('肘部法则')
        ax1.grid(True)

        ax2.plot(range(2, max_k + 1), silhouettes, 'ro-')
        ax2.set_xlabel('聚类数 (k)')
        ax2.set_ylabel('轮廓系数')
        ax2.set_title('轮廓系数 vs K值')
        ax2.grid(True)

        output_path = Path(CHART_CONFIG["output_dir"]) / "cluster_evaluation.png"
        plt.tight_layout()
        plt.savefig(output_path)
        plt.close()

        # 返回轮廓系数最高的k
        optimal_k = silhouettes.index(max(silhouettes)) + 2
        return optimal_k