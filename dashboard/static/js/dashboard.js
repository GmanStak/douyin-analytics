/**
 * 看板核心逻辑
 */
class Dashboard {
    constructor() {
        this.apiBase = '/api';
        this.init();
    }

    async init() {
        await this.loadSummary();
        await this.loadTop10();
        this.initCharts();
        this.startRealTimeUpdate();
    }

    // 加载汇总数据
    async loadSummary() {
        try {
            const response = await fetch(`${this.apiBase}/summary`);
            const data = await response.json();

            document.getElementById('total-events').textContent = data.total_events.toLocaleString();
            document.getElementById('avg-heat').textContent = Math.round(data.avg_heat).toLocaleString();
            document.getElementById('viral-count').textContent = data.viral_count;
            document.getElementById('update-time').textContent = new Date(data.update_time).toLocaleString();
        } catch (error) {
            console.error('加载汇总数据失败:', error);
        }
    }

    // 加载Top10列表
    async loadTop10() {
        try {
            const response = await fetch(`${this.apiBase}/top10`);
            const data = await response.json();

            const tbody = document.getElementById('top10-body');
            tbody.innerHTML = data.map((item, index) => `
                <tr>
                    <td><span class="rank-${index < 3 ? 'top' : ''}">#${item.rank}</span></td>
                    <td>${item.keyword}</td>
                    <td class="heat-value">${item.hot_value.toLocaleString()}</td>
                    <td>${item.video_count.toLocaleString()}</td>
                </tr>
            `).join('');
        } catch (error) {
            console.error('加载Top10失败:', error);
        }
    }

    // 初始化ECharts图表
    initCharts() {
        // 这里可以添加ECharts初始化代码
        console.log('图表初始化完成');
    }

    // 定时更新（每60秒）
    startRealTimeUpdate() {
        setInterval(() => {
            this.loadSummary();
            this.loadTop10();
        }, 60000);
    }
}

// 页面加载完成后初始化
document.addEventListener('DOMContentLoaded', () => {
    window.dashboard = new Dashboard();
});