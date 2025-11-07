import { useState, useRef, useEffect } from 'react'
import { api } from '../../api/client'

interface Course {
  id: number
  name: string
  course_code: string
}

interface Message {
  role: 'user' | 'assistant'
  content: string
  sources?: any[]
  follow_up_suggestions?: string[]
}

export default function ChatInterface({ course }: { course: Course }) {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [simplified, setSimplified] = useState(false)
  const [loading, setLoading] = useState(false)
  const [quickInfo, setQuickInfo] = useState<any>(null)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const handleSend = async (question?: string) => {
    const questionText = question || input
    if (!questionText.trim() || loading) return

    const userMessage: Message = { role: 'user', content: questionText }
    setMessages(prev => [...prev, userMessage])
    setInput('')
    setLoading(true)

    try {
      const { data } = await api.askQuestion({
        question: questionText,
        course_id: course.id,
        simplified
      })

      const assistantMessage: Message = {
        role: 'assistant',
        content: data.answer,
        sources: data.sources,
        follow_up_suggestions: data.follow_up_suggestions
      }

      setMessages(prev => [...prev, assistantMessage])

      if (data.quick_info) {
        setQuickInfo(data.quick_info)
      }
    } catch (err) {
      console.error('Failed to get answer', err)
      const errorMessage: Message = {
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.'
      }
      setMessages(prev => [...prev, errorMessage])
    } finally {
      setLoading(false)
    }
  }

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  return (
    <div className="card" style={{ height: '70vh', display: 'flex', flexDirection: 'column' }}>
      <div style={{ borderBottom: '1px solid #e5e7eb', paddingBottom: '1rem', marginBottom: '1rem' }}>
        <h3>{course.name}</h3>
        <p style={{ color: '#6b7280', fontSize: '0.875rem' }}>{course.course_code}</p>

        {quickInfo && (
          <div style={{
            marginTop: '1rem',
            padding: '0.75rem',
            background: '#f0f9ff',
            borderRadius: '8px',
            fontSize: '0.875rem'
          }}>
            {quickInfo.office_hours && <div>Office Hours: {quickInfo.office_hours}</div>}
            {quickInfo.instructor_email && <div>Email: {quickInfo.instructor_email}</div>}
          </div>
        )}
      </div>

      {/* Messages */}
      <div style={{ flex: 1, overflowY: 'auto', marginBottom: '1rem' }}>
        {messages.length === 0 && (
          <div style={{ textAlign: 'center', color: '#6b7280', padding: '3rem' }}>
            <h4>Ask me anything about {course.name}!</h4>
            <p style={{ marginTop: '0.5rem', fontSize: '0.875rem' }}>
              I can help with concepts, clarify assignments, and point you to relevant materials.
            </p>
          </div>
        )}

        {messages.map((message, idx) => (
          <div
            key={idx}
            style={{
              marginBottom: '1.5rem',
              display: 'flex',
              justifyContent: message.role === 'user' ? 'flex-end' : 'flex-start'
            }}
          >
            <div
              style={{
                maxWidth: '80%',
                padding: '1rem',
                borderRadius: '12px',
                background: message.role === 'user' ? '#3b82f6' : '#f3f4f6',
                color: message.role === 'user' ? 'white' : 'black'
              }}
            >
              <div style={{ whiteSpace: 'pre-wrap', lineHeight: '1.6' }}>
                {message.content}
              </div>

              {message.sources && message.sources.length > 0 && (
                <div style={{ marginTop: '1rem', paddingTop: '1rem', borderTop: '1px solid #d1d5db' }}>
                  <div style={{ fontSize: '0.875rem', fontWeight: 'bold', marginBottom: '0.5rem' }}>
                    Sources:
                  </div>
                  {message.sources.map((source, sidx) => (
                    <div
                      key={sidx}
                      style={{
                        fontSize: '0.75rem',
                        padding: '0.5rem',
                        background: 'white',
                        borderRadius: '6px',
                        marginBottom: '0.25rem'
                      }}
                    >
                      {source.material_name} - Page {source.page}
                    </div>
                  ))}
                </div>
              )}

              {message.follow_up_suggestions && message.follow_up_suggestions.length > 0 && (
                <div style={{ marginTop: '1rem', display: 'flex', flexWrap: 'wrap', gap: '0.5rem' }}>
                  {message.follow_up_suggestions.map((suggestion, sidx) => (
                    <button
                      key={sidx}
                      onClick={() => handleSend(suggestion)}
                      style={{
                        padding: '0.5rem 0.75rem',
                        background: 'white',
                        border: '1px solid #d1d5db',
                        borderRadius: '6px',
                        fontSize: '0.75rem',
                        cursor: 'pointer'
                      }}
                    >
                      {suggestion}
                    </button>
                  ))}
                </div>
              )}
            </div>
          </div>
        ))}

        {loading && (
          <div style={{ textAlign: 'center', color: '#6b7280' }}>
            Thinking...
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input */}
      <div>
        <div style={{ display: 'flex', alignItems: 'center', gap: '0.5rem', marginBottom: '0.5rem' }}>
          <input
            type="checkbox"
            id="simplified"
            checked={simplified}
            onChange={(e) => setSimplified(e.target.checked)}
          />
          <label htmlFor="simplified" style={{ fontSize: '0.875rem', color: '#6b7280' }}>
            I'm new to this topic (simplified explanations)
          </label>
        </div>

        <div style={{ display: 'flex', gap: '0.5rem' }}>
          <textarea
            className="input"
            placeholder="Ask a question..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            rows={2}
            style={{ flex: 1 }}
          />
          <button
            className="btn btn-primary"
            onClick={() => handleSend()}
            disabled={loading || !input.trim()}
          >
            Send
          </button>
        </div>
      </div>
    </div>
  )
}
