"""
数据库连接管理
"""
import sqlite3
import pandas as pd
from contextlib import contextmanager
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))
from config.settings import DB_CONFIG


class DatabaseManager:
    """数据库管理器（单例模式）"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.init_database()
        return cls._instance

    def init_database(self):
        """初始化数据库"""
        self.db_path = DB_CONFIG["path"]
        self.db_path.parent.mkdir(parents=True, exist_ok=True)

        # 创建表结构
        with self.get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS hot_events (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    rank INTEGER,
                    keyword TEXT,
                    hot_value INTEGER,
                    video_count INTEGER,
                    event_time INTEGER,
                    fetch_time TIMESTAMP,
                    date TEXT,
                    hour INTEGER,
                    heat_per_video REAL,
                    is_viral INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)

            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_date ON hot_events(date)
            """)

            conn.execute("""
                CREATE INDEX IF NOT EXISTS idx_keyword ON hot_events(keyword)
            """)

            conn.commit()

    @contextmanager
    def get_connection(self):
        """获取数据库连接（上下文管理器）"""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def insert_events(self, df: pd.DataFrame):
        """插入事件数据（自动去重）"""
        if df.empty:
            return

        with self.get_connection() as conn:
            # 计算衍生字段
            df['heat_per_video'] = df['hot_value'] / (df['video_count'] + 1)
            df['is_viral'] = (df['heat_per_video'] > df['heat_per_video'].quantile(0.9)).astype(int)

            # 只保留必要字段，避免列不匹配
            columns = ['rank', 'keyword', 'hot_value', 'video_count',
                       'event_time', 'fetch_time', 'date', 'hour',
                       'heat_per_video', 'is_viral']

            df_to_insert = df[columns].copy()
            df_to_insert.to_sql('hot_events', conn, if_exists='append', index=False)

            # 去重：保留最新记录
            conn.execute("""
                DELETE FROM hot_events 
                WHERE id NOT IN (
                    SELECT MAX(id) 
                    FROM hot_events 
                    GROUP BY keyword, date, hour
                )
            """)

            print(f"成功插入 {len(df_to_insert)} 条记录")

    def query_to_dataframe(self, query: str, params: tuple = None) -> pd.DataFrame:
        """执行查询并返回DataFrame，支持参数化查询"""
        with self.get_connection() as conn:
            if params:
                return pd.read_sql_query(query, conn, params=params)
            return pd.read_sql_query(query, conn)