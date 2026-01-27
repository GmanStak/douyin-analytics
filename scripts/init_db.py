#!/usr/bin/env python3
"""
初始化数据库脚本
"""
import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

from src.database.connection import DatabaseManager

def main():
    print("🚀 初始化数据库...")
    db = DatabaseManager()
    print("✅ 数据库初始化完成")
    print(f"数据库位置: {db.db_path}")

if __name__ == '__main__':
    main()