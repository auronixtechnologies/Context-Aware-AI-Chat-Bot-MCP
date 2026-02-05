import React from 'react'
import { BrowserRouter as Router, Routes, Route, Link } from 'react-router-dom'
import Dashboard from './pages/Dashboard'
import Chat from './pages/Chat'
import Queries from './pages/Queries'
import './App.css'

function App() {
  return (
    <Router>
      <div className="flex h-screen bg-gray-100">
        {/* Sidebar */}
        <aside className="w-64 bg-white shadow-lg">
          <div className="p-6 border-b">
            <h1 className="text-2xl font-bold text-blue-600">MCP Assistant</h1>
            <p className="text-xs text-gray-600 mt-1">Academic Intelligence</p>
          </div>

          <nav className="p-6 space-y-3">
            <Link
              to="/"
              className="block px-4 py-2 rounded-lg hover:bg-blue-50 text-gray-700 font-medium transition"
            >
              Dashboard
            </Link>
            <Link
              to="/chat"
              className="block px-4 py-2 rounded-lg hover:bg-blue-50 text-gray-700 font-medium transition"
            >
              Chat with Agents
            </Link>
            <Link
              to="/queries"
              className="block px-4 py-2 rounded-lg hover:bg-blue-50 text-gray-700 font-medium transition"
            >
              Query History
            </Link>
          </nav>

          <div className="absolute bottom-0 left-0 right-0 p-6 border-t bg-gray-50 w-64">
            <div className="text-xs text-gray-600">
              <p className="font-semibold mb-2">Made for Students</p>
              <p>Your AI-powered academic assistant, powered by advanced language models.</p>
            </div>
          </div>
        </aside>

        {/* Main Content */}
        <main className="flex-1 overflow-auto">
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/chat" element={<Chat />} />
            <Route path="/queries" element={<Queries />} />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App
