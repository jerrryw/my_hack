import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { api } from '../../api/client'

export default function CreateCourse() {
  const [name, setName] = useState('')
  const [courseCode, setCourseCode] = useState('')
  const [term, setTerm] = useState('')
  const [error, setError] = useState('')
  const [loading, setLoading] = useState(false)

  const navigate = useNavigate()

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    setLoading(true)

    try {
      const { data } = await api.createCourse({ name, course_code: courseCode, term })
      navigate(`/instructor/course/${data.id}`)
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to create course')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div>
      <h2 style={{ marginBottom: '2rem' }}>Create New Course</h2>

      <div className="card" style={{ maxWidth: '600px' }}>
        <form onSubmit={handleSubmit} style={{ display: 'flex', flexDirection: 'column', gap: '1.5rem' }}>
          {error && (
            <div style={{ padding: '0.75rem', background: '#fee2e2', color: '#991b1b', borderRadius: '8px' }}>
              {error}
            </div>
          )}

          <div>
            <label className="label">Course Name</label>
            <input
              type="text"
              className="input"
              placeholder="e.g., Introduction to Computer Science"
              value={name}
              onChange={(e) => setName(e.target.value)}
              required
            />
          </div>

          <div>
            <label className="label">Course Code</label>
            <input
              type="text"
              className="input"
              placeholder="e.g., CS101"
              value={courseCode}
              onChange={(e) => setCourseCode(e.target.value)}
              required
            />
          </div>

          <div>
            <label className="label">Term</label>
            <input
              type="text"
              className="input"
              placeholder="e.g., Fall 2024"
              value={term}
              onChange={(e) => setTerm(e.target.value)}
              required
            />
          </div>

          <div style={{ display: 'flex', gap: '1rem' }}>
            <button type="submit" className="btn btn-primary" disabled={loading}>
              {loading ? 'Creating...' : 'Create Course'}
            </button>
            <button
              type="button"
              className="btn btn-secondary"
              onClick={() => navigate('/instructor')}
            >
              Cancel
            </button>
          </div>
        </form>
      </div>
    </div>
  )
}
