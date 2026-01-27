#!/bin/bash

# 备份脚本
# 用法: ./backup.sh

PROJECT_DIR = "$(dirname "$(cd "$(dirname "$0")" & & pwd)
")"
BACKUP_DIR = "$PROJECT_DIR/data/backup"
DB_FILE = "$PROJECT_DIR/data/db/douyin.db"
DATE =$(date +%Y %m %d_ %H %M %S)

mkdir - p
"$BACKUP_DIR"

if [-f "$DB_FILE"]; then
cp
"$DB_FILE" "$BACKUP_DIR/douyin_${DATE}.db"
echo
"✅ 备份完成: $BACKUP_DIR/douyin_${DATE}.db"

# 保留最近10个备份
ls - t
"$BACKUP_DIR" / douyin_ *.db | tail - n + 11 | xargs - r
rm
echo
"🧹 已清理旧备份，保留最近10个"
else
echo
"❌ 数据库文件不存在: $DB_FILE"
exit
1
fi