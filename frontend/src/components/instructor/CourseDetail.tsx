import { useState, useEffect } from 'react'
import { useParams, Routes, Route, Link } from 'react-router-dom'
import { api } from '../../api/client'
import MaterialsTab from './MaterialsTab'
import SettingsTab from './SettingsTab'
import SimulatorTab from './SimulatorTab'
import AnalyticsTab from './AnalyticsTab'

interface Course {
  id: number
  name: string
  course_code: string
  term: string
  is_published: boolean
}

export default function CourseDetail() {
  const { id } = useParams()
  const [course, setCourse] = useState<Course | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadCourse()
  }, [id])

  const loadCourse = async () => {
    try {
      const { data } = await api.getCourse(Number(id))
      setCourse(data)
    } catch (err) {
      console.error('Failed to load course', err)
    } finally {
      setLoading(false)
    }
  }

  const handlePublish = async () => {
    try {
      await api.publishCourse(Number(id))
      loadCourse()
    } catch (err) {
      console.error('Failed to publish course', err)
    }
  }

  if (loading) {
    return <div>Loading...</div>
  }

  if (!course) {
    return <div>Course not found</div>
  }

  return (
    <div>
      <div style={{ marginBottom: '2rem' }}>
        <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '1rem' }}>
          <div>
            <h2>{course.name}</h2>
            <p style={{ color: '#6b7280' }}>{course.course_code} - {course.term}</p>
          </div>
          {!course.is_published && (
            <button className="btn btn-primary" onClick={handlePublish}>
              Publish Course
            </button>
          )}
        </div>

        {/* Tabs */}
        <div style={{ display: 'flex', gap: '1rem', borderBottom: '1px solid #e5e7eb' }}>
          <Link
            to={`/instructor/course/${id}`}
            style={{
              padding: '0.75rem 1rem',
              textDecoration: 'none',
              color: 'inherit',
              borderBottom: '2px solid transparent'
            }}
          >
            Materials
          </Link>
          <Link
            to={`/instructor/course/${id}/settings`}
            style={{
              padding: '0.75rem 1rem',
              textDecoration: 'none',
              color: 'inherit',
              borderBottom: '2px solid transparent'
            }}
          >
            Settings
          </Link>
          <Link
            to={`/instructor/course/${id}/simulator`}
            style={{
              padding: '0.75rem 1rem',
              textDecoration: 'none',
              color: 'inherit',
              borderBottom: '2px solid transparent'
            }}
          >
            TA Simulator
          </Link>
          <Link
            to={`/instructor/course/${id}/analytics`}
            style={{
              padding: '0.75rem 1rem',
              textDecoration: 'none',
              color: 'inherit',
              borderBottom: '2px solid transparent'
            }}
          >
            Analytics
          </Link>
        </div>
      </div>

      <Routes>
        <Route path="/" element={<MaterialsTab courseId={Number(id)} />} />
        <Route path="/settings" element={<SettingsTab courseId={Number(id)} />} />
        <Route path="/simulator" element={<SimulatorTab courseId={Number(id)} />} />
        <Route path="/analytics" element={<AnalyticsTab courseId={Number(id)} />} />
      </Routes>
    </div>
  )
}
