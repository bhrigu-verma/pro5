import { useState } from 'react'
import api from '../lib/api'
import { BrainCircuit, Lightbulb, Target, Send, BookOpen } from 'lucide-react'

export default function TeachPage() {
  const [topic, setTopic] = useState('')
  const [level, setLevel] = useState('beginner')
  const [language, setLanguage] = useState('english')
  const [followUp, setFollowUp] = useState('')
  const [result, setResult] = useState<any>(null)
  const [loading, setLoading] = useState(false)

  const explain = async (fup?: string) => {
    if (!topic.trim()) return
    setLoading(true)
    try {
      const { data } = await api.post('/teach/explain', {
        topic,
        level,
        language,
        follow_up: fup || undefined,
      })
      setResult(data)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const handleFollowUp = () => {
    if (followUp.trim()) {
      explain(followUp)
      setFollowUp('')
    }
  }

  return (
    <div className="space-y-6 max-w-3xl">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">AI Teaching Engine</h1>
        <p className="text-sm text-gray-500 mt-1">Get personalized explanations for any UPSC topic</p>
      </div>

      <div className="card space-y-4">
        <div>
          <label className="label">Topic</label>
          <input className="input" value={topic} onChange={e => setTopic(e.target.value)}
            placeholder="e.g., Fundamental Rights, GST, Climate Change" />
        </div>

        <div className="grid grid-cols-2 gap-4">
          <div>
            <label className="label">Level</label>
            <div className="flex gap-2">
              {['beginner', 'intermediate', 'exam-ready'].map(l => (
                <button key={l} onClick={() => setLevel(l)}
                  className={`flex-1 py-2 rounded-lg text-xs font-medium border transition-colors ${level === l ? 'bg-primary-50 border-primary-300 text-primary-700' : 'bg-white border-gray-200 text-gray-500 hover:bg-gray-50'}`}>
                  {l === 'exam-ready' ? 'Exam Ready' : l.charAt(0).toUpperCase() + l.slice(1)}
                </button>
              ))}
            </div>
          </div>
          <div>
            <label className="label">Language</label>
            <div className="flex gap-2">
              {['english', 'hindi', 'hinglish'].map(l => (
                <button key={l} onClick={() => setLanguage(l)}
                  className={`flex-1 py-2 rounded-lg text-xs font-medium border transition-colors ${language === l ? 'bg-primary-50 border-primary-300 text-primary-700' : 'bg-white border-gray-200 text-gray-500 hover:bg-gray-50'}`}>
                  {l.charAt(0).toUpperCase() + l.slice(1)}
                </button>
              ))}
            </div>
          </div>
        </div>

        <button onClick={() => explain()} disabled={loading || !topic.trim()} className="btn-primary w-full flex items-center justify-center gap-2">
          <BrainCircuit className="w-5 h-5" />
          {loading ? 'Thinking…' : 'Explain'}
        </button>
      </div>

      {result && (
        <div className="card space-y-5">
          <div className="flex items-center gap-2 text-primary-700 font-semibold">
            <BookOpen className="w-5 h-5" />
            {result.topic} — {result.level}
          </div>

          <div className="prose prose-sm max-w-none text-gray-700 whitespace-pre-wrap">
            {result.explanation}
          </div>

          {result.key_points?.length > 0 && (
            <div>
              <h3 className="text-sm font-semibold text-gray-800 flex items-center gap-1 mb-2">
                <Lightbulb className="w-4 h-4 text-yellow-500" /> Key Points
              </h3>
              <ul className="space-y-1">
                {result.key_points.map((p: string, i: number) => (
                  <li key={i} className="text-sm text-gray-600 flex items-start gap-2">
                    <span className="text-primary-400 mt-1">▸</span> {p}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {result.exam_tips?.length > 0 && (
            <div>
              <h3 className="text-sm font-semibold text-gray-800 flex items-center gap-1 mb-2">
                <Target className="w-4 h-4 text-red-500" /> Exam Tips
              </h3>
              <ul className="space-y-1">
                {result.exam_tips.map((t: string, i: number) => (
                  <li key={i} className="text-sm text-gray-600 flex items-start gap-2">
                    <span className="text-red-400 mt-1">⚡</span> {t}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Follow-up */}
          <div className="flex gap-2 pt-3 border-t border-gray-100">
            <input className="input flex-1" value={followUp} onChange={e => setFollowUp(e.target.value)}
              placeholder="Ask a follow-up question…" onKeyDown={e => e.key === 'Enter' && handleFollowUp()} />
            <button onClick={handleFollowUp} disabled={loading || !followUp.trim()} className="btn-primary px-3">
              <Send className="w-4 h-4" />
            </button>
          </div>
        </div>
      )}
    </div>
  )
}
