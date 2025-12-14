import React from 'react'
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import HomePage from './pages/HomePage'
import FuzzyInputPage from './pages/FuzzyInputPage'
import ResultsPage from './pages/ResultsPage'
import XAIExplanationPage from './pages/XAIExplanationPage'
import TrainingPage from './pages/TrainingPage'
import AnalysisPage from './pages/AnalysisPage'
import AboutPage from './pages/AboutPage'

function App() {
    return (
        <Router>
            <Layout>
                <Routes>
                    <Route path="/" element={<HomePage />} />
                    <Route path="/fuzzy-input" element={<FuzzyInputPage />} />
                    <Route path="/results" element={<ResultsPage />} />
                    <Route path="/xai-explanation" element={<XAIExplanationPage />} />
                    <Route path="/train" element={<TrainingPage />} />
                    <Route path="/analysis" element={<AnalysisPage />} />
                    <Route path="/about" element={<AboutPage />} />
                </Routes>
            </Layout>
        </Router>
    )
}

export default App

