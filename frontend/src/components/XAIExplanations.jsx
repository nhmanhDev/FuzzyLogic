import React, { useState, useEffect } from 'react'
import Plot from 'react-plotly.js'
import './XAIExplanations.css'

const XAIExplanations = ({ explanations }) => {
    const [activeTab, setActiveTab] = useState('shap')

    const renderShapChart = () => {
        if (!explanations.shap || explanations.shap.error || !explanations.shap.top_features) {
            return (
                <div className="error-message">
                    <strong>Lỗi SHAP:</strong> {explanations.shap?.error || 'Không có dữ liệu'}
                </div>
            )
        }

        const shapFeatures = Object.entries(explanations.shap.top_features)
            .sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))
            .slice(0, 15)

        return (
            <div className="explanation-content">
                <div className="explanation-intro">
                    <h3>📊 Giải thích SHAP Values</h3>
                    <p className="explanation-text">
                        <strong>SHAP (SHapley Additive exPlanations)</strong> là một phương pháp giải thích dựa trên lý thuyết trò chơi,
                        cho biết <strong>đóng góp của từng feature</strong> vào kết quả dự đoán của model.
                    </p>
                    <ul className="explanation-list">
                        <li><strong>Giá trị dương (màu đỏ):</strong> Feature này <strong>tăng rủi ro</strong> - làm tăng khả năng dự đoán "Bad Risk"</li>
                        <li><strong>Giá trị âm (màu xanh):</strong> Feature này <strong>giảm rủi ro</strong> - làm giảm khả năng dự đoán "Bad Risk"</li>
                        <li><strong>Độ lớn của giá trị:</strong> Càng lớn (dương hoặc âm) thì ảnh hưởng càng mạnh đến kết quả</li>
                        <li><strong>Ví dụ:</strong> Nếu SHAP value = 0.0570, feature này làm tăng xác suất "Bad Risk" thêm 5.7%</li>
                    </ul>
                </div>
                <div className="chart-container" style={{ minHeight: `${Math.min(Math.max(400, shapFeatures.length * 35 + 150), 800)}px` }}>
                    <Plot
                        data={[{
                            x: shapFeatures.map(f => f[1]),
                            y: shapFeatures.map(f => f[0]),
                            type: 'bar',
                            orientation: 'h',
                            marker: {
                                color: shapFeatures.map(f => f[1] > 0 ? '#ef4444' : '#10b981'),
                                line: {
                                    color: 'rgba(0,0,0,0.1)',
                                    width: 1
                                }
                            },
                            text: shapFeatures.map(f => f[1].toFixed(4)),
                            textposition: 'outside'
                        }]}
                        layout={{
                            title: {
                                text: 'SHAP Feature Importance',
                                font: { size: 18, color: '#1e293b' }
                            },
                            xaxis: {
                                title: 'SHAP Value',
                                gridcolor: '#e2e8f0'
                            },
                            yaxis: {
                                title: 'Features',
                                gridcolor: '#e2e8f0',
                                automargin: true
                            },
                            height: Math.min(Math.max(400, shapFeatures.length * 35 + 150), 800),
                            margin: { l: 220, r: 100, t: 80, b: 80 },
                            plot_bgcolor: 'rgba(0,0,0,0)',
                            paper_bgcolor: 'rgba(0,0,0,0)',
                            autosize: true
                        }}
                        config={{ displayModeBar: false }}
                    />
                </div>

                <div className="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th>#</th>
                                <th>Feature</th>
                                <th>SHAP Value</th>
                                <th>Impact</th>
                            </tr>
                        </thead>
                        <tbody>
                            {shapFeatures.map((f, idx) => (
                                <tr key={idx}>
                                    <td>{idx + 1}</td>
                                    <td><strong>{f[0]}</strong></td>
                                    <td style={{ color: f[1] > 0 ? '#ef4444' : '#10b981', fontWeight: 600 }}>
                                        {f[1] > 0 ? '+' : ''}{f[1].toFixed(4)}
                                    </td>
                                    <td>
                                        <span style={{ color: f[1] > 0 ? '#ef4444' : '#10b981' }}>
                                            {f[1] > 0 ? '🔴 Tăng rủi ro' : '🟢 Giảm rủi ro'}
                                        </span>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>
        )
    }

    const renderLimeChart = () => {
        if (!explanations.lime || explanations.lime.error || !explanations.lime.top_features) {
            return (
                <div className="error-message">
                    <strong>Lỗi LIME:</strong> {explanations.lime?.error || 'Không có dữ liệu'}
                </div>
            )
        }

        const limeFeatures = Object.entries(explanations.lime.top_features)
            .sort((a, b) => Math.abs(b[1]) - Math.abs(a[1]))
            .slice(0, 15)

        return (
            <div className="explanation-content">
                <div className="explanation-intro">
                    <h3>📊 Giải thích LIME Values</h3>
                    <p className="explanation-text">
                        <strong>LIME (Local Interpretable Model-agnostic Explanations)</strong> giải thích dự đoán bằng cách
                        tạo một <strong>mô hình đơn giản xung quanh điểm dữ liệu cụ thể</strong> này.
                    </p>
                    <ul className="explanation-list">
                        <li><strong>Giá trị dương (màu đỏ):</strong> Feature này <strong>ủng hộ dự đoán "Bad Risk"</strong> trong trường hợp này</li>
                        <li><strong>Giá trị âm (màu xanh):</strong> Feature này <strong>ủng hộ dự đoán "Good Risk"</strong> trong trường hợp này</li>
                        <li><strong>Khác với SHAP:</strong> LIME tập trung vào <strong>giải thích local</strong> (cho một prediction cụ thể),
                            trong khi SHAP giải thích toàn cục (cho toàn bộ model)</li>
                        <li><strong>Ví dụ:</strong> Nếu LIME value = 0.0570, feature này góp phần làm model dự đoán "Bad Risk" cho trường hợp này</li>
                    </ul>
                </div>
                <div className="chart-container" style={{ minHeight: `${Math.min(Math.max(400, limeFeatures.length * 35 + 150), 800)}px` }}>
                    <Plot
                        data={[{
                            x: limeFeatures.map(f => f[1]),
                            y: limeFeatures.map(f => f[0]),
                            type: 'bar',
                            orientation: 'h',
                            marker: {
                                color: limeFeatures.map(f => f[1] > 0 ? '#ef4444' : '#10b981'),
                                line: {
                                    color: 'rgba(0,0,0,0.1)',
                                    width: 1
                                }
                            },
                            text: limeFeatures.map(f => f[1].toFixed(4)),
                            textposition: 'outside'
                        }]}
                        layout={{
                            title: {
                                text: 'LIME Feature Importance',
                                font: { size: 18, color: '#1e293b' }
                            },
                            xaxis: {
                                title: 'LIME Value',
                                gridcolor: '#e2e8f0'
                            },
                            yaxis: {
                                title: 'Features',
                                gridcolor: '#e2e8f0',
                                automargin: true
                            },
                            height: Math.min(Math.max(400, limeFeatures.length * 35 + 150), 800),
                            margin: { l: 220, r: 100, t: 80, b: 80 },
                            plot_bgcolor: 'rgba(0,0,0,0)',
                            paper_bgcolor: 'rgba(0,0,0,0)',
                            autosize: true
                        }}
                        config={{ displayModeBar: false }}
                    />
                </div>

                <div className="table-container">
                    <table>
                        <thead>
                            <tr>
                                <th>#</th>
                                <th>Feature</th>
                                <th>LIME Value</th>
                                <th>Impact</th>
                            </tr>
                        </thead>
                        <tbody>
                            {limeFeatures.map((f, idx) => (
                                <tr key={idx}>
                                    <td>{idx + 1}</td>
                                    <td><strong>{f[0]}</strong></td>
                                    <td style={{ color: f[1] > 0 ? '#ef4444' : '#10b981', fontWeight: 600 }}>
                                        {f[1] > 0 ? '+' : ''}{f[1].toFixed(4)}
                                    </td>
                                    <td>
                                        <span style={{ color: f[1] > 0 ? '#ef4444' : '#10b981' }}>
                                            {f[1] > 0 ? '🔴 Tăng rủi ro' : '🟢 Giảm rủi ro'}
                                        </span>
                                    </td>
                                </tr>
                            ))}
                        </tbody>
                    </table>
                </div>
            </div>
        )
    }

    const renderCompare = () => {
        if (!explanations.shap || !explanations.lime ||
            explanations.shap.error || explanations.lime.error) {
            return (
                <div className="info-message">
                    Không thể so sánh do thiếu dữ liệu từ một trong hai phương pháp.
                </div>
            )
        }

        const shapFeatures = new Set(Object.keys(explanations.shap.top_features || {}))
        const limeFeatures = new Set(Object.keys(explanations.lime.top_features || {}))
        const common = [...shapFeatures].filter(f => limeFeatures.has(f))

        return (
            <div className="explanation-content">
                <div className="compare-content">
                    <p><strong>Số features chung quan trọng:</strong> {common.length}</p>
                    {common.length > 0 && (
                        <>
                            <h4>Features quan trọng theo cả hai phương pháp:</h4>
                            <ul>
                                {common.slice(0, 10).map((f, idx) => (
                                    <li key={idx}>{f}</li>
                                ))}
                            </ul>
                        </>
                    )}
                </div>
            </div>
        )
    }

    return (
        <div className="xai-explanations">
            <div className="tabs">
                <button
                    className={`tab-btn ${activeTab === 'shap' ? 'active' : ''}`}
                    onClick={() => setActiveTab('shap')}
                >
                    SHAP
                </button>
                <button
                    className={`tab-btn ${activeTab === 'lime' ? 'active' : ''}`}
                    onClick={() => setActiveTab('lime')}
                >
                    LIME
                </button>
                <button
                    className={`tab-btn ${activeTab === 'compare' ? 'active' : ''}`}
                    onClick={() => setActiveTab('compare')}
                >
                    So sánh
                </button>
            </div>

            <div className="tab-content-wrapper">
                {activeTab === 'shap' && renderShapChart()}
                {activeTab === 'lime' && renderLimeChart()}
                {activeTab === 'compare' && renderCompare()}
            </div>
        </div>
    )
}

export default XAIExplanations

