import React, { useState, useRef, useEffect } from 'react'
import { queryAPI, conversationAPI } from '../services/api'
import ReactMarkdown from 'react-markdown'

export default function Chat() {
  const [messages, setMessages] = useState([
    {
      id: 1,
      type: 'assistant',
      content: 'Hello! I\'m your AI Academic Assistant. I can help with research, provide academic advice, answer questions, analyze documents, and help with exam preparation. Just ask me anything!',
      agent: 'system',
      timestamp: new Date(),
    }
  ])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [uploadedFile, setUploadedFile] = useState(null)
  const [error, setError] = useState(null)
  const [sessionId, setSessionId] = useState(null)
  const messagesEndRef = useRef(null)
  const fileInputRef = useRef(null)

  useEffect(() => {
    const initChat = async () => {
      try {
        const sessionRes = await conversationAPI.createSession()
        setSessionId(sessionRes.data.session_id)
      } catch (error) {
        console.error('Error initializing chat session:', error)
      }
    }
    
    initChat()
  }, [])

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSendMessage = async (e) => {
    e.preventDefault()
    
    if (!input.trim() && !uploadedFile) {
      setError('Please enter a message or upload a file')
      return
    }

    if (!sessionId) {
      setError('Chat session not initialized')
      return
    }

    // Add user message
    const userMessage = {
      id: Date.now(),
      type: 'user',
      content: input || (uploadedFile ? `📎 ${uploadedFile.name}` : ''),
      file: uploadedFile?.name || null,
      timestamp: new Date(),
    }

    setMessages((prev) => [...prev, userMessage])
    setInput('')
    setError(null)
    setLoading(true)

    try {
      // Execute query with automatic agent orchestration
      const response = await queryAPI.executeQuery({
        query: input,
        context: uploadedFile?.name || null,
        file: uploadedFile || null,
      })

      // Add assistant response with agent info and file analysis metadata
      const assistantMessage = {
        id: Date.now() + 1,
        type: 'assistant',
        content: response.data.response,
        agent: response.data.agent_used || 'orchestrator',
        agentConfidence: response.data.agent_selected_confidence || 0,
        agentReason: response.data.agent_selection_reason || '',
        fileAnalyzed: response.data.file_analyzed || null,
        sources: response.data.sources || [],
        confidence: response.data.confidence || null,
        timestamp: new Date(),
      }

      setMessages((prev) => [...prev, assistantMessage])

      // Save user message
      try {
        await conversationAPI.saveMessage({
          user_id: 1,
          session_id: sessionId,
          message_type: 'user',
          message_content: input,
        })
      } catch (e) {
        console.error('Error saving user message:', e)
      }

      // Save assistant message
      try {
        await conversationAPI.saveMessage({
          user_id: 1,
          session_id: sessionId,
          message_type: 'assistant',
          message_content: response.data.response,
        })
      } catch (e) {
        console.error('Error saving assistant message:', e)
      }

      setUploadedFile(null)
    } catch (err) {
      const errorMessage = {
        id: Date.now() + 1,
        type: 'error',
        content: 'Sorry, I encountered an error processing your request. Please try again.',
        timestamp: new Date(),
      }
      setMessages((prev) => [...prev, errorMessage])
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleFileUpload = (e) => {
    const file = e.target.files?.[0]
    if (file) {
      // Check file size (max 10MB)
      if (file.size > 10 * 1024 * 1024) {
        setError('File size must be less than 10MB')
        return
      }

      // Check file type
      const allowedTypes = [
        'application/pdf',
        'text/plain',
        'text/markdown',
        'application/msword',
        'application/vnd.openxmlformats-officedocument.wordprocessingml.document',
        'application/vnd.ms-excel',
        'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        'application/vnd.ms-powerpoint',
        'application/vnd.openxmlformats-officedocument.presentationml.presentation',
      ]

      if (!allowedTypes.includes(file.type)) {
        setError('Unsupported file type. Supported: PDF, TXT, MD, DOC, DOCX, XLS, XLSX, PPT, PPTX')
        return
      }

      setUploadedFile(file)
      setError(null)
    }
  }

  const clearUploadedFile = () => {
    setUploadedFile(null)
    setError(null)
  }

  return (
    <div className="flex flex-col h-screen bg-gradient-to-br from-blue-50 to-purple-50">
      {/* Header */}
      <div className="bg-white shadow-sm border-b border-gray-200 px-6 py-4">
        <h1 className="text-2xl font-bold text-gray-900">Smart Academic Chat</h1>
        <p className="text-sm text-gray-600 mt-1">
          Ask anything - I'll intelligently route your query to the best agent
        </p>
      </div>

      {/* Messages Container */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        {messages.length === 0 ? (
          <div className="flex items-center justify-center h-full">
            <div className="text-center">
              <div className="text-5xl mb-4">📚</div>
              <p className="text-gray-600 text-lg">Start a conversation</p>
              <p className="text-gray-500 text-sm mt-2">Ask about research, academics, concepts, or upload a document</p>
            </div>
          </div>
        ) : (
          messages.map((msg) => (
            <div
              key={msg.id}
              className={`flex ${msg.type === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-2xl px-4 py-3 rounded-lg ${
                  msg.type === 'user'
                    ? 'bg-blue-500 text-white rounded-br-none'
                    : msg.type === 'error'
                    ? 'bg-red-50 border border-red-200 text-red-800'
                    : 'bg-white border border-gray-200 text-gray-900'
                }`}
              >
                {/* Message Content - Use Markdown for Assistant Messages */}
                {msg.type === 'assistant' && !msg.agent?.includes('system') ? (
                  <div className="prose prose-sm max-w-none">
                    <ReactMarkdown
                      components={{
                        h1: ({node, ...props}) => <h1 className="text-xl font-bold mt-4 mb-2" {...props} />,
                        h2: ({node, ...props}) => <h2 className="text-lg font-bold mt-3 mb-2" {...props} />,
                        h3: ({node, ...props}) => <h3 className="text-base font-bold mt-2 mb-1" {...props} />,
                        p: ({node, ...props}) => <p className="mb-2 text-gray-900 leading-relaxed" {...props} />,
                        ul: ({node, ...props}) => <ul className="list-disc list-inside mb-2 space-y-1" {...props} />,
                        ol: ({node, ...props}) => <ol className="list-decimal list-inside mb-2 space-y-1" {...props} />,
                        li: ({node, ...props}) => <li className="ml-2" {...props} />,
                        code: ({node, inline, ...props}) => 
                          inline ? 
                          <code className="bg-gray-100 px-2 py-1 rounded text-sm font-mono" {...props} /> :
                          <code className="block bg-gray-900 text-gray-100 p-3 rounded-lg mb-2 overflow-x-auto text-sm font-mono" {...props} />,
                        blockquote: ({node, ...props}) => <blockquote className="border-l-4 border-blue-300 pl-4 italic my-2" {...props} />,
                        strong: ({node, ...props}) => <strong className="font-bold text-gray-900" {...props} />,
                        em: ({node, ...props}) => <em className="italic text-gray-800" {...props} />,
                      }}
                    >
                      {msg.content}
                    </ReactMarkdown>
                  </div>
                ) : (
                  <p className="text-sm whitespace-pre-wrap break-words">{msg.content}</p>
                )}

                {/* File Analysis Badge */}
                {msg.fileAnalyzed && msg.type === 'assistant' && (
                  <div className="mt-3 bg-emerald-50 border border-emerald-200 rounded p-2 text-xs text-emerald-800">
                    <p className="font-semibold flex items-center gap-1">
                      <span className="text-emerald-600">✓</span> Document Analyzed
                    </p>
                    <p className="mt-1">File: <span className="font-mono text-emerald-700">{msg.fileAnalyzed}</span></p>
                  </div>
                )}

                {/* Agent Information Panel */}
                {msg.agent && msg.type === 'assistant' && msg.agent !== 'system' && (
                  <div className="mt-3 bg-gradient-to-r from-purple-50 to-blue-50 border border-purple-200 rounded p-3">
                    <div className="flex items-start justify-between">
                      <div className="flex-1">
                        <p className="text-xs font-semibold text-purple-900 mb-1">
                          🤖 {msg.agent.replace(/_/g, ' ').charAt(0).toUpperCase() + msg.agent.replace(/_/g, ' ').slice(1)}
                        </p>
                        {msg.agentReason && (
                          <p className="text-xs text-purple-700 mb-2">{msg.agentReason}</p>
                        )}
                        {msg.agentConfidence > 0 && (
                          <div className="flex items-center gap-2">
                            <span className="text-xs text-purple-700 font-medium">
                              Confidence: {(msg.agentConfidence * 100).toFixed(0)}%
                            </span>
                            <div className="w-20 h-1 bg-purple-200 rounded-full overflow-hidden">
                              <div
                                className="h-full bg-gradient-to-r from-purple-400 to-purple-600"
                                style={{ width: `${msg.agentConfidence * 100}%` }}
                              />
                            </div>
                          </div>
                        )}
                      </div>
                    </div>
                  </div>
                )}

                {/* Sources */}
                {msg.sources?.length > 0 && (
                  <div className="mt-3 bg-blue-50 border border-blue-200 rounded p-2 text-xs text-blue-800">
                    <p className="font-semibold mb-1">📚 Sources:</p>
                    <ul className="list-disc list-inside space-y-1">
                      {msg.sources.map((source, idx) => (
                        <li key={idx} className="text-blue-700">{source}</li>
                      ))}
                    </ul>
                  </div>
                )}

                {/* Timestamp */}
                <p className="text-xs mt-3 opacity-50">
                  {msg.timestamp.toLocaleTimeString()}
                </p>
              </div>
            </div>
          ))
        )}
        <div ref={messagesEndRef} />

        {loading && (
          <div className="flex justify-start">
            <div className="bg-gradient-to-r from-blue-50 to-purple-50 border-2 border-blue-200 text-gray-900 px-5 py-4 rounded-lg max-w-md">
              <div className="flex items-start gap-3 mb-3">
                <div className="relative w-5 h-5 flex-shrink-0 mt-0.5">
                  <div className="absolute inset-0 rounded-full border-2 border-blue-100"></div>
                  <div className="absolute inset-0 rounded-full border-2 border-transparent border-t-blue-500 border-r-blue-500 animate-spin"></div>
                </div>
                <div className="flex-1">
                  <p className="font-semibold text-sm text-gray-900">Analyzing your query...</p>
                </div>
              </div>
              <div className="space-y-1.5 ml-8">
                <div className="flex items-center gap-2">
                  <div className="w-1.5 h-1.5 bg-blue-500 rounded-full animate-pulse"></div>
                  <p className="text-xs text-gray-700">Selecting best agent</p>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-1.5 h-1.5 bg-purple-500 rounded-full animate-pulse" style={{animationDelay: '0.2s'}}></div>
                  <p className="text-xs text-gray-700">Processing content</p>
                </div>
                <div className="flex items-center gap-2">
                  <div className="w-1.5 h-1.5 bg-indigo-500 rounded-full animate-pulse" style={{animationDelay: '0.4s'}}></div>
                  <p className="text-xs text-gray-700">Generating response</p>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>

      {/* Input Area */}
      <div className="bg-white border-t border-gray-200 p-4">
        <div className="max-w-4xl mx-auto">
          {/* Uploaded File Display */}
          {uploadedFile && (
            <div className="mb-3 bg-blue-50 border border-blue-200 rounded-lg p-3 flex items-center justify-between">
              <div className="flex items-center gap-2">
                <svg className="w-5 h-5 text-blue-600" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M4 4a2 2 0 012-2h4.586A2 2 0 0113 2.586V4h3a2 2 0 012 2v10a2 2 0 01-2 2H6a2 2 0 01-2-2V4z" />
                </svg>
                <div>
                  <p className="text-sm font-medium text-blue-900">{uploadedFile.name}</p>
                  <p className="text-xs text-blue-700">{(uploadedFile.size / 1024).toFixed(2)} KB</p>
                </div>
              </div>
              <button
                onClick={clearUploadedFile}
                className="text-blue-600 hover:text-blue-800 font-medium text-sm"
              >
                Clear
              </button>
            </div>
          )}

          {/* Error Message */}
          {error && (
            <div className="mb-3 bg-red-50 border border-red-200 rounded-lg p-3">
              <p className="text-sm text-red-800">{error}</p>
            </div>
          )}

          {/* Input Form */}
          <form onSubmit={handleSendMessage} className="flex gap-3">
            <button
              type="button"
              onClick={() => fileInputRef.current?.click()}
              disabled={loading}
              className="flex-shrink-0 p-3 bg-gray-100 text-gray-700 rounded-lg hover:bg-gray-200 transition disabled:opacity-50"
              title="Upload file"
            >
              <svg className="w-5 h-5" fill="currentColor" viewBox="0 0 20 20">
                <path d="M5.5 13a3.5 3.5 0 01-.369-6.98 4 4 0 117.753-1.3A4.5 4.5 0 1113.5 13H11V9.413l1.293 1.293a1 1 0 001.414-1.414l-3-3a1 1 0 00-1.414 0l-3 3a1 1 0 001.414 1.414L9 9.414V13H5.5z" />
              </svg>
            </button>

            <input
              type="file"
              ref={fileInputRef}
              onChange={handleFileUpload}
              className="hidden"
              disabled={loading}
            />

            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask me anything... (or upload a file for analysis)"
              disabled={loading}
              className="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent text-gray-900 placeholder-gray-500 disabled:bg-gray-100 disabled:text-gray-500"
            />

            <button
              type="submit"
              disabled={loading || (!input.trim() && !uploadedFile)}
              className="flex-shrink-0 px-6 py-3 bg-blue-500 text-white rounded-lg hover:bg-blue-600 transition disabled:bg-gray-400 font-medium"
            >
              {loading ? 'Processing...' : 'Send'}
            </button>
          </form>

          <p className="text-xs text-gray-500 mt-3 text-center">
            Your queries are intelligently routed to specialized agents for the best response
          </p>
        </div>
      </div>
    </div>
  )
}
