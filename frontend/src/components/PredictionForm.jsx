import React, { useState } from 'react'
import './PredictionForm.css'

const PredictionForm = ({ onSubmit }) => {
    const [formData, setFormData] = useState({
        Age: 35,
        Sex: 'male',
        Job: 2,
        Housing: 'own',
        Saving_accounts: 'little',
        Checking_account: 'little',
        Credit_amount: 5000,
        Duration: 24,
        Purpose: 'car'
    })

    const handleChange = (e) => {
        const { name, value } = e.target
        setFormData(prev => ({
            ...prev,
            [name]: name === 'Age' || name === 'Job' || name === 'Credit_amount' || name === 'Duration'
                ? parseInt(value) || 0
                : value
        }))
    }

    const handleSubmit = (e) => {
        e.preventDefault()
        onSubmit(formData)
    }

    return (
        <form className="prediction-form" onSubmit={handleSubmit}>
            <div className="form-grid">
                <div className="form-group">
                    <label htmlFor="age">Tuổi (Age) *</label>
                    <input
                        type="number"
                        id="age"
                        name="Age"
                        min="18"
                        max="80"
                        value={formData.Age}
                        onChange={handleChange}
                        required
                    />
                </div>

                <div className="form-group">
                    <label htmlFor="sex">Giới tính (Sex) *</label>
                    <select
                        id="sex"
                        name="Sex"
                        value={formData.Sex}
                        onChange={handleChange}
                        required
                    >
                        <option value="male">Nam (Male)</option>
                        <option value="female">Nữ (Female)</option>
                    </select>
                </div>

                <div className="form-group">
                    <label htmlFor="job">Mức độ công việc (Job) *</label>
                    <select
                        id="job"
                        name="Job"
                        value={formData.Job}
                        onChange={handleChange}
                        required
                    >
                        <option value="0">0 - Unskilled and non-resident</option>
                        <option value="1">1 - Unskilled and resident</option>
                        <option value="2">2 - Skilled</option>
                        <option value="3">3 - Highly skilled</option>
                    </select>
                </div>

                <div className="form-group">
                    <label htmlFor="housing">Nhà ở (Housing) *</label>
                    <select
                        id="housing"
                        name="Housing"
                        value={formData.Housing}
                        onChange={handleChange}
                        required
                    >
                        <option value="own">Own</option>
                        <option value="rent">Rent</option>
                        <option value="free">Free</option>
                    </select>
                </div>

                <div className="form-group">
                    <label htmlFor="saving_accounts">Tài khoản tiết kiệm *</label>
                    <select
                        id="saving_accounts"
                        name="Saving_accounts"
                        value={formData.Saving_accounts}
                        onChange={handleChange}
                        required
                    >
                        <option value="no_inf">No Info</option>
                        <option value="little">Little</option>
                        <option value="moderate">Moderate</option>
                        <option value="quite rich">Quite Rich</option>
                        <option value="rich">Rich</option>
                    </select>
                </div>

                <div className="form-group">
                    <label htmlFor="checking_account">Tài khoản thanh toán *</label>
                    <select
                        id="checking_account"
                        name="Checking_account"
                        value={formData.Checking_account}
                        onChange={handleChange}
                        required
                    >
                        <option value="no_inf">No Info</option>
                        <option value="little">Little</option>
                        <option value="moderate">Moderate</option>
                        <option value="rich">Rich</option>
                    </select>
                </div>

                <div className="form-group">
                    <label htmlFor="credit_amount">Số tiền vay (DM) *</label>
                    <input
                        type="number"
                        id="credit_amount"
                        name="Credit_amount"
                        min="250"
                        max="20000"
                        value={formData.Credit_amount}
                        onChange={handleChange}
                        required
                    />
                </div>

                <div className="form-group">
                    <label htmlFor="duration">Thời hạn vay (tháng) *</label>
                    <input
                        type="number"
                        id="duration"
                        name="Duration"
                        min="6"
                        max="72"
                        value={formData.Duration}
                        onChange={handleChange}
                        required
                    />
                </div>

                <div className="form-group full-width">
                    <label htmlFor="purpose">Mục đích vay (Purpose) *</label>
                    <select
                        id="purpose"
                        name="Purpose"
                        value={formData.Purpose}
                        onChange={handleChange}
                        required
                    >
                        <option value="car">Car</option>
                        <option value="furniture/equipment">Furniture/Equipment</option>
                        <option value="radio/TV">Radio/TV</option>
                        <option value="domestic appliances">Domestic Appliances</option>
                        <option value="repairs">Repairs</option>
                        <option value="education">Education</option>
                        <option value="business">Business</option>
                        <option value="vacation/others">Vacation/Others</option>
                    </select>
                </div>
            </div>

            <button type="submit" className="btn btn-primary">
                🔮 Dự đoán Rủi ro
            </button>
        </form>
    )
}

export default PredictionForm

