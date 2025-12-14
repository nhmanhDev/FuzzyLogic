import React, { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import Header from './Header'
import Footer from './Footer'
import Chatbot from './Chatbot'
import './Layout.css'

const Layout = ({ children }) => {
    const location = useLocation()

    const isActive = (path) => {
        return location.pathname === path
    }

    return (
        <div className="app-container">
            <Header />

            <main className="main-content">
                {children}
            </main>

            <Footer />

            <Chatbot />
        </div>
    )
}

export default Layout

