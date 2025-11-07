import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { useAuthStore } from './store/authStore'
import Login from './pages/Login'
import Register from './pages/Register'
import InstructorDashboard from './pages/InstructorDashboard'
import StudentDashboard from './pages/StudentDashboard'
import './App.css'

function App() {
  const { user, isAuthenticated } = useAuthStore()

  return (
    <Router>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />

        <Route
          path="/instructor/*"
          element={
            isAuthenticated && user?.role === 'instructor' ? (
              <InstructorDashboard />
            ) : (
              <Navigate to="/login" />
            )
          }
        />

        <Route
          path="/student/*"
          element={
            isAuthenticated && user?.role === 'student' ? (
              <StudentDashboard />
            ) : (
              <Navigate to="/login" />
            )
          }
        />

        <Route
          path="/"
          element={
            isAuthenticated ? (
              user?.role === 'instructor' ? (
                <Navigate to="/instructor" />
              ) : (
                <Navigate to="/student" />
              )
            ) : (
              <Navigate to="/login" />
            )
          }
        />
      </Routes>
    </Router>
  )
}

export default App
