import { useEffect, useState } from 'react'
import api from '../lib/api'
import { BookOpen, ChevronDown, ChevronRight, ExternalLink, Search } from 'lucide-react'

interface Topic {
  id: number
  topic: string
  subtopic: string
  weightage?: number
  recommended_hours?: number
  source_url?: string
}

export default function SyllabusPage() {
  const [tree, setTree] = useState<Record<string, Record<string, Topic[]>>>({})
  const [expanded, setExpanded] = useState<Record<string, boolean>>({})
  const [search, setSearch] = useState('')
  const [searchResults, setSearchResults] = useState<any[]>([])

  useEffect(() => {
    api.get('/syllabus/tree').then(r => setTree(r.data)).catch(() => {})
  }, [])

  useEffect(() => {
    if (search.length >= 2) {
      api.get(`/syllabus/search?q=${search}`).then(r => setSearchResults(r.data)).catch(() => {})
    } else {
      setSearchResults([])
    }
  }, [search])

  const toggle = (key: string) => setExpanded(e => ({ ...e, [key]: !e[key] }))

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">UPSC CSE Syllabus</h1>
          <p className="text-sm text-gray-500 mt-1">Official syllabus mapped to study topics</p>
        </div>
      </div>

      {/* Search */}
      <div className="relative">
        <Search className="absolute left-3 top-3 w-5 h-5 text-gray-400" />
        <input
          type="text" className="input pl-10" placeholder="Search topics..."
          value={search} onChange={e => setSearch(e.target.value)}
        />
        {searchResults.length > 0 && (
          <div className="absolute z-10 mt-1 w-full bg-white rounded-lg shadow-lg border border-gray-200 max-h-60 overflow-y-auto">
            {searchResults.map((r: any, i: number) => (
              <div key={i} className="px-4 py-3 hover:bg-gray-50 border-b border-gray-50">
                <p className="text-sm font-medium text-gray-800">{r.topic}</p>
                <p className="text-xs text-gray-500">{r.stage} → {r.paper} → {r.subtopic}</p>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Tree */}
      {Object.entries(tree).map(([stage, papers]) => (
        <div key={stage} className="card">
          <button onClick={() => toggle(stage)} className="flex items-center gap-2 w-full text-left">
            {expanded[stage] ? <ChevronDown className="w-5 h-5 text-gray-400" /> : <ChevronRight className="w-5 h-5 text-gray-400" />}
            <BookOpen className="w-5 h-5 text-saffron-500" />
            <h2 className="text-lg font-semibold text-gray-900">{stage}</h2>
            <span className="text-sm text-gray-400 ml-2">({Object.keys(papers).length} papers)</span>
          </button>

          {expanded[stage] && (
            <div className="ml-7 mt-4 space-y-4">
              {Object.entries(papers).map(([paper, topics]) => (
                <div key={paper}>
                  <button onClick={() => toggle(`${stage}-${paper}`)} className="flex items-center gap-2 w-full text-left">
                    {expanded[`${stage}-${paper}`] ? <ChevronDown className="w-4 h-4 text-gray-400" /> : <ChevronRight className="w-4 h-4 text-gray-400" />}
                    <h3 className="text-sm font-semibold text-primary-700">{paper}</h3>
                    <span className="text-xs text-gray-400">({topics.length} topics)</span>
                  </button>

                  {expanded[`${stage}-${paper}`] && (
                    <div className="ml-6 mt-2 space-y-2">
                      {topics.map((t, i) => (
                        <div key={i} className="flex items-start justify-between py-2 px-3 rounded-lg hover:bg-gray-50">
                          <div>
                            <p className="text-sm font-medium text-gray-800">{t.topic}</p>
                            <p className="text-xs text-gray-500 mt-0.5">{t.subtopic}</p>
                          </div>
                          {t.source_url && (
                            <a href={t.source_url} target="_blank" rel="noopener" className="text-primary-500 hover:text-primary-700">
                              <ExternalLink className="w-4 h-4" />
                            </a>
                          )}
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      ))}
    </div>
  )
}
