import React from 'react'
import './LoadingOverlay.css'

const LoadingOverlay = () => {
    return (
        <div className="loading-overlay">
            <div className="spinner"></div>
            <p>Đang xử lý...</p>
        </div>
    )
}

export default LoadingOverlay

