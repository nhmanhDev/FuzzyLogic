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
        mutationFn: async (type) => {
            const response = await axios.post(`/api/train?model_type=${type}`)
            return response.data
        },
        onSuccess: () => {
            alert('✅ Training đã được bắt đầu!')
        },
        onError: (error) => {
            alert('Lỗi: ' + (error.response?.data?.detail || error.message))
        }
    })

    const handleTrain = () => {
        if (trainingStatus?.is_training) {
            alert('Model đang được train. Vui lòng đợi.')
            return
        }
        trainMutation.mutate(modelType)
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

                    <button
                        type="submit"
                        className="btn btn-primary"
                        disabled={trainingStatus?.is_training}
                    >
                        {trainingStatus?.is_training ? '⏳ Đang train...' : '🚀 Train Model'}
                    </button>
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
                            </div>
                        )}
                    </div>
                )}
            </div>
        </div>
    )
}

export default TrainingPage

