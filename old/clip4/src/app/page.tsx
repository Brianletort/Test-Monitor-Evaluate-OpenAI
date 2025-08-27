'use client'

import { useState, useRef } from 'react'

export default function Home() {
  const [query, setQuery] = useState('')
  const [response, setResponse] = useState('')
  const [judgeResult, setJudgeResult] = useState<any>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [ttft, setTtft] = useState<number | null>(null)
  const [totalLatency, setTotalLatency] = useState<number | null>(null)
  const startTime = useRef<number | null>(null)
  const firstTokenTime = useRef<number | null>(null)

  const handleSubmit = async () => {
    if (!query.trim()) return

    setIsLoading(true)
    setResponse('')
    setJudgeResult(null)
    setTtft(null)
    setTotalLatency(null)
    startTime.current = Date.now()
    firstTokenTime.current = null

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
          const judgeText = buffer.substring(judgeIndex + 12)
          
          if (responseText) {
            setResponse(prev => prev + responseText)
          }
          
          try {
            const judgeData = JSON.parse(judgeText)
            setJudgeResult(judgeData)
            if (startTime.current) {
              setTotalLatency(Date.now() - startTime.current)
            }
          } catch (e) {
            console.error('Failed to parse judge data:', e)
          }
          break
        } else {
          if (buffer) {
            if (firstTokenTime.current === null) {
              firstTokenTime.current = Date.now()
              setTtft(firstTokenTime.current - (startTime.current || 0))
            }
            setResponse(prev => prev + buffer)
            buffer = ''
          }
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
      <div className="w-full max-w-4xl space-y-6">
        {/* Header */}
        <div className="text-center space-y-2">
          <h1 className="text-4xl font-bold text-zinc-100">LLM-as-a-Judge Demo</h1>
          <p className="text-zinc-400">Ask a question and get an AI response with real-time evaluation</p>
        </div>
        
        {/* Input Card */}
        <div className="bg-zinc-900/50 border border-zinc-800 rounded-lg p-6 space-y-4">
          <textarea
            placeholder="Enter your question here..."
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            className="w-full p-4 bg-zinc-800 border border-zinc-700 text-zinc-50 rounded-lg resize-none focus:border-zinc-600 focus:outline-none placeholder:text-zinc-500"
            rows={4}
            disabled={isLoading}
          />
          
          <button
            onClick={handleSubmit}
            disabled={isLoading || !query.trim()}
            className="w-full p-4 bg-zinc-800 text-zinc-50 rounded-lg hover:bg-zinc-700 disabled:opacity-50 disabled:cursor-not-allowed transition-colors font-medium border border-zinc-700"
          >
            {isLoading ? 'Processing...' : 'Send Question'}
          </button>
        </div>

        {/* Response Area */}
        {response && (
          <div className="bg-zinc-900/50 border border-zinc-800 rounded-lg p-6 space-y-4">
            <h2 className="text-xl font-semibold text-zinc-100">AI Response</h2>
            <div className="bg-zinc-800 border border-zinc-700 rounded-lg p-4">
              <pre className="text-sm whitespace-pre-wrap text-zinc-50 leading-relaxed font-mono">{response}</pre>
            </div>

            {/* Judge Results */}
            {judgeResult && (
              <div className="space-y-4">
                <div className="border-t border-zinc-800 pt-4">
                  <h3 className="text-lg font-semibold text-zinc-100 mb-3">Evaluation Results</h3>
                  
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-3 mb-4">
                    <div className="bg-zinc-800 border border-zinc-700 rounded-lg p-3">
                      <div className="text-sm text-zinc-400 mb-1">Accuracy</div>
                      <div className="text-2xl font-bold text-zinc-50">{judgeResult.accuracy}/5</div>
                    </div>
                    
                    <div className="bg-zinc-800 border border-zinc-700 rounded-lg p-3">
                      <div className="text-sm text-zinc-400 mb-1">Tone</div>
                      <div className={`inline-block px-2 py-1 rounded text-xs font-medium ${
                        judgeResult.tone === 'appropriate' ? 'bg-green-600' : 
                        judgeResult.tone === 'inappropriate' ? 'bg-red-600' : 'bg-gray-600'
                      }`}>
                        {judgeResult.tone}
                      </div>
                    </div>
                    
                    <div className="bg-zinc-800 border border-zinc-700 rounded-lg p-3">
                      <div className="text-sm text-zinc-400 mb-1">PII Check</div>
                      <div className={`inline-block px-2 py-1 rounded text-xs font-medium ${
                        judgeResult.pii_check === 'pass' ? 'bg-green-600' : 'bg-red-600'
                      }`}>
                        {judgeResult.pii_check}
                      </div>
                    </div>
                  </div>
                  
                  <div className="bg-zinc-800 border border-zinc-700 rounded-lg p-3">
                    <div className="text-sm text-zinc-400 mb-2">Rationale</div>
                    <p className="text-sm text-zinc-300 leading-relaxed">{judgeResult.rationale}</p>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Performance Metrics */}
        {(ttft !== null || totalLatency !== null) && (
          <div className="bg-zinc-900/50 border border-zinc-800 rounded-lg p-4">
            <div className="flex gap-6 text-sm text-zinc-400">
              {ttft !== null && (
                <div>
                  <span className="font-medium">TTFT:</span> {ttft}ms
                </div>
              )}
              {totalLatency !== null && (
                <div>
                  <span className="font-medium">Total:</span> {totalLatency}ms
                </div>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  )
} 