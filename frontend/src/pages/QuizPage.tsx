import { useState } from 'react'
import api from '../lib/api'
import { ClipboardList, Check, X, ChevronRight, Trophy, AlertCircle } from 'lucide-react'

interface MCQ {
  question: string
  options: { key: string; text: string }[]
  correct_key: string
  explanation: string
  difficulty: string
  topic: string
  is_pyq?: boolean
  pyq_year?: number
}

export default function QuizPage() {
  const [topic, setTopic] = useState('')
  const [paper, setPaper] = useState('GS1')
  const [difficulty, setDifficulty] = useState('medium')
  const [numQ, setNumQ] = useState(5)
  const [includePyq, setIncludePyq] = useState(false)
  const [questions, setQuestions] = useState<MCQ[]>([])
  const [current, setCurrent] = useState(0)
  const [answers, setAnswers] = useState<Record<number, string>>({})
  const [showResult, setShowResult] = useState(false)
  const [result, setResult] = useState<any>(null)
  const [loading, setLoading] = useState(false)
  const [submitted, setSubmitted] = useState(false)

  const generate = async () => {
    setLoading(true)
    setSubmitted(false)
    setShowResult(false)
    setResult(null)
    setAnswers({})
    setCurrent(0)
    try {
      const { data } = await api.post('/quiz/generate', {
        topic, paper, difficulty,
        num_questions: numQ,
        include_pyq: includePyq,
      })
      setQuestions(data)
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  const select = (key: string) => {
    if (submitted) return
    setAnswers(a => ({ ...a, [current]: key }))
  }

  const submit = async () => {
    const payload = questions.map((q, i) => ({
      question_id: i,
      selected: answers[i] || '',
      correct: q.correct_key,
      concept: q.topic,
    }))
    try {
      const { data } = await api.post('/quiz/submit', {
        topic, paper, difficulty,
        answers: payload,
        time_taken_seconds: 0,
      })
      setResult(data)
      setShowResult(true)
      setSubmitted(true)
    } catch (err) {
      console.error(err)
    }
  }

  const q = questions[current]

  if (questions.length === 0) {
    return (
      <div className="space-y-6 max-w-2xl">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Quiz Engine</h1>
          <p className="text-sm text-gray-500 mt-1">Practice UPSC-caliber MCQs with AI-powered generation</p>
        </div>

        <div className="card space-y-4">
          <div>
            <label className="label">Topic</label>
            <input className="input" value={topic} onChange={e => setTopic(e.target.value)}
              placeholder="e.g., Indian Polity, Economy, Environment" />
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label">Paper</label>
              <select className="input" value={paper} onChange={e => setPaper(e.target.value)}>
                {['GS1', 'GS2', 'GS3', 'GS4', 'GS2-CSAT'].map(p => <option key={p}>{p}</option>)}
              </select>
            </div>
            <div>
              <label className="label">Difficulty</label>
              <select className="input" value={difficulty} onChange={e => setDifficulty(e.target.value)}>
                {['easy', 'medium', 'hard'].map(d => <option key={d}>{d}</option>)}
              </select>
            </div>
          </div>

          <div className="grid grid-cols-2 gap-4">
            <div>
              <label className="label">Questions</label>
              <input type="number" className="input" min={1} max={25} value={numQ} onChange={e => setNumQ(+e.target.value)} />
            </div>
            <div className="flex items-end">
              <label className="flex items-center gap-2 cursor-pointer">
                <input type="checkbox" checked={includePyq} onChange={e => setIncludePyq(e.target.checked)}
                  className="w-4 h-4 text-primary-600 rounded" />
                <span className="text-sm text-gray-700">Include PYQs</span>
              </label>
            </div>
          </div>

          <button onClick={generate} disabled={loading || !topic.trim()} className="btn-primary w-full flex items-center justify-center gap-2">
            <ClipboardList className="w-5 h-5" />
            {loading ? 'Generating…' : 'Start Quiz'}
          </button>
        </div>
      </div>
    )
  }

  return (
    <div className="max-w-2xl space-y-6">
      {/* Progress */}
      <div className="flex items-center justify-between">
        <h1 className="text-lg font-semibold text-gray-900">{topic} Quiz</h1>
        <span className="text-sm text-gray-500">{current + 1} / {questions.length}</span>
      </div>
      <div className="w-full h-2 bg-gray-100 rounded-full">
        <div className="h-full bg-primary-500 rounded-full transition-all" style={{ width: `${((current + 1) / questions.length) * 100}%` }} />
      </div>

      {/* Question */}
      <div className="card">
        {q.is_pyq && <span className="inline-block text-xs font-medium text-saffron-500 bg-orange-50 px-2 py-0.5 rounded mb-2">PYQ {q.pyq_year}</span>}
        <p className="text-gray-800 font-medium whitespace-pre-wrap">{q.question}</p>

        <div className="mt-4 space-y-2">
          {q.options.map(opt => {
            const selected = answers[current] === opt.key
            const isCorrect = opt.key === q.correct_key
            let cls = 'border-gray-200 hover:bg-gray-50'
            if (submitted) {
              if (isCorrect) cls = 'border-green-300 bg-green-50'
              else if (selected && !isCorrect) cls = 'border-red-300 bg-red-50'
            } else if (selected) {
              cls = 'border-primary-300 bg-primary-50'
            }

            return (
              <button key={opt.key} onClick={() => select(opt.key)}
                className={`w-full text-left flex items-center gap-3 px-4 py-3 rounded-lg border transition-colors ${cls}`}>
                <span className="w-7 h-7 rounded-full border-2 flex items-center justify-center text-sm font-semibold shrink-0">
                  {opt.key}
                </span>
                <span className="text-sm text-gray-700">{opt.text}</span>
                {submitted && isCorrect && <Check className="w-5 h-5 text-green-600 ml-auto" />}
                {submitted && selected && !isCorrect && <X className="w-5 h-5 text-red-500 ml-auto" />}
              </button>
            )
          })}
        </div>

        {submitted && (
          <div className="mt-4 p-3 bg-blue-50 rounded-lg">
            <p className="text-sm text-blue-800"><strong>Explanation:</strong> {q.explanation}</p>
          </div>
        )}
      </div>

      {/* Navigation */}
      <div className="flex justify-between">
        <button onClick={() => setCurrent(c => Math.max(0, c - 1))} disabled={current === 0} className="btn-secondary">
          Previous
        </button>

        {current < questions.length - 1 ? (
          <button onClick={() => setCurrent(c => c + 1)} className="btn-primary flex items-center gap-1">
            Next <ChevronRight className="w-4 h-4" />
          </button>
        ) : !submitted ? (
          <button onClick={submit} className="btn-saffron">Submit Quiz</button>
        ) : (
          <button onClick={() => { setQuestions([]); setSubmitted(false) }} className="btn-primary">New Quiz</button>
        )}
      </div>

      {/* Result */}
      {showResult && result && (
        <div className="card text-center">
          <Trophy className="w-12 h-12 mx-auto text-yellow-500 mb-3" />
          <h2 className="text-2xl font-bold text-gray-900">{result.score}%</h2>
          <p className="text-gray-500">{result.correct} / {result.total} correct</p>
          {result.weak_concepts?.length > 0 && (
            <div className="mt-4 flex items-center justify-center gap-2 text-sm text-red-600">
              <AlertCircle className="w-4 h-4" />
              Revise: {result.weak_concepts.join(', ')}
            </div>
          )}
        </div>
      )}
    </div>
  )
}
