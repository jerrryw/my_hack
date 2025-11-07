import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import { api } from '../api/client'
import ChatInterface from '../components/student/ChatInterface'

interface Course {
  id: number
  name: string
  course_code: string
  term: string
}

export default function StudentDashboard() {
  const [courses, setCourses] = useState<Course[]>([])
  const [selectedCourse, setSelectedCourse] = useState<Course | null>(null)
  const { user, logout } = useAuthStore()
  const navigate = useNavigate()

  useEffect(() => {
    loadCourses()
  }, [])

  const loadCourses = async () => {
    try {
      const { data } = await api.getCourses()
      setCourses(data)
    } catch (err) {
      console.error('Failed to load courses', err)
    }
  }

  const handleLogout = () => {
    logout()
    navigate('/login')
  }

  return (
    <div>
      <header style={{
        background: 'white',
        borderBottom: '1px solid #e5e7eb',
        padding: '1rem 2rem',
        display: 'flex',
        justifyContent: 'space-between',
        alignItems: 'center'
      }}>
        <h2>AI Teaching Assistant</h2>
        <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
          <span>{user?.full_name || user?.email}</span>
          <button className="btn btn-secondary" onClick={handleLogout}>
            Logout
          </button>
        </div>
      </header>

      <div className="container">
        <div style={{ display: 'grid', gridTemplateColumns: '300px 1fr', gap: '2rem', marginTop: '2rem' }}>
          {/* Course List Sidebar */}
          <div className="card">
            <h3 style={{ marginBottom: '1rem' }}>My Courses</h3>
            <div style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
              {courses.map((course) => (
                <button
                  key={course.id}
                  onClick={() => setSelectedCourse(course)}
                  style={{
                    padding: '1rem',
                    background: selectedCourse?.id === course.id ? '#eff6ff' : '#f9fafb',
                    border: '1px solid #e5e7eb',
                    borderRadius: '8px',
                    textAlign: 'left',
                    fontWeight: selectedCourse?.id === course.id ? 'bold' : 'normal'
                  }}
                >
                  <div>{course.name}</div>
                  <div style={{ fontSize: '0.875rem', color: '#6b7280' }}>
                    {course.course_code} - {course.term}
                  </div>
                </button>
              ))}
            </div>
          </div>

          {/* Chat Interface */}
          <div>
            {selectedCourse ? (
              <ChatInterface course={selectedCourse} />
            ) : (
              <div className="card" style={{ textAlign: 'center', padding: '3rem' }}>
                <h3>Select a course to start asking questions</h3>
              </div>
            )}
          </div>
        </div>
      </div>
    </div>
  )
}
