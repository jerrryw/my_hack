import { useState, useEffect } from 'react'
import { api } from '../../api/client'

interface Analytics {
  total_questions: number
  total_refusals: number
  refusal_rate: number
  recent_qa: any[]
  top_topics: any[]
}

export default function AnalyticsTab({ courseId }: { courseId: number }) {
  const [analytics, setAnalytics] = useState<Analytics | null>(null)
  const [coverageGaps, setCoverageGaps] = useState<any>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadAnalytics()
  }, [courseId])

  const loadAnalytics = async () => {
    try {
      const { data } = await api.getAnalytics(courseId)
      setAnalytics(data)
    } catch (err) {
      console.error('Failed to load analytics', err)
    } finally {
      setLoading(false)
    }
  }

  const handleCoverageCheck = async () => {
    try {
      const { data } = await api.checkCoverage(courseId)
      setCoverageGaps(data)
    } catch (err) {
      console.error('Coverage check failed', err)
    }
  }

  if (loading) {
    return <div>Loading analytics...</div>
  }

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
      {/* Stats Overview */}
      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '1rem' }}>
        <div className="card">
          <div style={{ fontSize: '2rem', fontWeight: 'bold', color: '#3b82f6' }}>
            {analytics?.total_questions || 0}
          </div>
          <div style={{ color: '#6b7280' }}>Total Questions</div>
        </div>
        <div className="card">
          <div style={{ fontSize: '2rem', fontWeight: 'bold', color: '#ef4444' }}>
            {analytics?.total_refusals || 0}
          </div>
          <div style={{ color: '#6b7280' }}>Refusals</div>
        </div>
        <div className="card">
          <div style={{ fontSize: '2rem', fontWeight: 'bold', color: '#f59e0b' }}>
            {((analytics?.refusal_rate || 0) * 100).toFixed(1)}%
          </div>
          <div style={{ color: '#6b7280' }}>Refusal Rate</div>
        </div>
      </div>

      {/* Coverage Check */}
      <div className="card">
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
          <h3>Coverage Check</h3>
          <button className="btn btn-primary" onClick={handleCoverageCheck}>
            Run Coverage Check
          </button>
        </div>

        {coverageGaps && (
          <div>
            <p style={{ marginBottom: '1rem' }}>
              Coverage Score: {(coverageGaps.coverage_score * 100).toFixed(1)}%
            </p>
            {coverageGaps.gaps.length > 0 && (
              <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
                {coverageGaps.gaps.map((gap: any, idx: number) => (
                  <div
                    key={idx}
                    style={{
                      padding: '1rem',
                      background: '#fef3c7',
                      borderRadius: '8px'
                    }}
                  >
                    {gap.description}
                  </div>
                ))}
              </div>
            )}
          </div>
        )}
      </div>

      {/* Recent Q&A */}
      <div className="card">
        <h3 style={{ marginBottom: '1rem' }}>Recent Questions</h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {analytics?.recent_qa.map((qa: any) => (
            <div
              key={qa.id}
              style={{
                padding: '1rem',
                border: '1px solid #e5e7eb',
                borderRadius: '8px'
              }}
            >
              <div style={{ fontWeight: 'bold', marginBottom: '0.5rem' }}>
                Q: {qa.question_text}
              </div>
              {qa.is_refusal ? (
                <div style={{ color: '#ef4444' }}>
                  Refused: {qa.refusal_reason}
                </div>
              ) : (
                <div style={{ color: '#6b7280', fontSize: '0.875rem' }}>
                  A: {qa.answer_text?.substring(0, 150)}...
                </div>
              )}
            </div>
          ))}

          {(!analytics?.recent_qa || analytics.recent_qa.length === 0) && (
            <p style={{ textAlign: 'center', color: '#6b7280', padding: '2rem' }}>
              No questions yet
            </p>
          )}
        </div>
      </div>
    </div>
  )
}
