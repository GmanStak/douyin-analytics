# 🔥 抖音热度分析系统

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![GitHub Stars](https://img.shields.io/github/stars/yourusername/douyin-analytics?style=social)](https://github.com/yourusername/douyin-analytics/stargazers)

[English](README.md) | [中文](README_CN.md)

&gt; 生产级的抖音热门事件数据分析系统，支持实时采集、机器学习预测和自动化报告
## 📊 项目架构
```bash
douyin_analytics/
├── 📂 config/                    # 配置文件目录
│   ├── settings.py              # 全局配置
│   ├── logging_config.py        # 日志配置
│   └── api_keys.ini            # API密钥（gitignore）
├── 📂 data/                      # 数据存储（按类型分离）
│   ├── 📂 raw/                  # 原始CSV数据
│   │   └── .gitkeep
│   ├── 📂 processed/            # 清洗后数据
│   │   └── .gitkeep
│   └── 📂 db/                   # SQLite数据库文件
│       └── douyin.db
├── 📂 src/                       # 源代码（按功能模块化）
│   ├── __init__.py
│   ├── 📂 crawler/              # Day1: 数据采集层
│   │   ├── __init__.py
│   │   ├── base_crawler.py      # 基础爬虫类
│   │   ├── douyin_api.py        # 抖音API接口
│   │   └── scheduler.py         # 定时任务
│   ├── 📂 database/             # Day2: 数据存储层
│   │   ├── __init__.py
│   │   ├── connection.py        # 数据库连接管理
│   │   ├── models.py           # 数据模型定义
│   │   └── warehouse.py         # 数据仓库操作
│   ├── 📂 analysis/             # Day3-4: 分析层
│   │   ├── __init__.py
│   │   ├── eda.py              # 探索性分析
│   │   ├── visualizer.py        # 可视化生成器
│   │   └── reporter.py          # 报告生成
│   ├── 📂 nlp/                  # Day5: 文本挖掘层
│   │   ├── __init__.py
│   │   ├── segmenter.py         # 分词处理
│   │   ├── sentiment.py         # 情感分析
│   │   └── wordcloud_gen.py     # 词云生成
│   └── 📂 ml/                   # Day6: 机器学习层
│       ├── __init__.py
│       ├── clustering.py        # 聚类分析
│       ├── predictor.py         # 热度预测
│       └── features.py          # 特征工程
├── 📂 dashboard/                 # Day7: Web看板（前后端分离）
│   ├── app.py                   # Flask主应用
│   ├── 📂 static/               # 静态资源（CSS/JS/图片分离）
│   │   ├── 📂 css/
│   │   │   ├── main.css        # 主样式
│   │   │   ├── charts.css      # 图表专用样式
│   │   │   └── responsive.css  # 响应式样式
│   │   ├── 📂 js/
│   │   │   ├── api.js          # API接口封装
│   │   │   ├── charts.js       # 图表渲染（ECharts）
│   │   │   ├── dashboard.js    # 看板逻辑
│   │   │   └── real-time.js    # 实时更新
│   │   └── 📂 images/          # 生成的分析图表
│   │       ├── trend_daily.png
│   │       ├── wordcloud.png
│   │       └── heatmap.png
│   └── 📂 templates/            # HTML模板
│       ├── base.html           # 基础模板
│       ├── index.html          # 首页看板
│       ├── analysis.html       # 深度分析页
│       └── report.html         # 报告页面
├── 📂 logs/                      # 日志文件
│   └── app.log
├── 📂 reports/                   # 自动生成的报告
│   ├── 20250127_eda_report.md
│   └── 20250127_summary.html
├── 📂 tests/                     # 单元测试
│   ├── test_crawler.py
│   ├── test_database.py
│   └── test_analysis.py
├── 📂 scripts/                   # 工具脚本
│   ├── init_db.py              # 初始化数据库
│   ├── backup.sh               # 备份脚本
│   └── run_pipeline.sh         # 一键运行
├── 📄 requirements.txt           # Python依赖
├── 📄 config.yaml               # 简易配置（可选）
├── 📄 .gitignore               # Git忽略文件
└── 📄 run.py                    # 项目主入口
```


## 🚀 快速安装

```bash
git clone https://github.com/yourusername/douyin-analytics.git
cd douyin-analytics
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
python scripts/init_db.py
python run.py all
```
访问 http://localhost:5000 查看看板
## 📁 项目特点
✅ 模块化架构（7天学习路径对应7个模块）

✅ 前后端分离的Web看板

✅ GitHub Actions自动CI/CD

✅ 自动化定时报告生成

✅ 完整的测试覆盖
## 📊 功能模块
| 模块   | 功能               | 技术                    |
| ---- | ---------------- | --------------------- |
| 数据采集 | API调用、重试机制、容错    | Requests              |
| 数据存储 | SQLite、增量更新、数据仓库 | SQLAlchemy            |
| 探索分析 | 描述统计、分布分析、相关性    | Pandas, SciPy         |
| 可视化  | 趋势图、热力图、词云       | Matplotlib, WordCloud |
| NLP  | 分词、情感分析、关键词提取    | Jieba                 |
| 机器学习 | 聚类、热度预测          | Scikit-learn          |
| 自动化  | 定时任务、Web服务       | Schedule, Flask       |

## 🛠️ 技术栈
Backend: Python 3.9+, Flask, SQLite

Data Science: Pandas, NumPy, Scikit-learn, SciPy

Visualization: Matplotlib, Seaborn, WordCloud, ECharts

NLP: Jieba (中文分词)

Scheduler: Schedule (定时任务)

CI/CD: GitHub Actions

## 📋 分析维度
描述性统计：热度分布、24小时趋势、Top N排行

聚类分析：识别高热度低参与、低热度高参与等不同模式

情感分析：判断热门事件的正面/负面倾向

预测模型：基于当前特征预测事件热度发展趋势

潜力挖掘：发现可能成为爆款的内容
## 🎯 使用场景
内容创作者：了解平台热点，把握创作方向

运营人员：监测品牌舆情，追踪话题传播

数据分析师：研究短视频平台传播规律

研究人员：社交媒体趋势分析
## 📚 学习路径
本项目也是一份完整的数据分析学习教程：

Day 1: 数据采集与API开发

Day 2: 数据工程与清洗

Day 3: 探索性数据分析 (EDA)

Day 4: 数据可视化

Day 5: 文本挖掘与NLP

Day 6: 机器学习建模

Day 7: 自动化与部署

## 🤝 贡献指南
欢迎提交Issue和PR！请查看 CONTRIBUTING.md 了解详情。

Fork 本项目

创建你的 Feature Branch (git checkout -b feature/AmazingFeature)

提交更改 (git commit -m 'Add some AmazingFeature')

推送到 Branch (git push origin feature/AmazingFeature)

打开一个 Pull Request
## 📝 License
本项目基于 MIT License 开源 - 查看 LICENSE 文件了解详情。
## 🙏 致谢
XXAPI 提供的热榜数据接口

Jieba 中文分词库

Flask Web框架

<p align="center">
  Made with ❤️ by <a href="https://github.com/yourusername">GS</a>
</p>
```
