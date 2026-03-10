import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import api from '../lib/api'
import { GraduationCap, ArrowRight, ArrowLeft } from 'lucide-react'

const OPTIONAL_SUBJECTS = [
  'Agriculture', 'Anthropology', 'Chemistry', 'Civil Engineering', 'Commerce and Accountancy',
  'Economics', 'Electrical Engineering', 'Geography', 'Geology', 'History', 'Law',
  'Management', 'Mathematics', 'Mechanical Engineering', 'Medical Science', 'Philosophy',
  'Physics', 'Political Science and International Relations', 'Psychology',
  'Public Administration', 'Sociology', 'Statistics', 'Zoology',
]

const WEAK_AREAS = [
  'History', 'Geography', 'Polity', 'Economy', 'Environment', 'Science',
  'Ethics', 'International Relations', 'Governance', 'Indian Society',
]

export default function OnboardingPage() {
  const { refreshProfile } = useAuth()
  const navigate = useNavigate()
  const [step, setStep] = useState(1)
  const [loading, setLoading] = useState(false)
  const [form, setForm] = useState({
    exam_track: 'UPSC_CSE',
    target_exam_date: '',
    daily_hours: 6,
    level: 'beginner',
    preferred_language: 'english',
    optional_subject: '',
    weak_areas: {} as Record<string, number>,
  })

  const toggleWeak = (area: string) => {
    const next = { ...form.weak_areas }
    if (next[area]) delete next[area]
    else next[area] = 0.8
    setForm({ ...form, weak_areas: next })
  }

  const handleSubmit = async () => {
    setLoading(true)
    try {
      await api.put('/auth/onboard', form)
      await refreshProfile()
      navigate('/')
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-orange-50 flex items-center justify-center p-4">
      <div className="card max-w-xl w-full">
        <div className="flex items-center gap-3 mb-6">
          <GraduationCap className="w-8 h-8 text-saffron-500" />
          <h1 className="text-xl font-bold text-gray-900">Let's personalise your preparation</h1>
        </div>

        {/* Progress bar */}
        <div className="flex gap-2 mb-8">
          {[1, 2, 3].map(s => (
            <div key={s} className={`h-1.5 flex-1 rounded-full ${s <= step ? 'bg-primary-500' : 'bg-gray-200'}`} />
          ))}
        </div>

        {step === 1 && (
          <div className="space-y-5">
            <h2 className="text-lg font-semibold">Exam Details</h2>

            <div>
              <label className="label">Target Exam Date</label>
              <input type="date" className="input" value={form.target_exam_date} onChange={e => setForm({ ...form, target_exam_date: e.target.value })} />
            </div>

            <div>
              <label className="label">Daily Study Hours</label>
              <input type="range" min={1} max={14} value={form.daily_hours} onChange={e => setForm({ ...form, daily_hours: +e.target.value })} className="w-full" />
              <p className="text-sm text-gray-500 mt-1">{form.daily_hours} hours/day</p>
            </div>

            <div>
              <label className="label">Current Level</label>
              <div className="grid grid-cols-3 gap-3">
                {['beginner', 'intermediate', 'advanced'].map(l => (
                  <button key={l} onClick={() => setForm({ ...form, level: l })}
                    className={`px-3 py-2 rounded-lg text-sm font-medium border transition-colors ${form.level === l ? 'bg-primary-50 border-primary-300 text-primary-700' : 'bg-white border-gray-200 text-gray-600 hover:bg-gray-50'}`}>
                    {l.charAt(0).toUpperCase() + l.slice(1)}
                  </button>
                ))}
              </div>
            </div>
          </div>
        )}

        {step === 2 && (
          <div className="space-y-5">
            <h2 className="text-lg font-semibold">What are your weak areas?</h2>
            <p className="text-sm text-gray-500">Select topics you find challenging. We'll focus more on these.</p>
            <div className="flex flex-wrap gap-2">
              {WEAK_AREAS.map(area => (
                <button key={area} onClick={() => toggleWeak(area)}
                  className={`px-3 py-1.5 rounded-full text-sm font-medium border transition-colors ${form.weak_areas[area] ? 'bg-red-50 border-red-300 text-red-700' : 'bg-white border-gray-200 text-gray-600 hover:bg-gray-50'}`}>
                  {area}
                </button>
              ))}
            </div>
          </div>
        )}

        {step === 3 && (
          <div className="space-y-5">
            <h2 className="text-lg font-semibold">Preferences</h2>

            <div>
              <label className="label">Preferred Language</label>
              <div className="grid grid-cols-3 gap-3">
                {['english', 'hindi', 'hinglish'].map(l => (
                  <button key={l} onClick={() => setForm({ ...form, preferred_language: l })}
                    className={`px-3 py-2 rounded-lg text-sm font-medium border transition-colors ${form.preferred_language === l ? 'bg-primary-50 border-primary-300 text-primary-700' : 'bg-white border-gray-200 text-gray-600 hover:bg-gray-50'}`}>
                    {l.charAt(0).toUpperCase() + l.slice(1)}
                  </button>
                ))}
              </div>
            </div>

            <div>
              <label className="label">Optional Subject</label>
              <select className="input" value={form.optional_subject} onChange={e => setForm({ ...form, optional_subject: e.target.value })}>
                <option value="">Select optional…</option>
                {OPTIONAL_SUBJECTS.map(s => <option key={s} value={s}>{s}</option>)}
              </select>
            </div>
          </div>
        )}

        {/* Navigation */}
        <div className="flex justify-between mt-8">
          <button onClick={() => setStep(s => s - 1)} disabled={step === 1}
            className="btn-secondary flex items-center gap-1 disabled:opacity-30">
            <ArrowLeft className="w-4 h-4" /> Back
          </button>

          {step < 3 ? (
            <button onClick={() => setStep(s => s + 1)} disabled={step === 1 && !form.target_exam_date}
              className="btn-primary flex items-center gap-1">
              Next <ArrowRight className="w-4 h-4" />
            </button>
          ) : (
            <button onClick={handleSubmit} disabled={loading} className="btn-saffron flex items-center gap-1">
              {loading ? 'Saving…' : 'Start Preparation'} 🚀
            </button>
          )}
        </div>
      </div>
    </div>
  )
}
