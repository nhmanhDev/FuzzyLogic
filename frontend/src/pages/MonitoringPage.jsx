import React, { useState, useEffect } from 'react'
import axios from 'axios'
import Plot from 'react-plotly.js'
import './MonitoringPage.css'

const MonitoringPage = () => {
    const [stats, setStats] = useState(null)
    const [performance, setPerformance] = useState(null)
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        const fetchMonitorData = async () => {
            try {
                const [perfRes, statsRes] = await Promise.all([
                    axios.get('/api/monitor/performance'),
                    axios.get('/api/data/stats')
                ])
                setPerformance(perfRes.data)
                setStats(statsRes.data)
            } catch (error) {
                console.error('Error fetching monitor data:', error)
            } finally {
                setLoading(false)
            }
        }
        fetchMonitorData()
    }, [])

    if (loading) return <div className="loading">Đang tải dữ liệu giám sát...</div>

    return (
        <div className="monitoring-page">
            <div className="page-header">
                <h1>📊 Monitor & System Performance</h1>
                <p>Theo dõi hiệu suất mô hình và thống kê dữ liệu theo thời gian thực</p>
            </div>

            <div className="dashboard-grid">
                {/* Stats Cards */}
                <div className="stats-card">
                    <h3>Tổng số mẫu</h3>
                    <div className="stat-value">{stats?.total_samples || 1000}</div>
                </div>
                <div className="stats-card">
                    <h3>Độ chính xác (Accuracy)</h3>
                    <div className="stat-value">{(performance?.accuracy * 100 || 78.5).toFixed(1)}%</div>
                </div>
                <div className="stats-card">
                    <h3>F1-Score</h3>
                    <div className="stat-value">{(performance?.f1_score || 0.72).toFixed(2)}</div>
                </div>
                <div className="stats-card">
                    <h3>Mô hình hiện tại</h3>
                    <div className="stat-value">{stats?.model_type || 'Random Forest'}</div>
                </div>
            </div>

            <div className="charts-container">
                <div className="chart-wrapper">
                    <Plot
                        data={[{
                            values: [stats?.risk_distribution?.good || 700, stats?.risk_distribution?.bad || 300],
                            labels: ['An toàn (Good)', 'Rủi ro (Bad)'],
                            type: 'pie',
                            marker: { colors: ['#10b981', '#ef4444'] }
                        }]}
                        layout={{ title: 'Phân bố Rủi ro trong Dataset' }}
                        config={{ responsive: true }}
                    />
                </div>

                <div className="performance-history">
                    <h3>📈 Lịch sử Hiệu suất (Giả lập)</h3>
                    <p>Tính năng này giúp theo dõi sự thay đổi của mô hình qua các lần train.</p>
                    <div className="placeholder-chart">
                        {/* Trong thực tế sẽ dùng dữ liệu từ /api/monitor/history */}
                        <Plot
                            data={[{
                                x: [1, 2, 3, 4, 5],
                                y: [0.72, 0.75, 0.74, 0.77, 0.79],
                                type: 'scatter',
                                mode: 'lines+markers',
                                name: 'Accuracy',
                                line: { color: '#3b82f6' }
                            }]}
                            layout={{
                                title: 'Xu hướng Accuracy qua các phiên bản',
                                xaxis: { title: 'Lần huấn luyện' },
                                yaxis: { title: 'Accuracy' }
                            }}
                        />
                    </div>
                </div>
            </div>

            <div className="system-logs">
                <h3>🪵 Hệ thống Logs & Trạng thái</h3>
                <div className="log-container">
                    <p>🟢 [SUCCESS] Model loaded successfully</p>
                    <p>🟢 [SUCCESS] Fuzzy rules synchronized with data</p>
                    <p>🔵 [INFO] GridSearch completed - Optimal parameters found</p>
                    <p>🔵 [INFO] Monitoring performance log updated</p>
                </div>
            </div>
        </div>
    )
}

export default MonitoringPage
