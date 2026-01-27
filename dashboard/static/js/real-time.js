/**
 * 实时更新功能
 */

class RealTimeUpdater {
    constructor(interval = 60000) { // 默认60秒更新
        this.interval = interval;
        this.timer = null;
        this.isRunning = false;
        this.lastUpdateTime = null;
    }

    start(callback) {
        if (this.isRunning) return;

        this.isRunning = true;
        this.callback = callback;

        // 立即执行一次
        this.tick();

        // 定时执行
        this.timer = setInterval(() => this.tick(), this.interval);

        console.log(`实时更新已启动，间隔: ${this.interval/1000}秒`);
    }

    async tick() {
        try {
            await this.callback();
            this.lastUpdateTime = new Date();
            this.updateIndicator();
        } catch (error) {
            console.error('更新失败:', error);
        }
    }

    stop() {
        if (this.timer) {
            clearInterval(this.timer);
            this.timer = null;
            this.isRunning = false;
            console.log('实时更新已停止');
        }
    }

    updateIndicator() {
        const indicator = document.querySelector('.update-time');
        if (indicator && this.lastUpdateTime) {
            indicator.textContent = `上次更新: ${this.lastUpdateTime.toLocaleTimeString()}`;
        }
    }

    // 智能更新（页面可见时才更新）
    initSmartUpdate(callback) {
        document.addEventListener('visibilitychange', () => {
            if (document.hidden) {
                this.stop();
                console.log('页面不可见，暂停更新');
            } else {
                this.start(callback);
                console.log('页面可见，恢复更新');
            }
        });

        this.start(callback);
    }
}

// WebSocket支持（如需实时推送）
class RealTimeSocket {
    constructor(url) {
        this.url = url;
        this.ws = null;
        this.reconnectAttempts = 0;
        this.maxReconnectAttempts = 5;
    }

    connect() {
        try {
            this.ws = new WebSocket(this.url);

            this.ws.onopen = () => {
                console.log('WebSocket连接已建立');
                this.reconnectAttempts = 0;
            };

            this.ws.onmessage = (event) => {
                const data = JSON.parse(event.data);
                console.log('收到实时数据:', data);
                // 触发更新事件
                window.dispatchEvent(new CustomEvent('realtime-data', { detail: data }));
            };

            this.ws.onclose = () => {
                if (this.reconnectAttempts < this.maxReconnectAttempts) {
                    setTimeout(() => this.connect(), 5000 * (this.reconnectAttempts + 1));
                    this.reconnectAttempts++;
                }
            };

            this.ws.onerror = (error) => {
                console.error('WebSocket错误:', error);
            };
        } catch (error) {
            console.error('WebSocket连接失败:', error);
        }
    }

    disconnect() {
        if (this.ws) {
            this.ws.close();
        }
    }
}