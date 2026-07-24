import { useState, useEffect, useRef } from 'react'
import { useParams, useNavigate } from 'react-router-dom'
import { Plus, Send, Bot, User, Loader2, Trash2 } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'
import { chatAPI } from '../api'
import toast from 'react-hot-toast'

interface Message {
  role: 'user' | 'assistant'
  content: string
}

interface Conversation {
  id: number
  title: string
  created_at: string
}

export default function ChatPage() {
  const { conversationId } = useParams()
  const navigate = useNavigate()
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [streamingContent, setStreamingContent] = useState('')
  const messagesEndRef = useRef<HTMLDivElement>(null)
  const textareaRef = useRef<HTMLTextAreaElement>(null)

  // Load conversations
  useEffect(() => {
    chatAPI.getConversations().then((res) => setConversations(res.data)).catch(() => {})
  }, [])

  // Load conversation messages
  useEffect(() => {
    if (conversationId) {
      chatAPI
        .getConversation(Number(conversationId))
        .then((res) => setMessages(res.data.messages))
        .catch(() => toast.error('加载对话失败'))
    } else {
      setMessages([])
    }
  }, [conversationId])

  // Auto scroll
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, streamingContent])

  const handleSend = async () => {
    const query = input.trim()
    if (!query || loading) return

    setInput('')
    setMessages((prev) => [...prev, { role: 'user', content: query }])
    setLoading(true)
    setStreamingContent('')

    try {
      const chatHistory = messages.map((m) => ({ role: m.role, content: m.content }))
      const fullText = await chatAPI.streamChat(
        query,
        conversationId ? Number(conversationId) : undefined,
        chatHistory,
        (chunk) => setStreamingContent((prev) => prev + chunk)
      )

      setMessages((prev) => [...prev, { role: 'assistant', content: fullText }])
      setStreamingContent('')

      // Refresh conversations list (new conversation might have been created)
      if (!conversationId) {
        chatAPI.getConversations().then((res) => {
          setConversations(res.data)
          if (res.data.length > 0) {
            navigate(`/chat/${res.data[0].id}`)
          }
        })
      }
    } catch (err: any) {
      toast.error(err.message || '发送失败')
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', content: '抱歉，处理您的请求时出现了错误，请稍后再试。' },
      ])
    } finally {
      setLoading(false)
      setStreamingContent('')
    }
  }

  const handleDelete = async (e: React.MouseEvent, id: number) => {
    e.stopPropagation()
    if (!confirm('确定删除该对话吗？')) return
    try {
      await chatAPI.deleteConversation(id)
      setConversations((prev) => prev.filter((c) => c.id !== id))
      // If the deleted conversation is the current one, navigate to /chat
      if (String(id) === conversationId) {
        navigate('/chat')
        setMessages([])
      }
      toast.success('对话已删除')
    } catch {
      toast.error('删除失败')
    }
  }

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="flex h-full">
      {/* Conversations sidebar */}
      <div className="w-60 bg-gray-900 border-r border-gray-800 flex flex-col">
        <div className="p-3">
          <button
            onClick={() => navigate('/chat')}
            className="w-full flex items-center gap-2 px-3 py-2 text-sm bg-primary-600 hover:bg-primary-700 text-white rounded-lg transition-colors"
          >
            <Plus size={16} />
            新对话
          </button>
        </div>
        <div className="flex-1 overflow-y-auto px-2 space-y-0.5">
          {conversations.map((c) => (
            <div
              key={c.id}
              onClick={() => navigate(`/chat/${c.id}`)}
              className={`group flex items-center gap-1 w-full text-left px-3 py-2 text-sm rounded-lg cursor-pointer transition-colors ${
                String(c.id) === conversationId
                  ? 'bg-gray-700 text-white'
                  : 'text-gray-400 hover:bg-gray-800 hover:text-gray-200'
              }`}
            >
              <span className="flex-1 truncate">{c.title}</span>
              <button
                onClick={(e) => handleDelete(e, c.id)}
                className="flex-shrink-0 p-1 rounded opacity-0 group-hover:opacity-100 text-gray-500 hover:text-red-400 transition-all"
                title="删除对话"
              >
                <Trash2 size={13} />
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* Chat area */}
      <div className="flex-1 flex flex-col">
        {/* Messages */}
        <div className="flex-1 overflow-y-auto">
          {messages.length === 0 && !streamingContent && (
            <div className="flex flex-col items-center justify-center h-full text-center px-4">
              <div className="w-16 h-16 bg-primary-600/20 rounded-2xl flex items-center justify-center mb-4">
                <Bot size={32} className="text-primary-400" />
              </div>
              <h2 className="text-xl font-semibold text-white mb-2">智能知识问答</h2>
              <p className="text-gray-500 max-w-md">
                基于企业知识库，为您提供精准的智能问答服务。支持文档上传、知识检索和多轮对话。
              </p>
            </div>
          )}

          <div className="max-w-3xl mx-auto p-4 space-y-4">
            {messages.map((msg, i) => (
              <div key={i} className={`flex gap-3 ${msg.role === 'user' ? 'justify-end' : ''}`}>
                {msg.role === 'assistant' && (
                  <div className="w-8 h-8 bg-primary-600/20 rounded-lg flex items-center justify-center flex-shrink-0 mt-1">
                    <Bot size={16} className="text-primary-400" />
                  </div>
                )}
                <div
                  className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                    msg.role === 'user'
                      ? 'bg-primary-600 text-white'
                      : 'bg-gray-800 text-gray-200 border border-gray-700'
                  }`}
                >
                  {msg.role === 'assistant' ? (
                    <div className="markdown-body">
                      <ReactMarkdown remarkPlugins={[remarkGfm]}>{msg.content}</ReactMarkdown>
                    </div>
                  ) : (
                    msg.content
                  )}
                </div>
                {msg.role === 'user' && (
                  <div className="w-8 h-8 bg-gray-700 rounded-lg flex items-center justify-center flex-shrink-0 mt-1">
                    <User size={16} className="text-gray-300" />
                  </div>
                )}
              </div>
            ))}

            {/* Streaming message */}
            {streamingContent && (
              <div className="flex gap-3">
                <div className="w-8 h-8 bg-primary-600/20 rounded-lg flex items-center justify-center flex-shrink-0 mt-1">
                  <Bot size={16} className="text-primary-400" />
                </div>
                <div className="max-w-[80%] rounded-2xl px-4 py-3 text-sm bg-gray-800 text-gray-200 border border-gray-700">
                  <div className="markdown-body">
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>{streamingContent}</ReactMarkdown>
                  </div>
                  <span className="typing-cursor" />
                </div>
              </div>
            )}

            {loading && !streamingContent && (
              <div className="flex gap-3">
                <div className="w-8 h-8 bg-primary-600/20 rounded-lg flex items-center justify-center flex-shrink-0">
                  <Bot size={16} className="text-primary-400" />
                </div>
                <div className="bg-gray-800 border border-gray-700 rounded-2xl px-4 py-3">
                  <Loader2 size={16} className="text-primary-400 animate-spin" />
                </div>
              </div>
            )}

            <div ref={messagesEndRef} />
          </div>
        </div>

        {/* Input */}
        <div className="border-t border-gray-800 p-4">
          <div className="max-w-3xl mx-auto">
            <div className="flex items-end gap-2 bg-gray-800 border border-gray-700 rounded-xl p-2 focus-within:border-primary-500 transition-colors">
              <textarea
                ref={textareaRef}
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                placeholder="输入您的问题，Enter 发送，Shift+Enter 换行..."
                rows={1}
                className="flex-1 bg-transparent text-white text-sm resize-none outline-none px-2 py-1.5 max-h-32"
                style={{ height: 'auto', minHeight: '36px' }}
                onInput={(e) => {
                  const t = e.target as HTMLTextAreaElement
                  t.style.height = 'auto'
                  t.style.height = Math.min(t.scrollHeight, 128) + 'px'
                }}
              />
              <button
                onClick={handleSend}
                disabled={!input.trim() || loading}
                className="p-2 bg-primary-600 hover:bg-primary-700 disabled:opacity-30 disabled:cursor-not-allowed text-white rounded-lg transition-colors"
              >
                <Send size={16} />
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
