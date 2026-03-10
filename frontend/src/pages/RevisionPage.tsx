import { useEffect, useState } from 'react'
import api from '../lib/api'
import { RotateCcw, Plus, ChevronRight, Check, X, Frown, Smile, ThumbsUp, Star } from 'lucide-react'

interface Card {
  id: number
  card_type: string
  front: string
  back: string
  topic: string
  next_review_on: string
  interval_days: number
  repetitions: number
}

export default function RevisionPage() {
  const [dueCards, setDueCards] = useState<Card[]>([])
  const [current, setCurrent] = useState(0)
  const [flipped, setFlipped] = useState(false)
  const [stats, setStats] = useState<any>(null)
  const [showCreate, setShowCreate] = useState(false)
  const [newCard, setNewCard] = useState({ front: '', back: '', topic: '', card_type: 'concept' })
  const [loading, setLoading] = useState(true)

  const load = () => {
    setLoading(true)
    Promise.all([
      api.get('/revision/due'),
      api.get('/revision/stats'),
    ]).then(([cards, s]) => {
      setDueCards(cards.data)
      setStats(s.data)
      setCurrent(0)
      setFlipped(false)
    }).catch(() => {}).finally(() => setLoading(false))
  }

  useEffect(load, [])

  const review = async (quality: number) => {
    const card = dueCards[current]
    await api.post('/revision/review', { card_id: card.id, quality })
    setFlipped(false)
    if (current < dueCards.length - 1) {
      setCurrent(c => c + 1)
    } else {
      load()
    }
  }

  const createCard = async () => {
    try {
      await api.post('/revision/cards', newCard)
      setShowCreate(false)
      setNewCard({ front: '', back: '', topic: '', card_type: 'concept' })
      load()
    } catch (err) {
      console.error(err)
    }
  }

  if (loading) return <div className="flex justify-center py-20"><div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600" /></div>

  const card = dueCards[current]

  return (
    <div className="max-w-2xl space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Spaced Revision</h1>
          <p className="text-sm text-gray-500 mt-1">SM-2 algorithm for optimal UPSC retention</p>
        </div>
        <button onClick={() => setShowCreate(!showCreate)} className="btn-primary flex items-center gap-1">
          <Plus className="w-4 h-4" /> Add Card
        </button>
      </div>

      {/* Stats */}
      {stats && (
        <div className="grid grid-cols-3 gap-4">
          <div className="card text-center">
            <p className="text-2xl font-bold text-primary-600">{stats.due_today}</p>
            <p className="text-xs text-gray-500">Due Today</p>
          </div>
          <div className="card text-center">
            <p className="text-2xl font-bold text-green-600">{stats.mature_cards}</p>
            <p className="text-xs text-gray-500">Mature</p>
          </div>
          <div className="card text-center">
            <p className="text-2xl font-bold text-gray-700">{stats.total_cards}</p>
            <p className="text-xs text-gray-500">Total</p>
          </div>
        </div>
      )}

      {/* Create form */}
      {showCreate && (
        <div className="card space-y-3">
          <h3 className="font-semibold text-gray-800">New Revision Card</h3>
          <div>
            <label className="label">Front (Question)</label>
            <input className="input" value={newCard.front} onChange={e => setNewCard({ ...newCard, front: e.target.value })} placeholder="What is Article 370?" />
          </div>
          <div>
            <label className="label">Back (Answer)</label>
            <textarea className="input min-h-[80px]" value={newCard.back} onChange={e => setNewCard({ ...newCard, back: e.target.value })} placeholder="Provision granting special status to J&K…" />
          </div>
          <div className="grid grid-cols-2 gap-3">
            <div>
              <label className="label">Topic</label>
              <input className="input" value={newCard.topic} onChange={e => setNewCard({ ...newCard, topic: e.target.value })} />
            </div>
            <div>
              <label className="label">Type</label>
              <select className="input" value={newCard.card_type} onChange={e => setNewCard({ ...newCard, card_type: e.target.value })}>
                <option value="concept">Concept</option>
                <option value="current_affair">Current Affairs</option>
                <option value="pyq">PYQ Pattern</option>
              </select>
            </div>
          </div>
          <button onClick={createCard} className="btn-primary w-full">Create Card</button>
        </div>
      )}

      {/* Review card */}
      {card ? (
        <>
          <div className="card min-h-[200px] flex flex-col items-center justify-center cursor-pointer" onClick={() => setFlipped(!flipped)}>
            <span className="text-xs text-gray-400 mb-3">{card.card_type} • {card.topic}</span>
            {!flipped ? (
              <>
                <p className="text-lg font-medium text-gray-800 text-center">{card.front}</p>
                <p className="text-sm text-primary-500 mt-4">Tap to reveal answer →</p>
              </>
            ) : (
              <>
                <p className="text-sm text-gray-500 mb-2">{card.front}</p>
                <div className="w-full border-t border-gray-200 my-3" />
                <p className="text-lg text-gray-800 text-center whitespace-pre-wrap">{card.back}</p>
              </>
            )}
          </div>

          {flipped && (
            <div>
              <p className="text-sm text-gray-500 text-center mb-3">How well did you recall?</p>
              <div className="grid grid-cols-4 gap-2">
                <button onClick={() => review(1)} className="flex flex-col items-center gap-1 py-3 rounded-lg bg-red-50 hover:bg-red-100 text-red-600">
                  <Frown className="w-6 h-6" />
                  <span className="text-xs font-medium">Forgot</span>
                </button>
                <button onClick={() => review(3)} className="flex flex-col items-center gap-1 py-3 rounded-lg bg-yellow-50 hover:bg-yellow-100 text-yellow-600">
                  <X className="w-6 h-6" />
                  <span className="text-xs font-medium">Hard</span>
                </button>
                <button onClick={() => review(4)} className="flex flex-col items-center gap-1 py-3 rounded-lg bg-blue-50 hover:bg-blue-100 text-blue-600">
                  <Smile className="w-6 h-6" />
                  <span className="text-xs font-medium">Good</span>
                </button>
                <button onClick={() => review(5)} className="flex flex-col items-center gap-1 py-3 rounded-lg bg-green-50 hover:bg-green-100 text-green-600">
                  <ThumbsUp className="w-6 h-6" />
                  <span className="text-xs font-medium">Easy</span>
                </button>
              </div>
            </div>
          )}

          <p className="text-center text-sm text-gray-400">{current + 1} / {dueCards.length} cards</p>
        </>
      ) : (
        <div className="card text-center py-12">
          <Check className="w-12 h-12 mx-auto text-green-400 mb-3" />
          <p className="text-lg font-semibold text-gray-800">All caught up! 🎉</p>
          <p className="text-sm text-gray-500 mt-1">No cards due for review right now.</p>
        </div>
      )}
    </div>
  )
}
