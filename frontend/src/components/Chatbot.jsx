import React, { useState, useRef, useEffect } from 'react'
import { Send, X, Minimize2, MessageCircle } from 'lucide-react'
import axios from 'axios'
import './Chatbot.css'

const Chatbot = () => {
    const [isOpen, setIsOpen] = useState(false)
    const [isMinimized, setIsMinimized] = useState(false)
    const [messages, setMessages] = useState([
        {
            role: 'assistant',
            content: 'Xin chào! Tôi là trợ lý AI chuyên về Fuzzy Logic và Explainable AI. Tôi có thể giúp bạn hiểu về hệ thống dự đoán rủi ro tín dụng, Fuzzy Logic, và XAI. Bạn muốn hỏi gì?'
        }
    ])
    const [inputMessage, setInputMessage] = useState('')
    const [isLoading, setIsLoading] = useState(false)
    const messagesEndRef = useRef(null)
    const inputRef = useRef(null)

    const scrollToBottom = () => {
        messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
    }

    useEffect(() => {
        scrollToBottom()
    }, [messages])

    useEffect(() => {
        if (isOpen && !isMinimized) {
            inputRef.current?.focus()
        }
    }, [isOpen, isMinimized])

    const handleSendMessage = async () => {
        if (!inputMessage.trim() || isLoading) return

        const userMessage = inputMessage.trim()
        setInputMessage('')

        // Add user message
        const newMessages = [...messages, { role: 'user', content: userMessage }]
        setMessages(newMessages)
        setIsLoading(true)

        try {
            // Build conversation history
            const conversationHistory = newMessages
                .filter(msg => msg.role !== 'assistant' || msg.content !== messages[0].content)
                .map((msg, index) => {
                    if (index === 0) return null
                    return {
                        user: msg.role === 'user' ? msg.content : '',
                        assistant: msg.role === 'assistant' ? msg.content : ''
                    }
                })
                .filter(Boolean)
                .slice(-5) // Keep last 5 exchanges

            const response = await axios.post('/api/chat', {
                message: userMessage,
                conversation_history: conversationHistory
            })

            // Add assistant response
            setMessages([...newMessages, { role: 'assistant', content: response.data.response }])
        } catch (error) {
            console.error('Chat error:', error)
            setMessages([
                ...newMessages,
                {
                    role: 'assistant',
                    content: 'Xin lỗi, đã có lỗi xảy ra. Vui lòng thử lại sau hoặc kiểm tra cấu hình API key.'
                }
            ])
        } finally {
            setIsLoading(false)
        }
    }

    const handleKeyPress = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault()
            handleSendMessage()
        }
    }

    if (!isOpen) {
        return (
            <button
                className="chatbot-toggle-button"
                onClick={() => setIsOpen(true)}
                aria-label="Open chatbot"
            >
                <MessageCircle className="icon" />
            </button>
        )
    }

    return (
        <div className={`chatbot-container ${isMinimized ? 'minimized' : ''}`}>
            <div className="chatbot-header">
                <div className="chatbot-header-content">
                    <div className="chatbot-logo">
                        <MessageCircle className="icon" />
                    </div>
                    <div className="chatbot-title">
                        <h3>AI Assistant</h3>
                        <p>Fuzzy Logic & XAI Expert</p>
                    </div>
                </div>
                <div className="chatbot-actions">
                    <button
                        className="chatbot-action-btn"
                        onClick={() => setIsMinimized(!isMinimized)}
                        aria-label={isMinimized ? 'Expand' : 'Minimize'}
                    >
                        <Minimize2 className="icon" />
                    </button>
                    <button
                        className="chatbot-action-btn"
                        onClick={() => {
                            setIsOpen(false)
                            setIsMinimized(false)
                        }}
                        aria-label="Close"
                    >
                        <X className="icon" />
                    </button>
                </div>
            </div>

            {!isMinimized && (
                <>
                    <div className="chatbot-messages">
                        {messages.map((msg, index) => (
                            <div
                                key={index}
                                className={`chatbot-message ${msg.role === 'user' ? 'user' : 'assistant'}`}
                            >
                                <div className="message-content">
                                    {msg.content}
                                </div>
                            </div>
                        ))}
                        {isLoading && (
                            <div className="chatbot-message assistant">
                                <div className="message-content">
                                    <div className="typing-indicator">
                                        <span></span>
                                        <span></span>
                                        <span></span>
                                    </div>
                                </div>
                            </div>
                        )}
                        <div ref={messagesEndRef} />
                    </div>

                    <div className="chatbot-input-container">
                        <input
                            ref={inputRef}
                            type="text"
                            className="chatbot-input"
                            placeholder="Nhập câu hỏi của bạn..."
                            value={inputMessage}
                            onChange={(e) => setInputMessage(e.target.value)}
                            onKeyPress={handleKeyPress}
                            disabled={isLoading}
                        />
                        <button
                            className="chatbot-send-button"
                            onClick={handleSendMessage}
                            disabled={!inputMessage.trim() || isLoading}
                        >
                            <Send className="icon" />
                        </button>
                    </div>
                </>
            )}
        </div>
    )
}

export default Chatbot

