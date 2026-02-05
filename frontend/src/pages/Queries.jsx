import React, { useState, useEffect } from 'react'
import { queryAPI } from '../services/api'

export default function Queries() {
  const [queries, setQueries] = useState([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('all')

  useEffect(() => {
    const fetchQueries = async () => {
      try {
        const res = await queryAPI.getUserQueries(1) // Would come from auth context
        setQueries(res.data.queries || [])
      } catch (error) {
        console.error('Error fetching queries:', error)
      } finally {
        setLoading(false)
      }
    }

    fetchQueries()
  }, [])

  const handleRate = async (queryId, rating) => {
    try {
      await queryAPI.rateQuery(queryId, rating)
      setQueries(prev =>
        prev.map(q => (q.id === queryId ? { ...q, rating } : q))
      )
    } catch (error) {
      console.error('Error rating query:', error)
    }
  }

  const filteredQueries =
    filter === 'all'
      ? queries
      : queries.filter(q => q.agent_type === filter)

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-blue-50 to-purple-50 flex items-center justify-center p-8">
        <div className="bg-white rounded-lg shadow-lg p-8 max-w-md w-full">
          <div className="flex justify-center mb-6">
            <div className="relative w-16 h-16">
              <div className="absolute inset-0 rounded-full border-4 border-blue-100"></div>
              <div className="absolute inset-0 rounded-full border-4 border-transparent border-t-blue-500 border-r-blue-500 animate-spin"></div>
            </div>
          </div>

          <p className="text-center text-lg font-semibold text-gray-900 mb-2">
            Loading Query History
          </p>
          <p className="text-center text-sm text-gray-600 mb-4">
            Fetching your academic queries...
          </p>

          <div className="space-y-2">
            <div className="flex items-center gap-3">
              <div className="w-2 h-2 bg-blue-500 rounded-full animate-pulse"></div>
              <p className="text-sm text-gray-600">Connecting to database</p>
            </div>

            <div className="flex items-center gap-3">
              <div
                className="w-2 h-2 bg-purple-500 rounded-full animate-pulse"
                style={{ animationDelay: '0.2s' }}
              ></div>
              <p className="text-sm text-gray-600">Retrieving queries</p>
            </div>

            <div className="flex items-center gap-3">
              <div
                className="w-2 h-2 bg-indigo-500 rounded-full animate-pulse"
                style={{ animationDelay: '0.4s' }}
              ></div>
              <p className="text-sm text-gray-600">Formatting results</p>
            </div>
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-purple-50 p-8">
      <div className="max-w-6xl mx-auto">
        <h1 className="text-3xl font-bold text-gray-900 mb-8">
          Query History
        </h1>

        <div className="mb-6">
          <label className="block text-sm font-semibold text-gray-700 mb-2">
            Filter by Agent:
          </label>
          <select
            value={filter}
            onChange={e => setFilter(e.target.value)}
            className="w-full md:w-64 px-4 py-2 bg-white border-2 border-gray-300 rounded-lg text-gray-900 font-medium focus:outline-none focus:border-blue-500 hover:border-gray-400 transition"
          >
            <option value="all">All Queries</option>
            <option value="research_assistant">Research Assistant</option>
            <option value="academic_advisor">Academic Advisor</option>
            <option value="query_resolver">Query Resolver</option>
            <option value="document_analyzer">Document Analyzer</option>
            <option value="assessment_helper">Assessment Helper</option>
          </select>
        </div>

        <div className="space-y-4">
          {filteredQueries.map(query => (
            <div
              key={query.id}
              className="bg-white rounded-lg shadow-md hover:shadow-lg transition-shadow p-6"
            >
              <h3 className="text-lg font-semibold text-gray-900">
                {query.query_text}
              </h3>

              <div className="flex items-center gap-3 mt-2 mb-4">
                <span className="px-3 py-1 bg-blue-100 text-blue-700 text-xs font-semibold rounded-full">
                  {query.agent_type.replace(/_/g, ' ').toUpperCase()}
                </span>
                <span className="text-xs text-gray-500">
                  {new Date(query.created_at).toLocaleDateString()}
                </span>
              </div>

              {query.response_text && (
                <div className="bg-gradient-to-r from-blue-50 to-purple-50 rounded-lg p-4 mb-4 border border-blue-100">
                  <p className="text-gray-800 leading-relaxed">
                    {query.response_text}
                  </p>
                </div>
              )}

              <div className="flex items-center gap-3 pt-4 border-t border-gray-200">
                <span className="text-sm font-medium text-gray-700">Rate:</span>
                {[1, 2, 3, 4, 5].map(rating => (
                  <button
                    key={rating}
                    onClick={() => handleRate(query.id, rating)}
                    className={`text-2xl transition-transform hover:scale-125 ${
                      query.rating >= rating
                        ? 'text-yellow-400'
                        : 'text-gray-300 hover:text-yellow-300'
                    }`}
                  >
                    ★
                  </button>
                ))}
              </div>
            </div>
          ))}
        </div>

        {filteredQueries.length === 0 && (
          <div className="text-center py-12 text-gray-600">
            No queries found
          </div>
        )}
      </div>
    </div>
  )
}
