import axios from 'axios'

const API_BASE = 'http://localhost:8000'

export const apiClient = axios.create({
  baseURL: API_BASE,
})

// Add auth token to requests
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// API methods
export const api = {
  // Auth
  login: (username: string, password: string) =>
    apiClient.post('/auth/token', new URLSearchParams({ username, password })),

  register: (data: { email: string; password: string; full_name?: string; role: string }) =>
    apiClient.post('/auth/register', data),

  getCurrentUser: () => apiClient.get('/auth/me'),

  // Courses
  getCourses: () => apiClient.get('/courses/'),

  getCourse: (id: number) => apiClient.get(`/courses/${id}`),

  createCourse: (data: { name: string; course_code: string; term: string }) =>
    apiClient.post('/courses/', data),

  updateCourse: (id: number, data: any) =>
    apiClient.patch(`/courses/${id}`, data),

  uploadMaterial: (courseId: number, file: File, materialType: string) => {
    const formData = new FormData()
    formData.append('file', file)
    formData.append('material_type', materialType)
    return apiClient.post(`/courses/${courseId}/materials`, formData)
  },

  getMaterials: (courseId: number) =>
    apiClient.get(`/courses/${courseId}/materials`),

  publishCourse: (courseId: number) =>
    apiClient.post(`/courses/${courseId}/publish`),

  // Chat (Student)
  askQuestion: (data: { question: string; course_id: number; simplified?: boolean }) =>
    apiClient.post('/chat/', data),

  // Instructor Tools
  testSimulator: (courseId: number, question: string) =>
    apiClient.post('/instructor/simulator', { course_id: courseId, test_question: question }),

  checkCoverage: (courseId: number) =>
    apiClient.get(`/instructor/courses/${courseId}/coverage-check`),

  generateStudyPack: (materialId: number) =>
    apiClient.post(`/instructor/materials/${materialId}/study-pack`),

  getAnalytics: (courseId: number) =>
    apiClient.get(`/instructor/courses/${courseId}/analytics`),
}
