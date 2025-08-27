'use client'

import { useState } from 'react'

export default function Home() {
  const [query, setQuery] = useState('')
  const [response, setResponse] = useState('')
  const [isLoading, setIsLoading] = useState(false)

  const handleSubmit = async () => {
    if (!query.trim()) return

    setIsLoading(true)
    setResponse('')

    try {
      const res = await fetch('/api/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query }),
      })

      if (!res.ok) throw new Error('Failed to get response')

      const reader = res.body?.getReader()
      if (!reader) return

      const decoder = new TextDecoder()
      let buffer = ''

      while (true) {
        const { done, value } = await reader.read()
        if (done) break

        buffer += decoder.decode(value, { stream: true })
        const judgeIndex = buffer.indexOf('\n---JUDGE---')
        
        if (judgeIndex !== -1) {
          const responseText = buffer.substring(0, judgeIndex)
          setResponse(prev => prev + responseText)
          break
        } else {
          setResponse(prev => prev + buffer)
          buffer = ''
        }
      }
    } catch (error) {
      console.error('Error:', error)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-black text-zinc-50 flex items-center justify-center p-4">
      <div className="w-full max-w-2xl space-y-4">
        <h1 className="text-2xl font-bold text-center">LLM-as-a-Judge Demo</h1>
        
        <textarea
          placeholder="Enter your question here..."
          value={query}
          onChange={(e) => setQuery(e.target.value)}
          className="w-full p-3 bg-zinc-900 border border-zinc-700 text-zinc-50 rounded"
          rows={4}
        />
        
        <button
          onClick={handleSubmit}
          disabled={isLoading || !query.trim()}
          className="w-full p-3 bg-zinc-800 text-zinc-50 rounded hover:bg-zinc-700 disabled:opacity-50"
        >
          {isLoading ? 'Processing...' : 'Send'}
        </button>

        {response && (
          <div className="p-4 bg-zinc-900 border border-zinc-700 rounded">
            <pre className="text-sm whitespace-pre-wrap">{response}</pre>
          </div>
        )}
      </div>
    </div>
  )
}
