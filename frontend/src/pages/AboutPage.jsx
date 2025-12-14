import React from 'react'
import './AboutPage.css'

const AboutPage = () => {
    return (
        <div className="about-page">
            <div className="card">
                <h2>Giới thiệu Hệ thống</h2>
                <div className="about-content">
                    <h3>🎯 Mục tiêu</h3>
                    <p>Hệ thống này được xây dựng để dự đoán rủi ro tín dụng sử dụng:</p>
                    <ul>
                        <li><strong>Machine Learning</strong>: Random Forest Classifier</li>
                        <li><strong>Fuzzy Logic</strong>: Xử lý các biến mờ</li>
                        <li><strong>XAI</strong>: SHAP và LIME để giải thích kết quả</li>
                    </ul>

                    <h3>📊 Dataset</h3>
                    <p>Sử dụng <strong>German Credit Dataset</strong> với 1000 mẫu và 10 features.</p>

                    <h3>🏗️ Kiến trúc</h3>
                    <p>Hệ thống được xây dựng với kiến trúc microservices:</p>
                    <ul>
                        <li><strong>Prediction Service</strong>: Xử lý dự đoán ML</li>
                        <li><strong>Fuzzy Service</strong>: Tính toán Fuzzy Logic</li>
                        <li><strong>XAI Service</strong>: Tạo explanations (SHAP, LIME)</li>
                        <li><strong>Training Service</strong>: Train và cập nhật model</li>
                        <li><strong>API Gateway</strong>: Route requests đến các services</li>
                        <li><strong>React Frontend</strong>: Giao diện người dùng</li>
                    </ul>

                    <h3>🚀 Công nghệ</h3>
                    <ul>
                        <li><strong>Backend</strong>: FastAPI (Python)</li>
                        <li><strong>Frontend</strong>: React + Vite</li>
                        <li><strong>ML</strong>: scikit-learn, XGBoost</li>
                        <li><strong>Fuzzy Logic</strong>: scikit-fuzzy</li>
                        <li><strong>XAI</strong>: SHAP, LIME</li>
                        <li><strong>Visualization</strong>: Plotly.js</li>
                        <li><strong>Containerization</strong>: Docker, Docker Compose</li>
                    </ul>
                </div>
            </div>
        </div>
    )
}

export default AboutPage

