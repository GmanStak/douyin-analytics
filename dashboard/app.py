"""
Flask Web看板应用
"""
from flask import Flask, render_template, jsonify
import sqlite3
import pandas as pd
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))
from src.database.connection import DatabaseManager
from datetime import datetime

app = Flask(__name__)
db = DatabaseManager()


@app.route('/')
def index():
    """首页看板"""
    return render_template('index.html')


@app.route('/api/summary')
def api_summary():
    """API：数据汇总"""
    stats = db.query_to_dataframe("""
        SELECT 
            COUNT(*) as total_events,
            COUNT(DISTINCT keyword) as unique_keywords,
            AVG(hot_value) as avg_heat,
            MAX(hot_value) as max_heat,
            SUM(CASE WHEN is_viral=1 THEN 1 ELSE 0 END) as viral_count
        FROM hot_events
        WHERE date = date('now')
    """).iloc[0]

    return jsonify({
        'total_events': int(stats['total_events']),
        'unique_keywords': int(stats['unique_keywords']),
        'avg_heat': float(stats['avg_heat']),
        'max_heat': float(stats['max_heat']),
        'viral_count': int(stats['viral_count']),
        'update_time': datetime.now().isoformat()
    })


@app.route('/api/top10')
def api_top10():
    """API：Top10列表"""
    df = db.query_to_dataframe("""
        SELECT rank, keyword, hot_value, video_count, heat_per_video
        FROM hot_events
        WHERE date = date('now')
        ORDER BY hot_value DESC
        LIMIT 10
    """)
    return jsonify(df.to_dict(orient='records'))


if __name__ == '__main__':
    print("启动看板服务：http://localhost:5000")
    app.run(debug=True, port=5000, host='0.0.0.0')