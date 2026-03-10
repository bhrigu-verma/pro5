import { useEffect, useState } from 'react'
import api from '../lib/api'
import { Newspaper, Tag, BookOpen, Clock } from 'lucide-react'

export default function CurrentAffairsPage() {
  const [brief, setBrief] = useState<any>(null)
  const [loading, setLoading] = useState(true)
  const [selectedItem, setSelectedItem] = useState<number | null>(null)

  useEffect(() => {
    api.get('/current-affairs/daily')
      .then(r => setBrief(r.data))
      .catch(() => {})
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="flex justify-center py-20"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" /></div>

  if (!brief) return <div className="card text-center py-8"><p className="text-gray-500">Failed to load current affairs</p></div>

  return (
    <div className="space-y-6 max-w-3xl">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Daily Current Affairs</h1>
          <p className="text-sm text-gray-500 mt-1">{new Date(brief.date).toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long', year: 'numeric' })}</p>
        </div>
        <div className="flex items-center gap-1 text-sm text-gray-500">
          <Clock className="w-4 h-4" />
          {brief.reading_time_minutes} min read
        </div>
      </div>

      {/* News items */}
      {brief.items?.map((item: any, i: number) => (
        <div key={i} className="card">
          <div className="flex items-start justify-between">
            <div className="flex items-center gap-2 mb-2">
              <Newspaper className="w-4 h-4 text-primary-500" />
              <span className="text-xs font-medium text-primary-600 bg-primary-50 px-2 py-0.5 rounded">{item.source}</span>
            </div>
          </div>
          <h3 className="text-lg font-semibold text-gray-900 mb-2">{item.title}</h3>
          <p className="text-sm text-gray-600 leading-relaxed">{item.summary}</p>

          {selectedItem === i && item.detailed_analysis && (
            <div className="mt-3 p-3 bg-blue-50 rounded-lg">
              <h4 className="text-sm font-semibold text-blue-800 mb-1">📝 UPSC Analysis</h4>
              <p className="text-sm text-blue-700">{item.detailed_analysis}</p>
            </div>
          )}

          <div className="mt-3 flex flex-wrap gap-2">
            {item.syllabus_links?.map((link: string, j: number) => (
              <span key={j} className="flex items-center gap-1 text-xs text-gray-500 bg-gray-50 px-2 py-1 rounded">
                <BookOpen className="w-3 h-3" /> {link}
              </span>
            ))}
          </div>

          <div className="mt-2 flex flex-wrap gap-1.5">
            {item.tags?.map((tag: string, j: number) => (
              <span key={j} className="flex items-center gap-1 text-xs text-primary-600 bg-primary-50 px-2 py-0.5 rounded-full">
                <Tag className="w-3 h-3" /> {tag}
              </span>
            ))}
          </div>

          <button onClick={() => setSelectedItem(selectedItem === i ? null : i)}
            className="mt-3 text-sm text-primary-600 hover:underline">
            {selectedItem === i ? 'Hide analysis' : 'Show UPSC analysis →'}
          </button>
        </div>
      ))}

      {/* MCQs from current affairs */}
      {brief.mcqs?.length > 0 && (
        <div className="card">
          <h2 className="text-lg font-semibold text-gray-900 mb-4">📋 Practice MCQs from Today's News</h2>
          <div className="space-y-4">
            {brief.mcqs.slice(0, 5).map((mcq: any, i: number) => (
              <div key={i} className="p-4 bg-gray-50 rounded-lg">
                <p className="text-sm font-medium text-gray-800 mb-2">{i + 1}. {mcq.question}</p>
                <div className="space-y-1 ml-4">
                  {mcq.options?.map((opt: any) => (
                    <p key={opt.key} className="text-sm text-gray-600">
                      <span className="font-medium">{opt.key}.</span> {opt.text}
                    </p>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
