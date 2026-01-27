/**
 * 图表初始化（使用ECharts）
 */

class ChartManager {
    constructor() {
        this.charts = {};
        this.init();
    }

    init() {
        // 如果页面包含图表容器，初始化
        if (document.getElementById('main-chart')) {
            this.initMainChart();
        }
        if (document.getElementById('heatmap-chart')) {
            this.initHeatmap();
        }
    }

    // 初始化主图表（趋势图）
    initMainChart(data = null) {
        const chartDom = document.getElementById('main-chart');
        const myChart = echarts.init(chartDom);

        const option = {
            title: {
                text: '热度趋势变化',
                left: 'center'
            },
            tooltip: {
                trigger: 'axis',
                axisPointer: {
                    type: 'cross'
                }
            },
            xAxis: {
                type: 'category',
                data: data ? data.times : ['00:00', '04:00', '08:00', '12:00', '16:00', '20:00'],
                axisLabel: {
                    rotate: 45
                }
            },
            yAxis: {
                type: 'value',
                name: '热度值',
                axisLabel: {
                    formatter: function(value) {
                        if (value >= 10000) {
                            return (value / 10000) + '万';
                        }
                        return value;
                    }
                }
            },
            series: [
                {
                    data: data ? data.values : [820, 932, 901, 934, 1290, 1330],
                    type: 'line',
                    smooth: true,
                    areaStyle: {
                        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
                            { offset: 0, color: 'rgba(255, 107, 107, 0.5)' },
                            { offset: 1, color: 'rgba(255, 107, 107, 0.1)' }
                        ])
                    },
                    itemStyle: {
                        color: '#FF6B6B'
                    }
                }
            ]
        };

        myChart.setOption(option);
        this.charts['main'] = myChart;

        // 响应式
        window.addEventListener('resize', () => myChart.resize());
    }

    // 初始化热力图
    initHeatmap() {
        // 简化版热力图，实际应从后端获取数据
        const chartDom = document.getElementById('heatmap-chart');
        if (!chartDom) return;

        const myChart = echarts.init(chartDom);
        const hours = ['12a', '1a', '2a', '3a', '4a', '5a', '6a', '7a', '8a', '9a', '10a', '11a',
                       '12p', '1p', '2p', '3p', '4p', '5p', '6p', '7p', '8p', '9p', '10p', '11p'];
        const days = ['周一', '周二', '周三', '周四', '周五', '周六', '周日'];

        const data = [];
for (let i = 0; i < 7; i++) {
    for (let j = 0; j < 24; j++) {
        data.push([i, j, Math.floor(Math.random() * 1000)]);
    }
}

        const option = {
            tooltip: {
                position: 'top'
            },
            grid: {
                height: '50%',
                top: '10%'
            },
            xAxis: {
                type: 'category',
                data: hours,
                splitArea: {
                    show: true
                }
            },
            yAxis: {
                type: 'category',
                data: days,
                splitArea: {
                    show: true
                }
            },
            visualMap: {
                min: 0,
                max: 1000,
                calculable: true,
                orient: 'horizontal',
                left: 'center',
                bottom: '15%',
                inRange: {
                    color: ['#e0f3f8', '#abd9e9', '#74add1', '#4575b4']
                }
            },
            series: [{
                name: '活跃度',
                type: 'heatmap',
                data: data,
                label: {
                    show: false
                },
                emphasis: {
                    itemStyle: {
                        shadowBlur: 10,
                        shadowColor: 'rgba(0, 0, 0, 0.5)'
                    }
                }
            }]
        };

        myChart.setOption(option);
        this.charts['heatmap'] = myChart;
    }

    // 更新图表数据
    updateChart(chartId, newData) {
        if (this.charts[chartId]) {
            this.charts[chartId].setOption({
                series: [{
                    data: newData
                }]
            });
        }
    }

    // 销毁所有图表
    dispose() {
        Object.values(this.charts).forEach(chart => chart.dispose());
        this.charts = {};
    }
}