import { useEffect, useState } from 'react'
import api from '../lib/api'
import { BarChart3, Target, Flame, TrendingUp, BookOpen } from 'lucide-react'

export default function AnalyticsPage() {
  const [summary, setSummary] = useState<any>(null)
  const [topicProgress, setTopicProgress] = useState<any[]>([])
  const [answerTrends, setAnswerTrends] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([
      api.get('/analytics/summary'),
      api.get('/analytics/topic-progress'),
      api.get('/analytics/answer-trends'),
    ]).then(([s, tp, at]) => {
      setSummary(s.data)
      setTopicProgress(tp.data)
      setAnswerTrends(at.data)
    }).catch(() => {}).finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="flex justify-center py-20"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" /></div>

  if (!summary) return <div className="card text-center py-8"><p className="text-gray-500">No data yet. Start practicing!</p></div>

  const readinessColor = summary.readiness === 'high' ? 'text-green-600 bg-green-50' : summary.readiness === 'moderate' ? 'text-yellow-600 bg-yellow-50' : 'text-red-600 bg-red-50'

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Performance Analytics</h1>

      {/* Overview cards */}
      <div className="grid grid-cols-2 lg:grid-cols-5 gap-4">
        <div className="card text-center">
          <Target className="w-6 h-6 mx-auto text-primary-500 mb-2" />
          <p className={`text-3xl font-bold ${summary.readiness === 'high' ? 'text-green-600' : summary.readiness === 'moderate' ? 'text-yellow-600' : 'text-red-600'}`}>
            {summary.readiness_score}%
          </p>
          <p className="text-xs text-gray-500 mt-1">Readiness</p>
          <span className={`inline-block mt-2 text-xs font-medium px-2 py-0.5 rounded-full ${readinessColor}`}>
            {summary.readiness}
          </span>
        </div>
        <div className="card text-center">
          <Flame className="w-6 h-6 mx-auto text-orange-500 mb-2" />
          <p className="text-3xl font-bold text-gray-800">{summary.daily_streak}</p>
          <p className="text-xs text-gray-500 mt-1">Day Streak</p>
        </div>
        <div className="card text-center">
          <BarChart3 className="w-6 h-6 mx-auto text-blue-500 mb-2" />
          <p className="text-3xl font-bold text-gray-800">{summary.total_quizzes}</p>
          <p className="text-xs text-gray-500 mt-1">Quizzes</p>
        </div>
        <div className="card text-center">
          <BookOpen className="w-6 h-6 mx-auto text-purple-500 mb-2" />
          <p className="text-3xl font-bold text-gray-800">{summary.total_answers_evaluated}</p>
          <p className="text-xs text-gray-500 mt-1">Answers Evaluated</p>
        </div>
        <div className="card text-center">
          <TrendingUp className="w-6 h-6 mx-auto text-green-500 mb-2" />
          <p className="text-3xl font-bold text-gray-800">{summary.study_hours_this_week}h</p>
          <p className="text-xs text-gray-500 mt-1">This Week</p>
        </div>
      </div>

      {/* Weak & Strong Topics */}
      <div className="grid lg:grid-cols-2 gap-6">
        <div className="card">
          <h2 className="text-lg font-semibold text-red-700 mb-4">🔴 Weak Topics</h2>
          {summary.weak_topics?.length > 0 ? (
            <div className="space-y-3">
              {summary.weak_topics.map((t: any, i: number) => (
                <div key={i} className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-800">{t.topic}</p>
                    <p className="text-xs text-gray-400">{t.paper} • {t.attempts} attempts</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <div className="w-20 h-2 bg-gray-100 rounded-full overflow-hidden">
                      <div className="h-full bg-red-400 rounded-full" style={{ width: `${t.avg_score}%` }} />
                    </div>
                    <span className="text-sm font-medium text-red-600 w-10 text-right">{t.avg_score}%</span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-gray-400">No data yet</p>
          )}
        </div>

        <div className="card">
          <h2 className="text-lg font-semibold text-green-700 mb-4">🟢 Strong Topics</h2>
          {summary.strong_topics?.length > 0 ? (
            <div className="space-y-3">
              {summary.strong_topics.map((t: any, i: number) => (
                <div key={i} className="flex items-center justify-between">
                  <div>
                    <p className="text-sm font-medium text-gray-800">{t.topic}</p>
                    <p className="text-xs text-gray-400">{t.paper} • {t.attempts} attempts</p>
                  </div>
                  <div className="flex items-center gap-2">
                    <div className="w-20 h-2 bg-gray-100 rounded-full overflow-hidden">
                      <div className="h-full bg-green-400 rounded-full" style={{ width: `${t.avg_score}%` }} />
                    </div>
                    <span className="text-sm font-medium text-green-600 w-10 text-right">{t.avg_score}%</span>
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className="text-sm text-gray-400">No data yet</p>
          )}
        </div>
      </div>

      {/* Topic progress table */}
      {topicProgress.length > 0 && (
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Topic-wise Progress</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead>
                <tr className="text-left border-b border-gray-200">
                  <th className="pb-2 font-medium text-gray-500">Topic</th>
                  <th className="pb-2 font-medium text-gray-500">Paper</th>
                  <th className="pb-2 font-medium text-gray-500">Avg Score</th>
                  <th className="pb-2 font-medium text-gray-500">Best</th>
                  <th className="pb-2 font-medium text-gray-500">Attempts</th>
                  <th className="pb-2 font-medium text-gray-500">Trend</th>
                </tr>
              </thead>
              <tbody>
                {topicProgress.map((t, i) => (
                  <tr key={i} className="border-b border-gray-50">
                    <td className="py-2 font-medium text-gray-800">{t.topic}</td>
                    <td className="py-2 text-gray-600">{t.paper}</td>
                    <td className="py-2"><span className={t.avg_score >= 70 ? 'text-green-600' : t.avg_score >= 50 ? 'text-yellow-600' : 'text-red-600'}>{t.avg_score}%</span></td>
                    <td className="py-2 text-gray-600">{t.best_score}%</td>
                    <td className="py-2 text-gray-600">{t.attempts}</td>
                    <td className="py-2"><span className={`text-xs px-2 py-0.5 rounded-full ${t.trend === 'improving' ? 'bg-green-50 text-green-600' : 'bg-gray-50 text-gray-500'}`}>{t.trend}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* Answer trends */}
      {answerTrends.length > 0 && (
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">Answer Writing Trends</h2>
          <div className="space-y-2">
            {answerTrends.slice(0, 10).map((e, i) => (
              <div key={i} className="flex items-center justify-between py-2 border-b border-gray-50">
                <div>
                  <p className="text-sm font-medium text-gray-800">{e.topic}</p>
                  <p className="text-xs text-gray-400">{e.date}</p>
                </div>
                <div className="flex items-center gap-3">
                  <span className={`text-sm font-bold ${e.total_score >= 7 ? 'text-green-600' : e.total_score >= 5 ? 'text-yellow-600' : 'text-red-600'}`}>
                    {e.total_score}/10
                  </span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
