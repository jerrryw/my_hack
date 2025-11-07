import { useState } from 'react'
import { api } from '../../api/client'

export default function SimulatorTab({ courseId }: { courseId: number }) {
  const [question, setQuestion] = useState('')
  const [response, setResponse] = useState<any>(null)
  const [loading, setLoading] = useState(false)

  const handleTest = async () => {
    if (!question.trim()) return

    setLoading(true)
    try {
      const { data } = await api.testSimulator(courseId, question)
      setResponse(data)
    } catch (err) {
      console.error('Simulator test failed', err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <div className="card" style={{ marginBottom: '2rem' }}>
        <h3 style={{ marginBottom: '1rem' }}>TA Simulator Console</h3>
        <p style={{ color: '#6b7280', marginBottom: '1.5rem' }}>
          Test how your AI TA would respond to student questions
        </p>

        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          <textarea
            className="input"
            rows={4}
            placeholder="Enter a student question to test..."
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
          />
          <button className="btn btn-primary" onClick={handleTest} disabled={loading}>
            {loading ? 'Testing...' : 'Test Question'}
          </button>
        </div>
      </div>

      {response && (
        <div className="card">
          <h3 style={{ marginBottom: '1rem' }}>TA Response</h3>

          {response.would_refuse && (
            <div style={{
              padding: '1rem',
              background: '#fee2e2',
              color: '#991b1b',
              borderRadius: '8px',
              marginBottom: '1rem'
            }}>
              This question would be refused due to policy violations
            </div>
          )}

          <div style={{ whiteSpace: 'pre-wrap', lineHeight: '1.6', marginBottom: '1.5rem' }}>
            {response.answer}
          </div>

          {response.sources && response.sources.length > 0 && (
            <div>
              <h4 style={{ marginBottom: '0.5rem' }}>Sources:</h4>
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                {response.sources.map((source: any, idx: number) => (
                  <div
                    key={idx}
                    style={{
                      padding: '0.75rem',
                      background: '#f9fafb',
                      borderRadius: '6px',
                      fontSize: '0.875rem'
                    }}
                  >
                    {source.material_name} - Page {source.page}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
