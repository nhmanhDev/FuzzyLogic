import React, { useState } from 'react'
import Plot from 'react-plotly.js'
import XAIExplanations from './XAIExplanations'
import FuzzyDetails from './FuzzyDetails'
import './PredictionResults.css'

const PredictionResults = ({ results }) => {
    const { ml_prediction, fuzzy_result, combined_score, combined_risk, explanations } = results

    return (
        <div className="prediction-results">
            <div className="results-grid">
                <div className="result-card">
                    <h3>🤖 ML Model Prediction</h3>
                    <div className="metric-value">
                        {ml_prediction.predicted_class === 1 ? '🔴 Rủi ro Cao' : '🟢 Rủi ro Thấp'}
                    </div>
                    <div className="metric-label">
                        Xác suất: {(ml_prediction.probabilities.bad_risk * 100).toFixed(2)}%
                    </div>
                    <div className="chart-container">
                        <Plot
                            data={[{
                                x: ['Good Risk', 'Bad Risk'],
                                y: [
                                    ml_prediction.probabilities.good_risk * 100,
                                    ml_prediction.probabilities.bad_risk * 100
                                ],
                                type: 'bar',
                                marker: {
                                    color: ['#10b981', '#ef4444'],
                                    line: {
                                        color: 'rgba(0,0,0,0.1)',
                                        width: 1
                                    }
                                },
                                text: [
                                    (ml_prediction.probabilities.good_risk * 100).toFixed(1) + '%',
                                    (ml_prediction.probabilities.bad_risk * 100).toFixed(1) + '%'
                                ],
                                textposition: 'outside'
                            }]}
                            layout={{
                                title: {
                                    text: 'ML Model Probabilities',
                                    font: { size: 14 }
                                },
                                yaxis: {
                                    title: { text: 'Probability (%)', font: { size: 11 } },
                                    range: [0, 100],
                                    tickfont: { size: 10 },
                                    gridcolor: '#e5e7eb'
                                },
                                xaxis: {
                                    tickfont: { size: 11 }
                                },
                                height: 220,
                                margin: { l: 60, r: 30, t: 40, b: 50 },
                                plot_bgcolor: 'rgba(0,0,0,0)',
                                paper_bgcolor: 'rgba(0,0,0,0)',
                                showlegend: false
                            }}
                            config={{ displayModeBar: false }}
                            style={{ width: '100%', height: '100%' }}
                        />
                    </div>
                </div>

                <div className="result-card">
                    <h3>🎯 Fuzzy Logic Score</h3>
                    <div className="metric-value">
                        {fuzzy_result.risk_score.toFixed(2)}/100
                    </div>
                    <div className="metric-label">
                        {fuzzy_result.risk_level}
                    </div>
                    <div className="chart-container">
                        <Plot
                            data={[{
                                type: 'indicator',
                                mode: 'gauge+number',
                                value: fuzzy_result.risk_score,
                                domain: { x: [0, 1], y: [0, 1] },
                                title: {
                                    text: 'Fuzzy Risk Score',
                                    font: { size: 12 }
                                },
                                gauge: {
                                    axis: {
                                        range: [null, 100],
                                        tickfont: { size: 10 }
                                    },
                                    bar: {
                                        color: fuzzy_result.risk_category === 'high' ? '#ef4444' :
                                            fuzzy_result.risk_category === 'medium' ? '#f59e0b' : '#10b981'
                                    },
                                    steps: [
                                        { range: [0, 40], color: '#e5f5e5' },
                                        { range: [40, 70], color: '#fff4e5' },
                                        { range: [70, 100], color: '#ffe5e5' }
                                    ],
                                    threshold: {
                                        line: { color: 'red', width: 3 },
                                        thickness: 0.75,
                                        value: 70
                                    }
                                },
                                number: {
                                    font: { size: 24 }
                                }
                            }]}
                            layout={{
                                height: 220,
                                margin: { l: 20, r: 20, t: 30, b: 20 },
                                paper_bgcolor: 'rgba(0,0,0,0)',
                                plot_bgcolor: 'rgba(0,0,0,0)'
                            }}
                            config={{ displayModeBar: false }}
                            style={{ width: '100%', height: '100%' }}
                        />
                    </div>
                </div>

                <div className="result-card highlight">
                    <h3>📊 Kết quả Tổng hợp</h3>
                    <div className="metric-value">
                        {combined_score.toFixed(2)}/100
                    </div>
                    <div className="metric-label">
                        {combined_risk}
                    </div>
                    <div className="chart-container">
                        <Plot
                            data={[{
                                type: 'indicator',
                                mode: 'gauge+number',
                                value: combined_score,
                                domain: { x: [0, 1], y: [0, 1] },
                                title: {
                                    text: 'Combined Risk Score',
                                    font: { size: 12 }
                                },
                                gauge: {
                                    axis: {
                                        range: [null, 100],
                                        tickfont: { size: 10 }
                                    },
                                    bar: {
                                        color: combined_score > 60 ? '#ef4444' :
                                            combined_score > 40 ? '#f59e0b' : '#10b981'
                                    },
                                    steps: [
                                        { range: [0, 40], color: '#e5f5e5' },
                                        { range: [40, 70], color: '#fff4e5' },
                                        { range: [70, 100], color: '#ffe5e5' }
                                    ],
                                    threshold: {
                                        line: { color: 'red', width: 3 },
                                        thickness: 0.75,
                                        value: 70
                                    }
                                },
                                number: {
                                    font: { size: 24 }
                                }
                            }]}
                            layout={{
                                height: 220,
                                margin: { l: 20, r: 20, t: 30, b: 20 },
                                paper_bgcolor: 'rgba(0,0,0,0)',
                                plot_bgcolor: 'rgba(0,0,0,0)'
                            }}
                            config={{ displayModeBar: false }}
                            style={{ width: '100%', height: '100%' }}
                        />
                    </div>
                </div>
            </div>

            {/* {explanations && (
                <div className="card">
                    <h2>🔍 Giải thích Kết quả (XAI)</h2>
                    <XAIExplanations explanations={explanations} />
                </div>
            )}

            <div className="card">
                <h2>🎯 Chi tiết Fuzzy Logic</h2>
                <FuzzyDetails fuzzy={fuzzy_result} />
            </div> */}
        </div>
    )
}

export default PredictionResults

