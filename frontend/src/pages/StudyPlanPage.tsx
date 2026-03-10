import { useEffect, useState } from 'react'
import api from '../lib/api'
import { Calendar, Check, Clock, Play, Plus } from 'lucide-react'

interface Task {
  id: number
  task_date: string
  paper: string
  topic: string
  subtopic: string
  hours_allocated: number
  task_description: string
  is_completed: boolean
}

interface Plan {
  id: number
  title: string
  start_date: string
  end_date: string
  phase: string
  is_active: boolean
  total_days: number
  tasks_preview: Task[]
}

export default function StudyPlanPage() {
  const [plan, setPlan] = useState<Plan | null>(null)
  const [tasks, setTasks] = useState<Task[]>([])
  const [loading, setLoading] = useState(true)
  const [generating, setGenerating] = useState(false)

  const loadPlan = () => {
    setLoading(true)
    Promise.all([
      api.get('/plans/active'),
      api.get('/plans/tasks'),
    ]).then(([p, t]) => {
      setPlan(p.data)
      setTasks(t.data)
    }).catch(() => {}).finally(() => setLoading(false))
  }

  useEffect(loadPlan, [])

  const generatePlan = async () => {
    setGenerating(true)
    try {
      const { data } = await api.post('/plans/generate', {
        start_date: new Date().toISOString().split('T')[0],
      })
      setPlan(data)
      loadPlan()
    } catch (err: any) {
      alert(err.response?.data?.detail || 'Failed to generate plan')
    } finally {
      setGenerating(false)
    }
  }

  const completeTask = async (taskId: number) => {
    try {
      await api.patch(`/plans/tasks/${taskId}/complete`)
      setTasks(tasks.map(t => t.id === taskId ? { ...t, is_completed: true } : t))
    } catch (err) {
      console.error(err)
    }
  }

  if (loading) return <div className="flex justify-center py-20"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" /></div>

  return (
    <div className="space-y-6 max-w-3xl">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Study Plan</h1>
          <p className="text-sm text-gray-500 mt-1">AI-generated adaptive study schedule</p>
        </div>
        <button onClick={generatePlan} disabled={generating}
          className="btn-saffron flex items-center gap-1">
          {generating ? (
            <><div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white" /> Generating…</>
          ) : (
            <><Plus className="w-4 h-4" /> {plan ? 'Regenerate' : 'Generate Plan'}</>
          )}
        </button>
      </div>

      {plan && (
        <div className="card">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h2 className="font-semibold text-gray-900">{plan.title}</h2>
              <p className="text-sm text-gray-500">
                Phase: <span className="text-primary-600 font-medium">{plan.phase}</span>
              </p>
            </div>
            <span className="text-xs text-gray-400">
              {new Date(plan.start_date).toLocaleDateString()} – {new Date(plan.end_date).toLocaleDateString()}
            </span>
          </div>

          {/* Week preview from plan */}
          {plan.tasks_preview?.length > 0 && (
            <div>
              <h3 className="text-sm font-semibold text-gray-700 mb-3">Upcoming Week</h3>
              <div className="space-y-2">
                {plan.tasks_preview.map(t => (
                  <div key={t.id} className={`flex items-center gap-3 p-3 rounded-lg border ${t.is_completed ? 'border-green-200 bg-green-50 opacity-60' : 'border-gray-100 bg-gray-50'}`}>
                    <div className="text-center min-w-[50px]">
                      <p className="text-xs text-gray-400">{new Date(t.task_date).toLocaleDateString('en-IN', { weekday: 'short' })}</p>
                      <p className="text-sm font-bold text-gray-700">{new Date(t.task_date).getDate()}</p>
                    </div>
                    <div className="flex-1">
                      <p className="text-sm font-medium text-gray-800">{t.topic}</p>
                      <p className="text-xs text-gray-500">{t.task_description}</p>
                    </div>
                    <span className="text-sm text-primary-600 font-medium">{t.hours_allocated}h</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Today's tasks */}
      <div>
        <h2 className="text-lg font-semibold text-gray-900 mb-3 flex items-center gap-2">
          <Calendar className="w-5 h-5 text-primary-500" />
          Today's Tasks
        </h2>

        {tasks.length > 0 ? (
          <div className="space-y-3">
            {tasks.map(t => (
              <div key={t.id} className={`card flex items-center gap-4 ${t.is_completed ? 'opacity-60' : ''}`}>
                <button onClick={() => !t.is_completed && completeTask(t.id)}
                  className={`w-8 h-8 rounded-full border-2 flex items-center justify-center shrink-0 transition-colors ${t.is_completed ? 'bg-green-500 border-green-500' : 'border-gray-300 hover:border-green-400'}`}>
                  {t.is_completed && <Check className="w-4 h-4 text-white" />}
                </button>
                <div className="flex-1">
                  <p className={`font-medium ${t.is_completed ? 'line-through text-gray-400' : 'text-gray-800'}`}>
                    {t.topic}
                  </p>
                  <p className="text-sm text-gray-500">{t.task_description}</p>
                  <div className="flex items-center gap-3 mt-1">
                    <span className="text-xs text-gray-400 flex items-center gap-1">
                      <Clock className="w-3 h-3" /> {t.hours_allocated}h
                    </span>
                    <span className="text-xs text-primary-500">{t.paper}</span>
                  </div>
                </div>
              </div>
            ))}
          </div>
        ) : (
          <div className="card text-center py-8">
            <Calendar className="w-10 h-10 mx-auto text-gray-300 mb-3" />
            <p className="text-gray-500">{plan ? 'No tasks scheduled for today' : 'Generate a study plan to see daily tasks'}</p>
          </div>
        )}
      </div>

      {!plan && (
        <div className="card text-center py-12 bg-gradient-to-r from-primary-50 to-orange-50">
          <Play className="w-12 h-12 mx-auto text-primary-400 mb-4" />
          <h2 className="text-xl font-bold text-gray-900 mb-2">No Active Study Plan</h2>
          <p className="text-gray-500 mb-4">
            Let AI create a personalised study plan based on your target date, daily hours, and weak areas.
          </p>
          <button onClick={generatePlan} disabled={generating} className="btn-saffron">
            {generating ? 'Generating…' : 'Generate My Plan 🚀'}
          </button>
        </div>
      )}
    </div>
  )
}
