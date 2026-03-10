import { Routes, Route, Navigate } from 'react-router-dom'
import { useAuth } from './context/AuthContext'
import Layout from './components/Layout'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import OnboardingPage from './pages/OnboardingPage'
import DashboardPage from './pages/DashboardPage'
import SyllabusPage from './pages/SyllabusPage'
import TeachPage from './pages/TeachPage'
import QuizPage from './pages/QuizPage'
import CurrentAffairsPage from './pages/CurrentAffairsPage'
import AnswerWritingPage from './pages/AnswerWritingPage'
import RevisionPage from './pages/RevisionPage'
import AnalyticsPage from './pages/AnalyticsPage'
import StudyPlanPage from './pages/StudyPlanPage'

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth()
  if (loading) return <div className="flex items-center justify-center h-screen"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" /></div>
  if (!user) return <Navigate to="/login" replace />
  if (!user.onboarding_complete) return <Navigate to="/onboard" replace />
  return <>{children}</>
}

export default function App() {
  const { user, loading } = useAuth()
  if (loading) return <div className="flex items-center justify-center h-screen"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" /></div>

  return (
    <Routes>
      <Route path="/login" element={user ? <Navigate to="/" replace /> : <LoginPage />} />
      <Route path="/register" element={user ? <Navigate to="/" replace /> : <RegisterPage />} />
      <Route path="/onboard" element={user && !user.onboarding_complete ? <OnboardingPage /> : <Navigate to="/" replace />} />

      <Route element={<ProtectedRoute><Layout /></ProtectedRoute>}>
        <Route path="/" element={<DashboardPage />} />
        <Route path="/syllabus" element={<SyllabusPage />} />
        <Route path="/teach" element={<TeachPage />} />
        <Route path="/quiz" element={<QuizPage />} />
        <Route path="/current-affairs" element={<CurrentAffairsPage />} />
        <Route path="/answer-writing" element={<AnswerWritingPage />} />
        <Route path="/revision" element={<RevisionPage />} />
        <Route path="/analytics" element={<AnalyticsPage />} />
        <Route path="/plan" element={<StudyPlanPage />} />
      </Route>

      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
