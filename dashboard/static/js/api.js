/**
 * API接口封装
 */

const API_BASE = '/api';

class DouyinAPI {
    // 获取汇总统计
    static async getSummary() {
        try {
            const response = await fetch(`${API_BASE}/summary`);
            return await response.json();
        } catch (error) {
            console.error('获取汇总数据失败:', error);
            return null;
        }
    }

    // 获取Top10列表
    static async getTop10() {
        try {
            const response = await fetch(`${API_BASE}/top10`);
            return await response.json();
        } catch (error) {
            console.error('获取Top10失败:', error);
            return [];
        }
    }

    // 获取历史趋势
    static async getTrends(hours = 24) {
        try {
            // 如果后端有提供趋势API，可以取消注释
            // const response = await fetch(`${API_BASE}/trends?hours=${hours}`);
            // return await response.json();
            return null;
        } catch (error) {
            console.error('获取趋势失败:', error);
            return null;
        }
    }

    // 获取词云数据
    static async getWordCloud() {
        try {
            // const response = await fetch(`${API_BASE}/wordcloud`);
            // return await response.json();
            return null;
        } catch (error) {
            console.error('获取词云数据失败:', error);
            return null;
        }
    }
}

// 错误处理封装
class APIError extends Error {
    constructor(message, status) {
        super(message);
        this.status = status;
    }
}