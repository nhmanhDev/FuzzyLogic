import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useMutation } from '@tanstack/react-query'
import axios from 'axios'
import PredictionForm from '../components/PredictionForm'
import LoadingOverlay from '../components/LoadingOverlay'
import './FuzzyInputPage.css'

const FuzzyInputPage = () => {
    const navigate = useNavigate()

    const predictMutation = useMutation({
        mutationFn: async (data) => {
            const response = await axios.post('/api/predict', data)
            return response.data
        },
        onSuccess: (data) => {
            // Store results in sessionStorage for Results page
            sessionStorage.setItem('predictionResults', JSON.stringify(data))
            navigate('/results')
        },
        onError: (error) => {
            alert('Lỗi: ' + (error.response?.data?.detail || error.message))
        }
    })

    const handlePredict = (formData) => {
        predictMutation.mutate(formData)
    }

    return (
        <div className="fuzzy-input-page">
            <div className="page-header">
                <h1>Nhập Thông tin Khách hàng</h1>
                <p>Điều chỉnh các tham số bên dưới để cấu hình phân tích fuzzy logic của bạn</p>
            </div>

            <div className="form-container">
                <div className="form-card">
                    <PredictionForm onSubmit={handlePredict} />
                </div>
            </div>

            {predictMutation.isPending && <LoadingOverlay />}
        </div>
    )
}

export default FuzzyInputPage

