import { useState, useEffect } from 'react'
import { Routes, Route, Link, useNavigate } from 'react-router-dom'
import { useAuthStore } from '../store/authStore'
import { api } from '../api/client'
import CourseList from '../components/instructor/CourseList'
import CourseDetail from '../components/instructor/CourseDetail'
import CreateCourse from '../components/instructor/CreateCourse'

export default function InstructorDashboard() {
  const { user, logout } = useAuthStore()
  const navigate = useNavigate()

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
        <h2>AI TA - Instructor Dashboard</h2>
        <div style={{ display: 'flex', gap: '1rem', alignItems: 'center' }}>
          <span>{user?.full_name || user?.email}</span>
          <button className="btn btn-secondary" onClick={handleLogout}>
            Logout
          </button>
        </div>
      </header>

      <div className="container">
        <Routes>
          <Route path="/" element={<CourseList />} />
          <Route path="/create-course" element={<CreateCourse />} />
          <Route path="/course/:id/*" element={<CourseDetail />} />
        </Routes>
      </div>
    </div>
  )
}
