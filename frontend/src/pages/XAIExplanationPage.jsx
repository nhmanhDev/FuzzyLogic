import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import XAIExplanations from '../components/XAIExplanations'
import FuzzyDetails from '../components/FuzzyDetails'
import './XAIExplanationPage.css'

const XAIExplanationPage = () => {
    const navigate = useNavigate()
    const [results, setResults] = useState(null)

    useEffect(() => {
        const storedResults = sessionStorage.getItem('predictionResults')
        if (storedResults) {
            try {
                const parsed = JSON.parse(storedResults)
                setResults(parsed)
            } catch (error) {
                console.error('Error parsing results:', error)
                navigate('/fuzzy-input')
            }
        } else {
            navigate('/fuzzy-input')
        }
    }, [navigate])

    if (!results) {
        return (
            <div className="xai-explanation-page">
                <div className="loading">Đang tải dữ liệu...</div>
            </div>
        )
    }

    return (
        <div className="xai-explanation-page">
            <div className="page-header">
                <h1>🔍 Giải thích Kết quả AI (XAI)</h1>
                <p>Hiểu rõ lý do đằng sau quyết định của model và fuzzy logic với các giải thích chi tiết</p>
            </div>

            <div className="explanation-container">
                {/* Model Results Explanation */}
                <div className="explanation-card">
                    <h2>🤖 Giải thích Kết quả Model Machine Learning</h2>
                    <div className="model-explanation">
                        <div className="explanation-section">
                            <h3>Kết quả dự đoán:</h3>
                            <div className="result-summary">
                                <div className="result-item">
                                    <span className="result-label">Dự đoán:</span>
                                    <span className={`result-value ${results.ml_prediction.predicted_class === 1 ? 'bad-risk' : 'good-risk'}`}>
                                        {results.ml_prediction.predicted_label}
                                    </span>
                                </div>
                                <div className="result-item">
                                    <span className="result-label">Xác suất Good Risk:</span>
                                    <span className="result-value">
                                        {(results.ml_prediction.probabilities.good_risk * 100).toFixed(2)}%
                                    </span>
                                </div>
                                <div className="result-item">
                                    <span className="result-label">Xác suất Bad Risk:</span>
                                    <span className="result-value">
                                        {(results.ml_prediction.probabilities.bad_risk * 100).toFixed(2)}%
                                    </span>
                                </div>
                            </div>
                        </div>
                        <div className="explanation-section">
                            <h3>Ý nghĩa:</h3>
                            <ul className="meaning-list">
                                <li>
                                    <strong>Model Machine Learning</strong> sử dụng thuật toán Random Forest để phân tích các đặc điểm
                                    của khách hàng và dự đoán rủi ro tín dụng.
                                </li>
                                <li>
                                    <strong>Xác suất</strong> cho biết mức độ tin cậy của model. Ví dụ: 75% Bad Risk nghĩa là
                                    model tin rằng có 75% khả năng khách hàng này sẽ gặp rủi ro tín dụng.
                                </li>
                                <li>
                                    Model được huấn luyện trên dữ liệu lịch sử và học được các pattern từ các trường hợp trước đó.
                                </li>
                            </ul>
                        </div>
                    </div>
                </div>

                {/* XAI Explanations */}
                {results.explanations && (
                    <div className="explanation-card">
                        <h2>📊 Giải thích Feature Importance (SHAP & LIME)</h2>
                        <p className="section-intro">
                            Phần này giải thích <strong>tại sao</strong> model đưa ra quyết định này bằng cách phân tích
                            đóng góp của từng feature. Điều này giúp bạn hiểu được các yếu tố nào ảnh hưởng nhiều nhất đến kết quả.
                        </p>
                        <XAIExplanations explanations={results.explanations} />
                    </div>
                )}

                {/* Fuzzy Logic Explanation */}
                <div className="explanation-card">
                    <h2>🎯 Giải thích Kết quả Fuzzy Logic</h2>
                    <div className="fuzzy-explanation">
                        <div className="explanation-section">
                            <h3>Kết quả Fuzzy Logic:</h3>
                            <div className="result-summary">
                                <div className="result-item">
                                    <span className="result-label">Risk Score:</span>
                                    <span className={`result-value ${results.fuzzy_result.risk_category === 'high' ? 'bad-risk' :
                                        results.fuzzy_result.risk_category === 'medium' ? 'medium-risk' : 'good-risk'}`}>
                                        {results.fuzzy_result.risk_score.toFixed(2)}/100
                                    </span>
                                </div>
                                <div className="result-item">
                                    <span className="result-label">Risk Level:</span>
                                    <span className="result-value">
                                        {results.fuzzy_result.risk_level}
                                    </span>
                                </div>
                            </div>
                        </div>
                        <div className="explanation-section">
                            <h3>Ý nghĩa:</h3>
                            <ul className="meaning-list">
                                <li>
                                    <strong>Fuzzy Logic</strong> xử lý thông tin không chắc chắn và mơ hồ bằng cách sử dụng
                                    các hàm thành viên (membership functions) để mô tả mức độ thuộc về của giá trị vào các tập mờ.
                                </li>
                                <li>
                                    <strong>Risk Score (0-100):</strong>
                                    <ul style={{ marginTop: '8px', paddingLeft: '20px' }}>
                                        <li><strong>0-40:</strong> Rủi ro Thấp (Low Risk) - Khách hàng có khả năng trả nợ tốt</li>
                                        <li><strong>40-70:</strong> Rủi ro Trung bình (Medium Risk) - Cần xem xét thêm</li>
                                        <li><strong>70-100:</strong> Rủi ro Cao (High Risk) - Khả năng vỡ nợ cao</li>
                                    </ul>
                                </li>
                                <li>
                                    Fuzzy Logic xử lý các biến như Tuổi, Số tiền vay, Thời hạn vay, và Mức độ công việc
                                    để tính toán risk score dựa trên các quy tắc mờ (fuzzy rules).
                                </li>
                                <li>
                                    <strong>Khác với ML Model:</strong> Fuzzy Logic sử dụng logic mờ và các quy tắc có thể giải thích được,
                                    trong khi ML Model học từ dữ liệu một cách tự động.
                                </li>
                            </ul>
                        </div>
                    </div>
                    <FuzzyDetails fuzzy={results.fuzzy_result} />
                </div>

                {/* Combined Result Explanation */}
                <div className="explanation-card highlight-card">
                    <h2>📊 Giải thích Kết quả Tổng hợp</h2>
                    <div className="combined-explanation">
                        <div className="explanation-section">
                            <h3>Kết quả tổng hợp:</h3>
                            <div className="result-summary">
                                <div className="result-item">
                                    <span className="result-label">Combined Score:</span>
                                    <span className={`result-value ${results.combined_score > 60 ? 'bad-risk' :
                                        results.combined_score > 40 ? 'medium-risk' : 'good-risk'}`}>
                                        {results.combined_score.toFixed(2)}/100
                                    </span>
                                </div>
                                <div className="result-item">
                                    <span className="result-label">Combined Risk:</span>
                                    <span className="result-value">
                                        {results.combined_risk}
                                    </span>
                                </div>
                            </div>
                        </div>
                        <div className="explanation-section">
                            <h3>Cách tính:</h3>
                            <p className="calculation-formula">
                                <strong>Combined Score = (ML Bad Risk Probability × 100 + Fuzzy Risk Score) ÷ 2</strong>
                            </p>
                            <p className="calculation-detail">
                                Ví dụ: Nếu ML dự đoán 70% Bad Risk (70 điểm) và Fuzzy Logic cho 60 điểm,
                                thì Combined Score = (70 + 60) ÷ 2 = 65 điểm (Rủi ro Trung bình-Cao)
                            </p>
                        </div>
                        <div className="explanation-section">
                            <h3>Tại sao kết hợp?</h3>
                            <ul className="meaning-list">
                                <li>
                                    <strong>ML Model</strong> mạnh về học pattern từ dữ liệu lịch sử và phát hiện các mối quan hệ phức tạp.
                                </li>
                                <li>
                                    <strong>Fuzzy Logic</strong> mạnh về xử lý thông tin mơ hồ và có thể giải thích được qua các quy tắc.
                                </li>
                                <li>
                                    <strong>Kết hợp cả hai</strong> giúp tận dụng ưu điểm của cả hai phương pháp,
                                    tạo ra kết quả đáng tin cậy và có thể giải thích được hơn.
                                </li>
                            </ul>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    )
}

export default XAIExplanationPage

