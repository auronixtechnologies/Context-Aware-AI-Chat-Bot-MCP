import React, { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { healthAPI, agentAPI } from '../services/api'

export default function Dashboard() {
  const [healthStatus, setHealthStatus] = useState(null)
  const [agents, setAgents] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  useEffect(() => {
    const fetchDashboardData = async () => {
      try {
        const [health, agentsResponse] = await Promise.all([
          healthAPI.check(),
          agentAPI.listAgents(),
        ])
        
        setHealthStatus(health.data)
        setAgents(agentsResponse.data.agents || [])
        setLoading(false)
      } catch (err) {
        setError(err.message)
        setLoading(false)
      }
    }

    fetchDashboardData()
  }, [])

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary"></div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-purple-50 p-8">
      <div className="max-w-7xl mx-auto">
        {/* Header */}
        <div className="mb-10">
          <h1 className="text-4xl font-bold text-gray-900 mb-2">
            Context-Aware MCP Academic Assistant
          </h1>
          <p className="text-lg text-gray-700">
            Multi-Agent AI-Powered Learning Platform with Intelligent Orchestration
          </p>
        </div>

        {/* Status Cards */}
        {healthStatus && (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-10">
            <div className="bg-white rounded-lg shadow p-6 border-l-4 border-green-500">
              <h3 className="text-sm font-semibold text-gray-600 mb-2">System Status</h3>
              <p className="text-2xl font-bold text-green-600">{healthStatus.status}</p>
              <p className="text-xs text-gray-500 mt-2">All systems operational</p>
            </div>
            <div className="bg-white rounded-lg shadow p-6 border-l-4 border-blue-500">
              <h3 className="text-sm font-semibold text-gray-600 mb-2">Backend Agents</h3>
              <p className="text-2xl font-bold text-blue-600">{agents.length}</p>
              <p className="text-xs text-gray-500 mt-2">Intelligent routing active</p>
            </div>
            <div className="bg-white rounded-lg shadow p-6 border-l-4 border-purple-500">
              <h3 className="text-sm font-semibold text-gray-600 mb-2">Version</h3>
              <p className="text-2xl font-bold text-purple-600">1.0.0</p>
              <p className="text-xs text-gray-500 mt-2">Production Ready</p>
            </div>
          </div>
        )}

        {/* Error Message */}
        {error && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4 mb-8">
            <p className="text-red-800">Error: {error}</p>
          </div>
        )}

        {/* Main Features */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6 mb-10">
          {/* Smart Chat Interface */}
          <div className="bg-white rounded-lg shadow-lg p-8 hover:shadow-xl transition">
            <div className="text-center">
              <div className="inline-block p-4 bg-blue-100 rounded-full mb-4">
                <svg className="w-8 h-8 text-blue-600" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M2 5a2 2 0 012-2h12a2 2 0 012 2v10a2 2 0 01-2 2H4a2 2 0 01-2-2V5z" />
                </svg>
              </div>
              <h2 className="text-xl font-bold text-gray-900 mb-3">Smart Chat Interface</h2>
              <p className="text-gray-700 mb-6">
                One unified interface that intelligently routes your queries to the most appropriate agent. No need to select - just ask!
              </p>
              <Link
                to="/chat"
                className="inline-block bg-blue-500 text-white px-6 py-3 rounded-lg hover:bg-blue-600 transition font-semibold"
              >
                Start Chatting
              </Link>
            </div>
          </div>

          {/* Query History */}
          <div className="bg-white rounded-lg shadow-lg p-8 hover:shadow-xl transition">
            <div className="text-center">
              <div className="inline-block p-4 bg-purple-100 rounded-full mb-4">
                <svg className="w-8 h-8 text-purple-600" fill="currentColor" viewBox="0 0 20 20">
                  <path d="M9 2a1 1 0 000 2h2a1 1 0 100-2H9z" />
                  <path fillRule="evenodd" d="M4 5a2 2 0 012-2 1 1 0 000 2H3a1 1 0 100 2l1 10a2 2 0 002 2h6a2 2 0 002-2l1-10h1a1 1 0 100-2h-2a1 1 0 000-2h2a2 2 0 012 2v10a4 4 0 01-4 4H7a4 4 0 01-4-4V5z" clipRule="evenodd" />
                </svg>
              </div>
              <h2 className="text-xl font-bold text-gray-900 mb-3">Query History</h2>
              <p className="text-gray-700 mb-6">
                View all your previous queries and agent responses. Rate responses and track which agents handled your queries.
              </p>
              <Link
                to="/queries"
                className="inline-block bg-purple-500 text-white px-6 py-3 rounded-lg hover:bg-purple-600 transition font-semibold"
              >
                View History
              </Link>
            </div>
          </div>
        </div>

        {/* Behind the Scenes */}
        <div className="bg-gradient-to-r from-blue-500 to-purple-600 rounded-lg shadow-lg p-8 text-white">
          <h2 className="text-2xl font-bold mb-4">🤖 Behind the Scenes - Backend Agents</h2>
          <p className="text-blue-100 mb-6">
            Your query is analyzed and automatically routed to the best agent for the job:
          </p>
          <div className="grid grid-cols-1 md:grid-cols-5 gap-4">
            {agents.map((agent) => (
              <div key={agent.id} className="bg-white bg-opacity-20 backdrop-blur rounded-lg p-4">
                <p className="font-semibold text-white mb-2">{agent.name}</p>
                <p className="text-sm text-blue-100">{agent.description.substring(0, 60)}...</p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}

