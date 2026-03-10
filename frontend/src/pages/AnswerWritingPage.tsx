import { useState } from 'react'
import api from '../lib/api'
import { PenTool, CheckCircle, AlertTriangle, Star, FileText } from 'lucide-react'

export default function AnswerWritingPage() {
  const [question, setQuestion] = useState('')
  const [topic, setTopic] = useState('')
  const [paper, setPaper] = useState('GS2')
  const [answer, setAnswer] = useState('')
  const [wordLimit, setWordLimit] = useState(150)
  const [result, setResult] = useState<any>(null)
  const [loading, setLoading] = useState(false)

  const wordCount = answer.trim().split(/\s+/).filter(Boolean).length

  const evaluate = async () => {
    setLoading(true)
    try {
      const { data } = await api.post('/answers/evaluate', {
        question_text: question,
        topic,
        paper,
        answer_text: answer,
        word_limit: wordLimit,
      })
      setResult(data)
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Evaluation failed')
    } finally {
      setLoading(false)
    }
  }

  const scoreColor = (s: number) => s >= 7 ? 'text-green-600' : s >= 5 ? 'text-yellow-600' : 'text-red-600'

  return (
    <div className="max-w-3xl space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Answer Writing Practice</h1>
        <p className="text-sm text-gray-500 mt-1">Get AI evaluation on UPSC Mains-style answers</p>
      </div>

      <div className="card space-y-4">
        <div>
          <label className="label">Question</label>
          <textarea className="input min-h-[80px]" value={question} onChange={e => setQuestion(e.target.value)}
            placeholder="e.g., Discuss the significance of Fundamental Rights in maintaining democratic ethos in India." />
        </div>

        <div className="grid grid-cols-3 gap-4">
          <div>
            <label className="label">Topic</label>
            <input className="input" value={topic} onChange={e => setTopic(e.target.value)} placeholder="e.g., Polity" />
          </div>
          <div>
            <label className="label">Paper</label>
            <select className="input" value={paper} onChange={e => setPaper(e.target.value)}>
              {['GS1', 'GS2', 'GS3', 'GS4', 'Essay'].map(p => <option key={p}>{p}</option>)}
            </select>
          </div>
          <div>
            <label className="label">Word Limit</label>
            <select className="input" value={wordLimit} onChange={e => setWordLimit(+e.target.value)}>
              <option value={150}>150 words</option>
              <option value={250}>250 words</option>
            </select>
          </div>
        </div>

        <div>
          <div className="flex justify-between mb-1">
            <label className="label">Your Answer</label>
            <span className={`text-xs font-medium ${Math.abs(wordCount - wordLimit) <= 15 ? 'text-green-600' : 'text-orange-500'}`}>
              {wordCount} / {wordLimit} words
            </span>
          </div>
          <textarea className="input min-h-[200px]" value={answer} onChange={e => setAnswer(e.target.value)}
            placeholder="Write your UPSC Mains answer here…" />
        </div>

        <button onClick={evaluate} disabled={loading || answer.length < 20}
          className="btn-saffron w-full flex items-center justify-center gap-2">
          <PenTool className="w-5 h-5" />
          {loading ? 'Evaluating…' : 'Evaluate Answer'}
        </button>
      </div>

      {/* Results */}
      {result && (
        <div className="card space-y-5">
          <div className="flex items-center gap-2 text-lg font-semibold">
            <FileText className="w-5 h-5 text-primary-600" />
            Evaluation Report
          </div>

          {/* Score grid */}
          <div className="grid grid-cols-3 gap-3">
            {['relevance', 'structure', 'content_depth', 'examples', 'language', 'word_limit'].map(key => (
              <div key={key} className="text-center p-3 bg-gray-50 rounded-lg">
                <p className={`text-2xl font-bold ${scoreColor(result.scores[key])}`}>
                  {result.scores[key]}
                </p>
                <p className="text-xs text-gray-500 mt-1">{key.replace('_', ' ')}</p>
              </div>
            ))}
          </div>

          {/* Total */}
          <div className="text-center p-4 bg-primary-50 rounded-xl">
            <p className={`text-4xl font-bold ${scoreColor(result.scores.total)}`}>{result.scores.total}</p>
            <p className="text-sm text-primary-600 mt-1">Overall Score (out of 10)</p>
          </div>

          {/* Feedback */}
          <p className="text-sm text-gray-700 leading-relaxed">{result.feedback}</p>

          {/* Strengths & Improvements */}
          {result.strengths?.length > 0 && (
            <div>
              <h3 className="text-sm font-semibold text-green-700 flex items-center gap-1 mb-2">
                <CheckCircle className="w-4 h-4" /> Strengths
              </h3>
              <ul className="space-y-1">
                {result.strengths.map((s: string, i: number) => (
                  <li key={i} className="text-sm text-gray-600 flex items-start gap-2">
                    <Star className="w-4 h-4 text-green-400 mt-0.5 shrink-0" /> {s}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {result.improvements?.length > 0 && (
            <div>
              <h3 className="text-sm font-semibold text-orange-700 flex items-center gap-1 mb-2">
                <AlertTriangle className="w-4 h-4" /> Areas for Improvement
              </h3>
              <ul className="space-y-1">
                {result.improvements.map((s: string, i: number) => (
                  <li key={i} className="text-sm text-gray-600 flex items-start gap-2">
                    <span className="text-orange-400 mt-0.5">→</span> {s}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {result.model_answer && (
            <div>
              <h3 className="text-sm font-semibold text-primary-700 mb-2">📖 Model Answer</h3>
              <p className="text-sm text-gray-600 whitespace-pre-wrap bg-primary-50 p-4 rounded-lg">{result.model_answer}</p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
