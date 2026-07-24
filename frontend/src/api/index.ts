import axios from 'axios'

const api = axios.create({
  baseURL: '/api',
  headers: { 'Content-Type': 'application/json' },
})

// Attach token to every request
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle 401 globally
api.interceptors.response.use(
  (res) => res,
  (err) => {
    if (err.response?.status === 401) {
      localStorage.removeItem('token')
      window.location.href = '/login'
    }
    return Promise.reject(err)
  }
)

// ─── Auth ───
export const authAPI = {
  register: (username: string, email: string, password: string) =>
    api.post('/auth/register', { username, email, password }),

  login: (username: string, password: string) => {
    const form = new URLSearchParams()
    form.append('username', username)
    form.append('password', password)
    return api.post('/auth/login', form, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    })
  },
}

// ─── Chat ───
export const chatAPI = {
  streamChat: async (
    query: string,
    conversationId?: number,
    chatHistory?: { role: string; content: string }[],
    onChunk?: (chunk: string) => void
  ): Promise<string> => {
    const token = localStorage.getItem('token')
    const response = await fetch('/api/chat/stream', {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ query, conversation_id: conversationId, chat_history: chatHistory }),
    })

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Request failed' }))
      throw new Error(error.detail || `HTTP ${response.status}`)
    }

    const reader = response.body?.getReader()
    const decoder = new TextDecoder()
    let fullText = ''

    if (reader) {
      while (true) {
        const { done, value } = await reader.read()
        if (done) break
        const text = decoder.decode(value, { stream: true })
        const lines = text.split('\n')
        for (const line of lines) {
          if (line.startsWith('data: ')) {
            const data = line.slice(6)
            if (data === '[DONE]') break
            fullText += data
            onChunk?.(data)
          }
        }
      }
    }
    return fullText
  },

  getConversations: () => api.get('/chat/conversations'),

  getConversation: (id: number) => api.get(`/chat/conversations/${id}`),

  deleteConversation: (id: number) => api.delete(`/chat/conversations/${id}`),
}

// ─── Documents ───
export const documentsAPI = {
  upload: (file: File) => {
    const form = new FormData()
    form.append('file', file)
    return api.post('/documents/upload', form, {
      headers: { 'Content-Type': 'multipart/form-data' },
    })
  },
  list: () => api.get('/documents/'),
}

// ─── Tools ───
export const toolsAPI = {
  list: () => api.get('/tools/'),
  create: (tool: { name: string; description: string; tool_type: string; config?: string }) =>
    api.post('/tools/', tool),
  toggleStatus: (name: string, enabled: boolean) =>
    api.put(`/tools/${name}/status`, null, { params: { enabled } }),
  delete: (name: string) => api.delete(`/tools/${name}`),
}

export default api
