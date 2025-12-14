import React, { useState } from 'react'
import { useMutation } from '@tanstack/react-query'
import axios from 'axios'
import PredictionForm from '../components/PredictionForm'
import PredictionResults from '../components/PredictionResults'
import LoadingOverlay from '../components/LoadingOverlay'
import './PredictionPage.css'

const PredictionPage = () => {
    const [results, setResults] = useState(null)
    const [showResults, setShowResults] = useState(false)

    const predictMutation = useMutation({
        mutationFn: async (data) => {
            const response = await axios.post('/api/predict', data)
            return response.data
        },
        onSuccess: (data) => {
            setResults(data)
            setShowResults(true)
            // Scroll to results
            setTimeout(() => {
                document.getElementById('results-section')?.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                })
            }, 100)
        },
        onError: (error) => {
            alert('Lỗi: ' + (error.response?.data?.detail || error.message))
        }
    })

    const handlePredict = (formData) => {
        predictMutation.mutate(formData)
    }

    return (
        <div className="prediction-page">
            <div className="card">
                <h2>Nhập thông tin khách hàng</h2>
                <PredictionForm onSubmit={handlePredict} />
            </div>

            {showResults && results && (
                <div id="results-section">
                    <PredictionResults results={results} />
                </div>
            )}

            {predictMutation.isPending && <LoadingOverlay />}
        </div>
    )
}

export default PredictionPage

