import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import api from '../lib/api'
import {
  BookOpen, BrainCircuit, ClipboardList, Newspaper,
  PenTool, RotateCcw, TrendingUp, Target, Flame,
} from 'lucide-react'

interface Analytics {
  readiness: string
  readiness_score: number
  total_quizzes: number
  total_answers_evaluated: number
  cards_due_today: number
  daily_streak: number
  study_hours_this_week: number
  weak_topics: { topic: string; avg_score: number }[]
}

interface Task {
  id: number
  topic: string
  subtopic: string
  hours_allocated: number
  task_description: string
  is_completed: boolean
}

export default function DashboardPage() {
  const { user } = useAuth()
  const [analytics, setAnalytics] = useState<Analytics | null>(null)
  const [tasks, setTasks] = useState<Task[]>([])

  useEffect(() => {
    api.get('/analytics/summary').then(r => setAnalytics(r.data)).catch(() => {})
    api.get('/plans/tasks').then(r => setTasks(r.data)).catch(() => {})
  }, [])

  const readinessColor = analytics?.readiness === 'high' ? 'text-green-600' : analytics?.readiness === 'moderate' ? 'text-yellow-600' : 'text-red-600'

  const quickActions = [
    { label: 'Learn Topic', icon: BrainCircuit, path: '/teach', color: 'bg-blue-50 text-blue-600' },
    { label: 'Take Quiz', icon: ClipboardList, path: '/quiz', color: 'bg-green-50 text-green-600' },
    { label: 'Current Affairs', icon: Newspaper, path: '/current-affairs', color: 'bg-purple-50 text-purple-600' },
    { label: 'Answer Writing', icon: PenTool, path: '/answer-writing', color: 'bg-orange-50 text-orange-600' },
    { label: 'Revision', icon: RotateCcw, path: '/revision', color: 'bg-pink-50 text-pink-600' },
    { label: 'Syllabus', icon: BookOpen, path: '/syllabus', color: 'bg-indigo-50 text-indigo-600' },
  ]

  return (
    <div className="space-y-6">
      {/* Welcome */}
      <div className="bg-gradient-to-r from-primary-600 to-primary-700 rounded-2xl p-6 text-white">
        <h1 className="text-2xl font-bold">Welcome back, {user?.full_name?.split(' ')[0]}! 👋</h1>
        <p className="mt-1 text-primary-100">
          {user?.exam_track === 'UPSC_CSE' ? 'UPSC Civil Services' : user?.exam_track} • {user?.level}
          {user?.target_exam_date && ` • Target: ${new Date(user.target_exam_date).toLocaleDateString('en-IN', { month: 'short', year: 'numeric' })}`}
        </p>
      </div>

      {/* Stats row */}
      {analytics && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
          <div className="card flex items-center gap-4">
            <div className="p-3 rounded-xl bg-primary-50">
              <Target className="w-6 h-6 text-primary-600" />
            </div>
            <div>
              <p className="text-2xl font-bold"><span className={readinessColor}>{analytics.readiness_score}%</span></p>
              <p className="text-xs text-gray-500">Readiness</p>
            </div>
          </div>
          <div className="card flex items-center gap-4">
            <div className="p-3 rounded-xl bg-orange-50">
              <Flame className="w-6 h-6 text-orange-500" />
            </div>
            <div>
              <p className="text-2xl font-bold">{analytics.daily_streak}</p>
              <p className="text-xs text-gray-500">Day Streak</p>
            </div>
          </div>
          <div className="card flex items-center gap-4">
            <div className="p-3 rounded-xl bg-green-50">
              <ClipboardList className="w-6 h-6 text-green-600" />
            </div>
            <div>
              <p className="text-2xl font-bold">{analytics.total_quizzes}</p>
              <p className="text-xs text-gray-500">Quizzes Done</p>
            </div>
          </div>
          <div className="card flex items-center gap-4">
            <div className="p-3 rounded-xl bg-pink-50">
              <RotateCcw className="w-6 h-6 text-pink-600" />
            </div>
            <div>
              <p className="text-2xl font-bold">{analytics.cards_due_today}</p>
              <p className="text-xs text-gray-500">Cards Due</p>
            </div>
          </div>
        </div>
      )}

      {/* Quick actions */}
      <div>
        <h2 className="text-lg font-semibold text-gray-900 mb-3">Quick Actions</h2>
        <div className="grid grid-cols-2 lg:grid-cols-3 gap-3">
          {quickActions.map(a => (
            <Link key={a.path} to={a.path} className="card flex items-center gap-3 hover:shadow-md transition-shadow cursor-pointer">
              <div className={`p-2.5 rounded-lg ${a.color}`}>
                <a.icon className="w-5 h-5" />
              </div>
              <span className="text-sm font-medium text-gray-700">{a.label}</span>
            </Link>
          ))}
        </div>
      </div>

      {/* Today's tasks */}
      <div>
        <h2 className="text-lg font-semibold text-gray-900 mb-3">Today's Plan</h2>
        {tasks.length > 0 ? (
          <div className="space-y-2">
            {tasks.map(t => (
              <div key={t.id} className={`card flex items-center justify-between ${t.is_completed ? 'opacity-60' : ''}`}>
                <div>
                  <p className="font-medium text-gray-800">{t.topic}</p>
                  <p className="text-sm text-gray-500">{t.task_description}</p>
                </div>
                <span className="text-sm font-medium text-primary-600">{t.hours_allocated}h</span>
              </div>
            ))}
          </div>
        ) : (
          <div className="card text-center py-8">
            <Calendar className="w-10 h-10 mx-auto text-gray-300 mb-3" />
            <p className="text-gray-500">No plan yet.</p>
            <Link to="/plan" className="btn-primary mt-3 inline-block">Generate Study Plan</Link>
          </div>
        )}
      </div>

      {/* Weak topics */}
      {analytics?.weak_topics && analytics.weak_topics.length > 0 && (
        <div>
          <h2 className="text-lg font-semibold text-gray-900 mb-3">Focus Areas</h2>
          <div className="card">
            {analytics.weak_topics.map((t, i) => (
              <div key={i} className="flex items-center justify-between py-2 border-b border-gray-50 last:border-0">
                <span className="text-sm text-gray-700">{t.topic}</span>
                <div className="flex items-center gap-2">
                  <div className="w-24 h-2 bg-gray-100 rounded-full overflow-hidden">
                    <div className="h-full bg-red-400 rounded-full" style={{ width: `${t.avg_score}%` }} />
                  </div>
                  <span className="text-xs text-gray-500 w-10 text-right">{t.avg_score}%</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

function Calendar(props: any) {
  return <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" {...props}><rect width="18" height="18" x="3" y="4" rx="2" ry="2"/><line x1="16" x2="16" y1="2" y2="6"/><line x1="8" x2="8" y1="2" y2="6"/><line x1="3" x2="21" y1="10" y2="10"/></svg>
}
