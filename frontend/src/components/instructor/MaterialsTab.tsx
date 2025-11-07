import { useState, useEffect } from 'react'
import { api } from '../../api/client'

interface Material {
  id: number
  filename: string
  material_type: string
  processing_status: string
  uploaded_at: string
  summary?: string
  key_points?: string[]
}

export default function MaterialsTab({ courseId }: { courseId: number }) {
  const [materials, setMaterials] = useState<Material[]>([])
  const [uploading, setUploading] = useState(false)
  const [selectedType, setSelectedType] = useState('lecture')

  useEffect(() => {
    loadMaterials()
  }, [courseId])

  const loadMaterials = async () => {
    try {
      const { data } = await api.getMaterials(courseId)
      setMaterials(data)
    } catch (err) {
      console.error('Failed to load materials', err)
    }
  }

  const handleUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (!file) return

    setUploading(true)
    try {
      await api.uploadMaterial(courseId, file, selectedType)
      loadMaterials()
    } catch (err) {
      console.error('Upload failed', err)
    } finally {
      setUploading(false)
    }
  }

  const handleGenerateStudyPack = async (materialId: number) => {
    try {
      const { data } = await api.generateStudyPack(materialId)
      alert('Study pack generated!')
      loadMaterials()
    } catch (err) {
      console.error('Failed to generate study pack', err)
    }
  }

  return (
    <div>
      <div className="card" style={{ marginBottom: '2rem' }}>
        <h3 style={{ marginBottom: '1rem' }}>Upload Material</h3>
        <div style={{ display: 'flex', gap: '1rem', alignItems: 'end' }}>
          <div style={{ flex: 1 }}>
            <label className="label">Material Type</label>
            <select
              className="input"
              value={selectedType}
              onChange={(e) => setSelectedType(e.target.value)}
            >
              <option value="syllabus">Syllabus</option>
              <option value="lecture">Lecture Slides</option>
              <option value="assignment">Assignment</option>
              <option value="transcript">Lecture Transcript</option>
            </select>
          </div>
          <div style={{ flex: 1 }}>
            <label className="btn btn-primary" style={{ display: 'block', textAlign: 'center' }}>
              {uploading ? 'Uploading...' : 'Choose PDF File'}
              <input
                type="file"
                accept=".pdf"
                onChange={handleUpload}
                disabled={uploading}
                style={{ display: 'none' }}
              />
            </label>
          </div>
        </div>
      </div>

      <div className="card">
        <h3 style={{ marginBottom: '1rem' }}>Uploaded Materials</h3>
        <div style={{ display: 'flex', flexDirection: 'column', gap: '1rem' }}>
          {materials.map((material) => (
            <div
              key={material.id}
              style={{
                padding: '1rem',
                border: '1px solid #e5e7eb',
                borderRadius: '8px',
                display: 'flex',
                justifyContent: 'space-between',
                alignItems: 'center'
              }}
            >
              <div>
                <div style={{ fontWeight: 'bold' }}>{material.filename}</div>
                <div style={{ color: '#6b7280', fontSize: '0.875rem' }}>
                  {material.material_type} - {material.processing_status}
                </div>
                {material.summary && (
                  <div style={{ marginTop: '0.5rem', fontSize: '0.875rem', color: '#4b5563' }}>
                    {material.summary.substring(0, 100)}...
                  </div>
                )}
              </div>
              {material.processing_status === 'completed' && material.material_type === 'lecture' && (
                <button
                  className="btn btn-primary"
                  onClick={() => handleGenerateStudyPack(material.id)}
                  style={{ fontSize: '0.875rem' }}
                >
                  Generate Study Pack
                </button>
              )}
            </div>
          ))}

          {materials.length === 0 && (
            <p style={{ textAlign: 'center', color: '#6b7280', padding: '2rem' }}>
              No materials uploaded yet
            </p>
          )}
        </div>
      </div>
    </div>
  )
}
