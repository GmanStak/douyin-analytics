#!/bin/bash

# 一键运行完整流程

PROJECT_DIR="$(dirname "$(cd "$(dirname "$0")" && pwd)")"
cd "$PROJECT_DIR"

echo "🚀 启动抖音热度分析流水线..."

# 1. 采集数据
echo "📡 步骤1: 数据采集..."
python -c "
import sys
sys.path.append('.')
from run import run_crawler
run_crawler()
"

# 2. 生成分析
echo "📊 步骤2: 数据分析..."
python -c "
import sys
sys.path.append('.')
from src.analysis.visualizer import ChartGenerator
viz = ChartGenerator()
viz.generate_all_charts()
"

# 3. 生成报告
echo "📄 步骤3: 生成报告..."
python -c "
import sys
sys.path.append('.')
from src.analysis.reporter import ReportGenerator
rpt = ReportGenerator()
rpt.generate_daily_report()
"

# 4. 备份数据
echo "💾 步骤4: 备份数据..."
./scripts/backup.sh

echo "✅ 流水线执行完成！"
echo "查看报告: reports/daily_report_$(date +%Y%m%d).html"
echo "启动看板: python run.py dashboard"