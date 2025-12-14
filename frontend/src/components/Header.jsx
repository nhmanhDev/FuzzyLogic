import React, { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { Brain, Menu } from 'lucide-react'
import './Header.css'

const Header = () => {
  const location = useLocation()
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false)

  const navItems = [
    { path: '/', label: 'Home' },
    { path: '/fuzzy-input', label: 'Fuzzy Input' },
    { path: '/results', label: 'Results' },
    { path: '/xai-explanation', label: 'XAI Explanation' },
  ]

  const isActive = (path) => location.pathname === path

  return (
    <nav className="navbar">
      <div className="navbar-container">
        <div className="navbar-content">
          {/* Logo */}
          <Link to="/" className="logo">
            <div className="logo-icon">
              <Brain className="icon" />
            </div>
            <span className="logo-text">AI Fuzzy System</span>
          </Link>

          {/* Desktop Navigation */}
          <div className="nav-links-desktop">
            {navItems.map((item) => (
              <Link
                key={item.path}
                to={item.path}
                className={`nav-link ${isActive(item.path) ? 'active' : ''}`}
              >
                {item.label}
              </Link>
            ))}
          </div>

          {/* Run Demo Button */}
          <div className="nav-actions">
            <Link
              to="/fuzzy-input"
              className="run-demo-button"
            >
              Run Demo
            </Link>
          </div>

          {/* Mobile Menu Button */}
          <button
            className="mobile-menu-btn"
            onClick={() => setMobileMenuOpen(!mobileMenuOpen)}
            aria-label="Menu"
          >
            <Menu className="icon" />
          </button>
        </div>

        {/* Mobile Menu */}
        {mobileMenuOpen && (
          <div className="mobile-menu">
            {navItems.map((item) => (
              <Link
                key={item.path}
                to={item.path}
                onClick={() => setMobileMenuOpen(false)}
                className={`mobile-nav-link ${isActive(item.path) ? 'active' : ''}`}
              >
                {item.label}
              </Link>
            ))}
            <Link
              to="/fuzzy-input"
              onClick={() => setMobileMenuOpen(false)}
              className="mobile-run-demo-button"
            >
              Run Demo
            </Link>
          </div>
        )}
      </div>
    </nav>
  )
}

export default Header

