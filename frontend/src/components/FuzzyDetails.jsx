import React, { useEffect, useRef } from 'react'
import Plotly from 'plotly.js-dist'
import './FuzzyDetails.css'

const FuzzyDetails = ({ fuzzy }) => {
    const ageChartRef = useRef(null)
    const creditChartRef = useRef(null)
    const durationChartRef = useRef(null)

    useEffect(() => {
        // Render Age Chart
        if (fuzzy.membership_values?.age && ageChartRef.current) {
            const ageEntries = Object.entries(fuzzy.membership_values.age)
                .sort((a, b) => b[1] - a[1])

            Plotly.newPlot(ageChartRef.current, [{
                x: ageEntries.map(e => e[0].charAt(0).toUpperCase() + e[0].slice(1)),
                y: ageEntries.map(e => e[1] * 100),
                type: 'bar',
                marker: {
                    color: ageEntries.map(e => {
                        const val = e[1]
                        if (val > 0.6) return '#ef4444'
                        if (val > 0.3) return '#f59e0b'
                        return '#10b981'
                    }),
                    line: {
                        color: 'rgba(0,0,0,0.1)',
                        width: 1
                    }
                },
                text: ageEntries.map(e => (e[1] * 100).toFixed(1) + '%'),
                textposition: 'outside'
            }], {
                title: 'Age Membership Distribution',
                yaxis: { title: 'Membership (%)', range: [0, 100] },
                xaxis: { title: 'Age Category' },
                height: 200,
                margin: { l: 50, r: 50, t: 40, b: 50 },
                plot_bgcolor: 'rgba(0,0,0,0)',
                paper_bgcolor: 'rgba(0,0,0,0)'
            })
        }

        // Render Credit Chart
        if (fuzzy.membership_values?.credit_amount && creditChartRef.current) {
            const creditEntries = Object.entries(fuzzy.membership_values.credit_amount)
                .sort((a, b) => b[1] - a[1])

            Plotly.newPlot(creditChartRef.current, [{
                x: creditEntries.map(e => e[0].charAt(0).toUpperCase() + e[0].slice(1)),
                y: creditEntries.map(e => e[1] * 100),
                type: 'bar',
                marker: {
                    color: creditEntries.map(e => {
                        const val = e[1]
                        if (val > 0.6) return '#ef4444'
                        if (val > 0.3) return '#f59e0b'
                        return '#10b981'
                    }),
                    line: {
                        color: 'rgba(0,0,0,0.1)',
                        width: 1
                    }
                },
                text: creditEntries.map(e => (e[1] * 100).toFixed(1) + '%'),
                textposition: 'outside'
            }], {
                title: 'Credit Amount Membership Distribution',
                yaxis: { title: 'Membership (%)', range: [0, 100] },
                xaxis: { title: 'Credit Amount Category' },
                height: 200,
                margin: { l: 50, r: 50, t: 40, b: 50 },
                plot_bgcolor: 'rgba(0,0,0,0)',
                paper_bgcolor: 'rgba(0,0,0,0)'
            })
        }

        // Render Duration Chart
        if (fuzzy.membership_values?.duration && durationChartRef.current) {
            const durationEntries = Object.entries(fuzzy.membership_values.duration)
                .sort((a, b) => b[1] - a[1])

            Plotly.newPlot(durationChartRef.current, [{
                x: durationEntries.map(e => e[0].charAt(0).toUpperCase() + e[0].slice(1)),
                y: durationEntries.map(e => e[1] * 100),
                type: 'bar',
                marker: {
                    color: durationEntries.map(e => {
                        const val = e[1]
                        if (val > 0.6) return '#ef4444'
                        if (val > 0.3) return '#f59e0b'
                        return '#10b981'
                    }),
                    line: {
                        color: 'rgba(0,0,0,0.1)',
                        width: 1
                    }
                },
                text: durationEntries.map(e => (e[1] * 100).toFixed(1) + '%'),
                textposition: 'outside'
            }], {
                title: 'Duration Membership Distribution',
                yaxis: { title: 'Membership (%)', range: [0, 100] },
                xaxis: { title: 'Duration Category' },
                height: 200,
                margin: { l: 50, r: 50, t: 40, b: 50 },
                plot_bgcolor: 'rgba(0,0,0,0)',
                paper_bgcolor: 'rgba(0,0,0,0)'
            })
        }
    }, [fuzzy])

    if (!fuzzy.membership_values || Object.keys(fuzzy.membership_values).length === 0) {
        return (
            <div className="info-message">
                <strong>Thông tin:</strong> Membership values không có sẵn.
            </div>
        )
    }

    return (
        <div className="fuzzy-details">
            <div className="fuzzy-section" style={{ gridColumn: '1 / -1' }}>
                <h4>📊 Membership Values (Giá trị Thuộc tính)</h4>
                <p style={{ color: 'var(--text-secondary)', marginBottom: '20px' }}>
                    Các giá trị membership cho thấy mức độ thuộc về của từng biến đầu vào vào các tập mờ.
                </p>

                <div className="membership-cards-container">
                    {fuzzy.membership_values.age && (
                        <div className="membership-card">
                            <h5>👤 Tuổi (Age)</h5>
                            {Object.entries(fuzzy.membership_values.age)
                                .sort((a, b) => b[1] - a[1])
                                .map(([key, value]) => (
                                    <div key={key}>
                                        <div className="membership-item">
                                            <span className="membership-label">
                                                {key.charAt(0).toUpperCase() + key.slice(1)}
                                            </span>
                                            <span className="membership-value">
                                                {(value * 100).toFixed(1)}%
                                            </span>
                                        </div>
                                        <div className="membership-bar">
                                            <div
                                                className="membership-bar-fill"
                                                style={{ width: `${value * 100}%` }}
                                            />
                                        </div>
                                    </div>
                                ))}
                            <div ref={ageChartRef} style={{ marginTop: '15px', height: '200px' }} />
                        </div>
                    )}

                    {fuzzy.membership_values.credit_amount && (
                        <div className="membership-card">
                            <h5>💰 Số tiền vay (Credit Amount)</h5>
                            {Object.entries(fuzzy.membership_values.credit_amount)
                                .sort((a, b) => b[1] - a[1])
                                .map(([key, value]) => (
                                    <div key={key}>
                                        <div className="membership-item">
                                            <span className="membership-label">
                                                {key.charAt(0).toUpperCase() + key.slice(1)}
                                            </span>
                                            <span className="membership-value">
                                                {(value * 100).toFixed(1)}%
                                            </span>
                                        </div>
                                        <div className="membership-bar">
                                            <div
                                                className="membership-bar-fill"
                                                style={{ width: `${value * 100}%` }}
                                            />
                                        </div>
                                    </div>
                                ))}
                            <div ref={creditChartRef} style={{ marginTop: '15px', height: '200px' }} />
                        </div>
                    )}

                    {fuzzy.membership_values.duration && (
                        <div className="membership-card">
                            <h5>⏱️ Thời hạn vay (Duration)</h5>
                            {Object.entries(fuzzy.membership_values.duration)
                                .sort((a, b) => b[1] - a[1])
                                .map(([key, value]) => (
                                    <div key={key}>
                                        <div className="membership-item">
                                            <span className="membership-label">
                                                {key.charAt(0).toUpperCase() + key.slice(1)}
                                            </span>
                                            <span className="membership-value">
                                                {(value * 100).toFixed(1)}%
                                            </span>
                                        </div>
                                        <div className="membership-bar">
                                            <div
                                                className="membership-bar-fill"
                                                style={{ width: `${value * 100}%` }}
                                            />
                                        </div>
                                    </div>
                                ))}
                            <div ref={durationChartRef} style={{ marginTop: '15px', height: '200px' }} />
                        </div>
                    )}
                </div>
            </div>

            {fuzzy.inputs && (
                <div className="fuzzy-section" style={{ gridColumn: '1 / -1' }}>
                    <h4>📥 Input Values (Giá trị Đầu vào)</h4>
                    <div className="input-values-card">
                        <div className="input-grid">
                            <div className="input-item">
                                <div className="input-label">Tuổi</div>
                                <div className="input-value">{fuzzy.inputs.age}</div>
                            </div>
                            <div className="input-item">
                                <div className="input-label">Số tiền vay (log)</div>
                                <div className="input-value">{fuzzy.inputs.credit_amount.toFixed(3)}</div>
                            </div>
                            <div className="input-item">
                                <div className="input-label">Thời hạn (tháng)</div>
                                <div className="input-value">{fuzzy.inputs.duration}</div>
                            </div>
                            <div className="input-item">
                                <div className="input-label">Mức độ công việc</div>
                                <div className="input-value">{fuzzy.inputs.job}</div>
                            </div>
                        </div>
                    </div>
                </div>
            )}
        </div>
    )
}

export default FuzzyDetails

