import { useState, useEffect } from 'react'
import { api } from '../../api/client'

export default function SettingsTab({ courseId }: { courseId: number }) {
  const [persona, setPersona] = useState('policy-first')
  const [customPolicy, setCustomPolicy] = useState('')
  const [allowedTopics, setAllowedTopics] = useState('')
  const [disallowedTopics, setDisallowedTopics] = useState('')
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    loadSettings()
  }, [courseId])

  const loadSettings = async () => {
    try {
      const { data } = await api.getCourse(courseId)
      setPersona(data.ta_persona || 'policy-first')
      setCustomPolicy(data.custom_policy_notes || '')
      setAllowedTopics((data.allowed_topics || []).join(', '))
      setDisallowedTopics((data.disallowed_topics || []).join(', '))
    } catch (err) {
      console.error('Failed to load settings', err)
    }
  }

  const handleSave = async () => {
    setSaving(true)
    try {
      await api.updateCourse(courseId, {
        ta_persona: persona,
        custom_policy_notes: customPolicy,
        allowed_topics: allowedTopics.split(',').map(t => t.trim()).filter(Boolean),
        disallowed_topics: disallowedTopics.split(',').map(t => t.trim()).filter(Boolean)
      })
      alert('Settings saved!')
    } catch (err) {
      console.error('Failed to save settings', err)
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="card">
      <h3 style={{ marginBottom: '2rem' }}>Course Settings</h3>

      <div style={{ display: 'flex', flexDirection: 'column', gap: '2rem' }}>
        <div>
          <label className="label">TA Persona / Tone</label>
          <select className="input" value={persona} onChange={(e) => setPersona(e.target.value)}>
            <option value="policy-first">Policy-First (Professional)</option>
            <option value="friendly">Friendly Explainer</option>
            <option value="scaffolded">Scaffolded / Tutoring (Socratic)</option>
          </select>
          <p style={{ fontSize: '0.875rem', color: '#6b7280', marginTop: '0.5rem' }}>
            {persona === 'policy-first' && 'Professional tone with clear policy enforcement'}
            {persona === 'friendly' && 'Warm and encouraging while maintaining boundaries'}
            {persona === 'scaffolded' && 'Asks guiding questions to help students discover answers'}
          </p>
        </div>

        <div>
          <label className="label">Custom Policy Notes</label>
          <textarea
            className="input"
            rows={4}
            placeholder="Add any specific policies or guidelines for your course..."
            value={customPolicy}
            onChange={(e) => setCustomPolicy(e.target.value)}
          />
        </div>

        <div>
          <label className="label">Allowed Topics (comma-separated)</label>
          <input
            type="text"
            className="input"
            placeholder="e.g., debugging, syntax, concepts"
            value={allowedTopics}
            onChange={(e) => setAllowedTopics(e.target.value)}
          />
        </div>

        <div>
          <label className="label">Disallowed Topics (comma-separated)</label>
          <input
            type="text"
            className="input"
            placeholder="e.g., exam solutions, assignment code"
            value={disallowedTopics}
            onChange={(e) => setDisallowedTopics(e.target.value)}
          />
        </div>

        <button className="btn btn-primary" onClick={handleSave} disabled={saving}>
          {saving ? 'Saving...' : 'Save Settings'}
        </button>
      </div>
    </div>
  )
}
