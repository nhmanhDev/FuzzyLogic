import React, { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ArrowRight } from 'lucide-react'
import PredictionResults from '../components/PredictionResults'
import './ResultsPage.css'

const ResultsPage = () => {
    const navigate = useNavigate()
    const [results, setResults] = useState(null)

    useEffect(() => {
        const storedResults = sessionStorage.getItem('predictionResults')
        if (storedResults) {
            try {
                setResults(JSON.parse(storedResults))
            } catch (error) {
                console.error('Error parsing results:', error)
                navigate('/fuzzy-input')
            }
        } else {
            // No results found, redirect to input page
            navigate('/fuzzy-input')
        }
    }, [navigate])

    if (!results) {
        return (
            <div className="results-page">
                <div className="loading">Đang tải kết quả...</div>
            </div>
        )
    }

    return (
        <div className="results-page">
            <div className="page-header">
                <h1>Kết quả Phân tích</h1>
                <p>Phân tích hoàn tất. Xem lại kết quả fuzzy logic của bạn bên dưới.</p>
            </div>

            <div className="results-container">
                <PredictionResults results={results} />
            </div>

            <div className="action-section">
                <button
                    onClick={() => navigate('/xai-explanation')}
                    className="action-button"
                >
                    Xem Giải thích XAI
                    <ArrowRight className="icon" />
                </button>
            </div>
        </div>
    )
}

export default ResultsPage

