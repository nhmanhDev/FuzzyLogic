import React, { useState } from 'react'
import { useMutation, useQuery } from '@tanstack/react-query'
import axios from 'axios'
import LoadingOverlay from '../components/LoadingOverlay'
import './TrainingPage.css'

const TrainingPage = () => {
    const [modelType, setModelType] = useState('rf')

    const { data: trainingStatus } = useQuery({
        queryKey: ['training-status'],
        queryFn: async () => {
            const response = await axios.get('/api/training/status')
            return response.data
        },
        refetchInterval: 2000 // Poll every 2 seconds
    })

    const trainMutation = useMutation({
        mutationFn: async ({ type, advanced = false }) => {
            const url = advanced ? '/api/train-advanced' : '/api/train'
            const response = await axios.post(url, {
                model_type: type,
                data_path: null
            })
            return response.data
        },
        onSuccess: (data) => {
            alert(`✅ ${data.message || 'Training đã được bắt đầu!'}`)
        },
        onError: (error) => {
            alert('Lỗi: ' + (error.response?.data?.detail || error.message))
        }
    })

    const handleTrain = (advanced = false) => {
        if (trainingStatus?.is_training) {
            alert('Model đang được train. Vui lòng đợi.')
            return
        }
        trainMutation.mutate({ type: modelType, advanced })
    }

    return (
        <div className="training-page">
            <div className="card">
                <h2>Train Model</h2>
                <form
                    className="training-form"
                    onSubmit={(e) => {
                        e.preventDefault()
                        handleTrain()
                    }}
                >
                    <div className="form-group">
                        <label htmlFor="model-type">Loại Model</label>
                        <select
                            id="model-type"
                            value={modelType}
                            onChange={(e) => setModelType(e.target.value)}
                        >
                            <option value="rf">Random Forest</option>
                            <option value="nb">Gaussian Naive Bayes</option>
                        </select>
                    </div>

                    <div className="button-group" style={{ display: 'flex', gap: '10px' }}>
                        <button
                            type="button"
                            className="btn btn-primary"
                            onClick={() => handleTrain(false)}
                            disabled={trainingStatus?.is_training}
                        >
                            {trainingStatus?.is_training ? '⏳ Đang train...' : '🚀 Train Model'}
                        </button>

                        <button
                            type="button"
                            className="btn btn-secondary"
                            onClick={() => handleTrain(true)}
                            disabled={trainingStatus?.is_training || modelType !== 'rf'}
                            title={modelType !== 'rf' ? 'GridSearch chỉ hỗ trợ Random Forest' : 'Tìm bộ tham số tối ưu (mất 2-5 phút)'}
                        >
                            {trainingStatus?.is_training ? '⏳ Đang train...' : '⚙️ Advanced Train (GridSearch)'}
                        </button>
                    </div>
                </form>

                {trainingStatus && (
                    <div className={`status-message ${trainingStatus.is_training ? 'info' : trainingStatus.error ? 'error' : 'success'}`}>
                        {trainingStatus.is_training && (
                            <div>
                                <strong>⏳ Đang train model...</strong>
                                <p>Vui lòng đợi trong giây lát.</p>
                            </div>
                        )}
                        {trainingStatus.error && (
                            <div>
                                <strong>❌ Lỗi:</strong> {trainingStatus.error}
                            </div>
                        )}
                        {trainingStatus.last_training && !trainingStatus.is_training && !trainingStatus.error && (
                            <div>
                                <strong>✅ Hoàn thành!</strong> Model {trainingStatus.last_training} đã được train thành công.
                                {trainingStatus.grid_search_used && (
                                    <div style={{ marginTop: '10px', fontSize: '0.9em' }}>
                                        <p>🔍 <strong>GridSearch Results:</strong></p>
                                        <ul>
                                            {trainingStatus.best_params && Object.entries(trainingStatus.best_params).map(([k, v]) => (
                                                <li key={k}>{k}: {v}</li>
                                            ))}
                                            <li>Best Score: {(trainingStatus.best_score * 100).toFixed(2)}%</li>
                                        </ul>
                                    </div>
                                )}
                            </div>
                        )}
                    </div>
                )}
            </div>
        </div>
    )
}

export default TrainingPage

