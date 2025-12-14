import React from 'react'
import { Link } from 'react-router-dom'
import { Sliders, BarChart3, Sparkles, ArrowRight } from 'lucide-react'
import './HomePage.css'

const HomePage = () => {
    return (
        <div className="home-page">
            {/* Hero Section */}
            <section className="hero-section">
                <div className="hero-container">
                    <div className="hero-content">
                        <h1 className="hero-title">
                            Hệ thống Dự đoán Rủi ro Tín dụng
                        </h1>
                        <p className="hero-subtitle">
                            Phân tích và nhận giải thích AI minh bạch với Fuzzy Logic & Explainable AI
                        </p>
                        <Link
                            to="/fuzzy-input"
                            className="hero-button"
                        >
                            Bắt đầu Phân tích
                            <ArrowRight className="icon" />
                        </Link>
                    </div>
                </div>
            </section>

            {/* Features Section */}
            <section className="features-section">
                <div className="container">
                    <div className="section-header">
                        <h2 className="section-title">Tính năng Hệ thống</h2>
                        <p className="section-description">
                            Hệ thống tiên tiến của chúng tôi kết hợp xử lý fuzzy logic với explainable AI để cung cấp phân tích minh bạch và dễ hiểu.
                        </p>
                    </div>

                    <div className="features-grid">
                        <div className="feature-card">
                            <div className="feature-icon">
                                <Sliders className="icon" />
                            </div>
                            <h3 className="feature-title">Xử lý Fuzzy Logic</h3>
                            <p className="feature-description">
                                Nhập nhiều tham số với sliders trực quan. Engine fuzzy inference của chúng tôi xử lý đầu vào sử dụng mô hình Mamdani hoặc Sugeno để đưa ra kết quả chính xác.
                            </p>
                        </div>

                        <div className="feature-card">
                            <div className="feature-icon">
                                <BarChart3 className="icon" />
                            </div>
                            <h3 className="feature-title">Đánh giá Đầu ra Model</h3>
                            <p className="feature-description">
                                Nhận giá trị đầu ra rõ ràng với biểu diễn gauge trực quan. Hiểu quyết định của hệ thống fuzzy của bạn ngay lập tức với các metrics rõ ràng.
                            </p>
                        </div>

                        <div className="feature-card">
                            <div className="feature-icon">
                                <Sparkles className="icon" />
                            </div>
                            <h3 className="feature-title">Trực quan hóa Giải thích XAI</h3>
                            <p className="feature-description">
                                Nhận giải thích chi tiết sử dụng SHAP values, LIME, và phân tích dựa trên quy tắc. Xem các features nào đóng góp nhiều nhất vào quyết định cuối cùng.
                            </p>
                        </div>
                    </div>
                </div>
            </section>

            {/* How It Works Section */}
            <section className="how-it-works-section">
                <div className="container">
                    <div className="section-header">
                        <h2 className="section-title">Cách Hoạt động</h2>
                        <p className="section-description">
                            Ba bước đơn giản để có insights AI dễ hiểu
                        </p>
                    </div>

                    <div className="steps-grid">
                        <div className="step-card">
                            <div className="step-number">1</div>
                            <h3 className="step-title">Nhập Tham số</h3>
                            <p className="step-description">
                                Điều chỉnh các thông tin khách hàng như tuổi, giới tính, công việc, số tiền vay, thời hạn vay
                            </p>
                        </div>

                        <div className="step-card">
                            <div className="step-number">2</div>
                            <h3 className="step-title">Chạy Phân tích</h3>
                            <p className="step-description">
                                Engine fuzzy logic của chúng tôi xử lý đầu vào và tạo dự đoán với ML model
                            </p>
                        </div>

                        <div className="step-card">
                            <div className="step-number">3</div>
                            <h3 className="step-title">Xem Giải thích</h3>
                            <p className="step-description">
                                Nhận insights XAI chi tiết với SHAP, LIME và tầm quan trọng của features
                            </p>
                        </div>
                    </div>

                    <div className="cta-section">
                        <Link
                            to="/fuzzy-input"
                            className="cta-button"
                        >
                            Thử Ngay
                            <ArrowRight className="icon" />
                        </Link>
                    </div>
                </div>
            </section>
        </div>
    )
}

export default HomePage

