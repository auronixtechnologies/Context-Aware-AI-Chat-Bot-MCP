/**
 * Portfolio API Service
 * Handles all backend API calls
 */
import axios from 'axios'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1'

const api = axios.create({
  baseURL: API_URL,
  headers: {
    'Content-Type': 'application/json',
  },
})

// Request interceptor
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Response interceptor
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export const healthAPI = {
  check: () => api.get('/health'),
  checkDatabase: () => api.get('/health/db'),
  checkLLM: () => api.get('/health/llm'),
}

export const agentAPI = {
  listAgents: () => api.get('/agents'),
  getAgentInfo: (agentType) => api.get(`/agents/${agentType}`),
  executeTask: (payload) => api.post('/agents/execute-task', payload),
  getCapabilities: (agentType) => api.get(`/agents/${agentType}/capabilities`),
}

export const queryAPI = {
  createQuery: (payload) => api.post('/queries/', payload),
  getQuery: (queryId) => api.get(`/queries/${queryId}`),
  getUserQueries: (userId, limit = 50) => api.get(`/queries/user/${userId}?limit=${limit}`),
  rateQuery: (queryId, rating) => api.post(`/queries/${queryId}/rate?rating=${rating}`),
  executeQuery: (payload) => {
    const formData = new FormData()
    formData.append('query', payload.query || '')
    formData.append('context', payload.context || '')
    formData.append('user_id', '1')
    if (payload.file) {
      formData.append('file', payload.file)
      formData.append('has_file', 'true')
    } else {
      formData.append('has_file', 'false')
    }
    
    return api.post('/queries/orchestrated', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
  },
}

export const conversationAPI = {
  createSession: () => api.post('/conversation/session/new'),
  saveMessage: (payload) => api.post(
    `/conversation/message?user_id=${payload.user_id}&session_id=${payload.session_id}&message_type=${payload.message_type}&message_content=${encodeURIComponent(payload.message_content)}`
  ),
  getHistory: (sessionId, limit = 100) => api.get(`/conversation/session/${sessionId}/history?limit=${limit}`),
}

export default api
