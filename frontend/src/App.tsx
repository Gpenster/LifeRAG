import { useState } from 'react'
import type { FormEvent } from 'react'

import { askQuestion } from './api'
import type { Source } from './api'

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  sources?: Source[]
}

const suggestions = [
  'What did George achieve at Klarna?',
  'How has George applied AI in financial services?',
  'What is his experience with machine learning?',
  'What kind of leader is George?',
]

function App() {
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState<Message[]>([])
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  async function submitQuestion(text: string) {
    const message = text.trim()

    if (!message || loading) return

    setError('')
    setLoading(true)
    setQuestion('')

    setMessages((previous) => [
      ...previous,
      {
        id: crypto.randomUUID(),
        role: 'user',
        content: message,
      },
    ])

    try {
      const response = await askQuestion(message)

      setMessages((previous) => [
        ...previous,
        {
          id: crypto.randomUUID(),
          role: 'assistant',
          content: response.answer,
          sources: response.sources,
        },
      ])
    } catch (err) {
      setQuestion(message)

      setError(
        err instanceof Error
          ? err.message
          : 'Something went wrong. Please try again.',
      )
    } finally {
      setLoading(false)
    }
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    void submitQuestion(question)
  }

  function clearConversation() {
    setMessages([])
    setQuestion('')
    setError('')
  }

  return (
    <main className="page">
      <header className="navigation">
        <div className="wordmark">George Penny<span>.</span></div>
        <span className="location">London, UK</span>
      </header>

      <section className="hero">
        <p className="eyebrow">
          RISK STRATEGY · DATA SCIENCE · APPLIED AI
        </p>

        <h1>
          Hello, I'm George<span>.</span>
        </h1>

        <p className="introduction">
          I build data-driven products and AI applications
          that help financial services businesses make
          better decisions.
        </p>

        <p className="experience">
          Pliant &nbsp; / &nbsp; Stenn &nbsp; / &nbsp;
          Klarna &nbsp; / &nbsp; Equifax &nbsp; / &nbsp; AXA
        </p>
      </section>

      <section className="chat">
        <div className="chat-header">
          <div>
            <h2>Ask me anything</h2>
            <p>
              Explore my experience through an AI-powered CV.
            </p>
          </div>

          {messages.length > 0 && (
            <button
              className="clear-button"
              onClick={clearConversation}
              disabled={loading}
            >
              Start over
            </button>
          )}
        </div>

        {messages.length === 0 && (
          <div className="suggestions">
            {suggestions.map((suggestion) => (
              <button
                key={suggestion}
                className="suggestion"
                disabled={loading}
                onClick={() => void submitQuestion(suggestion)}
              >
                {suggestion}
                <span>↗</span>
              </button>
            ))}
          </div>
        )}

        <div className="messages" aria-live="polite">
          {messages.map((message) => (
            <article
              key={message.id}
              className={`message ${message.role}`}
            >
              <div className="message-label">
                {message.role === 'user' ? 'You' : "George’s AI assistant"}
              </div>

              <p>{message.content}</p>

              {message.sources && message.sources.length > 0 && (
                <details className="sources">
                  <summary>
                    Sources ({message.sources.length})
                  </summary>

                  <ul>
                    {message.sources.map((source, index) => (
                      <li key={`${source.source_file}-${index}`}>
                        {source.source_file}
                        {source.page !== null && ` · Page ${source.page}`}
                      </li>
                    ))}
                  </ul>
                </details>
              )}
            </article>
          ))}

          {loading && (
            <p className="loading">
              Looking through George’s experience…
            </p>
          )}
        </div>

        {error && (
          <div className="error" role="alert">
            {error}
          </div>
        )}

        <form className="question-form" onSubmit={handleSubmit}>
          <input
            type="text"
            aria-label="Ask a question about George"
            placeholder="Ask about my experience..."
            value={question}
            maxLength={1500}
            disabled={loading}
            onChange={(event) => setQuestion(event.target.value)}
          />

          <button
            type="submit"
            disabled={loading || !question.trim()}
          >
            {loading ? 'Thinking…' : 'Ask →'}
          </button>
        </form>

        <p className="disclaimer">
          AI-generated answers may contain inaccuracies.
          Please avoid sharing confidential information.
        </p>
      </section>

      <footer>
        <span>© George Penny</span>
        <span>Built with React, FastAPI and AI.</span>
      </footer>
    </main>
  )
}

export default App