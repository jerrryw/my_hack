import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import { api } from '../../api/client'

interface Course {
  id: number
  name: string
  course_code: string
  term: string
  is_published: boolean
}

export default function CourseList() {
  const [courses, setCourses] = useState<Course[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadCourses()
  }, [])

  const loadCourses = async () => {
    try {
      const { data } = await api.getCourses()
      setCourses(data)
    } catch (err) {
      console.error('Failed to load courses', err)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div>Loading courses...</div>
  }

  return (
    <div>
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center', marginBottom: '2rem' }}>
        <h2>My Courses</h2>
        <Link to="/instructor/create-course" className="btn btn-primary">
          Create New Course
        </Link>
      </div>

      <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fill, minmax(300px, 1fr))', gap: '1.5rem' }}>
        {courses.map((course) => (
          <Link
            key={course.id}
            to={`/instructor/course/${course.id}`}
            style={{ textDecoration: 'none', color: 'inherit' }}
          >
            <div className="card" style={{ height: '100%', cursor: 'pointer', transition: 'transform 0.2s' }}>
              <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'start', marginBottom: '0.5rem' }}>
                <h3>{course.name}</h3>
                {course.is_published && (
                  <span style={{
                    padding: '0.25rem 0.5rem',
                    background: '#dcfce7',
                    color: '#166534',
                    borderRadius: '4px',
                    fontSize: '0.75rem'
                  }}>
                    Published
                  </span>
                )}
              </div>
              <p style={{ color: '#6b7280', marginBottom: '0.5rem' }}>{course.course_code}</p>
              <p style={{ color: '#9ca3af', fontSize: '0.875rem' }}>{course.term}</p>
            </div>
          </Link>
        ))}

        {courses.length === 0 && (
          <div className="card" style={{ gridColumn: '1 / -1', textAlign: 'center', padding: '3rem' }}>
            <h3>No courses yet</h3>
            <p style={{ color: '#6b7280', marginTop: '0.5rem' }}>Create your first course to get started!</p>
          </div>
        )}
      </div>
    </div>
  )
}
