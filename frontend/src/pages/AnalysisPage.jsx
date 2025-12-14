import React from 'react'
import { useQuery } from '@tanstack/react-query'
import axios from 'axios'
import Plot from 'react-plotly.js'
import './AnalysisPage.css'

const AnalysisPage = () => {
    const { data: stats, isLoading } = useQuery({
        queryKey: ['data-stats'],
        queryFn: async () => {
            const response = await axios.get('/api/data/stats')
            return response.data
        }
    })

    if (isLoading) {
        return <div className="loading">Đang tải dữ liệu...</div>
    }

    if (!stats) {
        return <div className="error">Không thể tải dữ liệu</div>
    }

    return (
        <div className="analysis-page">
            <div className="card">
                <h2>Phân tích Dữ liệu</h2>
                <div className="stats-grid">
                    <div className="stat-card">
                        <div className="stat-value">{stats.total_samples}</div>
                        <div className="stat-label">Tổng số mẫu</div>
                    </div>
                    <div className="stat-card">
                        <div className="stat-value">{stats.total_features}</div>
                        <div className="stat-label">Số features</div>
                    </div>
                    <div className="stat-card">
                        <div className="stat-value">{stats.good_risk}</div>
                        <div className="stat-label">Good Risk</div>
                    </div>
                    <div className="stat-card">
                        <div className="stat-value">{stats.bad_risk}</div>
                        <div className="stat-label">Bad Risk</div>
                    </div>
                </div>

                <div className="chart-container">
                    <Plot
                        data={[{
                            values: [stats.good_risk, stats.bad_risk],
                            labels: ['Good Risk', 'Bad Risk'],
                            type: 'pie',
                            marker: {
                                colors: ['#10b981', '#ef4444']
                            }
                        }]}
                        layout={{
                            title: 'Phân bố Risk',
                            height: 400,
                            margin: { l: 50, r: 50, t: 50, b: 50 }
                        }}
                        config={{ displayModeBar: false }}
                    />
                </div>
            </div>
        </div>
    )
}

export default AnalysisPage

