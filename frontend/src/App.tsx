import { useState } from 'react'
import type { FormEvent } from 'react'

import { askQuestion, submitFeedback } from './api'
import type { Source } from './api'

interface Message {
  id: string
  role: 'user' | 'assistant'
  content: string
  sources?: Source[]
  interactionId?: string | null
  rating?: 1 | -1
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
  const [sessionToken, setSessionToken] = useState<string | null>(null)
  const [storageConsent, setStorageConsent] = useState(false)
  const [savingFeedback, setSavingFeedback] = useState(false)

  async function submitQuestion(text: string) {
    const message = text.trim()

    if (!message || loading) return

    const history = messages.slice(-6).map((item) => ({
      role: item.role,
      content: item.content.slice(0, 4000),
    }))

    const userMessage: Message = {
      id: crypto.randomUUID(),
      role: 'user',
      content: message,
    }

    setError('')
    setLoading(true)
    setQuestion('')

    setMessages((previous) => [...previous, userMessage])

    try {
      const response = await askQuestion(
        message,
        history,
        sessionToken,
        storageConsent,
      )

      setSessionToken(response.session_token)

      setMessages((previous) => [
        ...previous,
        {
          id: crypto.randomUUID(),
          role: 'assistant',
          content: response.answer,
          sources: response.sources,
          interactionId: response.interaction_id,
        },
      ])
    } catch (err) {
      setQuestion(message)

      setMessages((previous) =>
        previous.filter((item) => item.id !== userMessage.id),
      )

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
    setSessionToken(null)
    setStorageConsent(false)
  } 

  async function handleFeedback(
      interactionId: string,
      rating: 1 | -1,
    ) {
      if (!sessionToken || savingFeedback) return

      setSavingFeedback(true)
      setError('')

      try {
        await submitFeedback(
          interactionId,
          sessionToken,
          rating,
        )

        setMessages((previous) =>
          previous.map((message) =>
            message.interactionId === interactionId
              ? { ...message, rating }
              : message,
          ),
        )
      } catch (err) {
        setError(
          err instanceof Error
            ? err.message
            : 'Unable to save feedback.',
        )
      } finally {
        setSavingFeedback(false)
      }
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
              {message.role === 'assistant' &&
                message.interactionId &&
                sessionToken && (
                  <div className="feedback">
                    <span>
                      {message.rating
                        ? 'Thanks for your feedback'
                        : 'Was this helpful?'}
                    </span>

                    <button
                      type="button"
                      disabled={savingFeedback}
                      aria-label="Helpful"
                      aria-pressed={message.rating === 1}
                      onClick={() =>
                        void handleFeedback(message.interactionId!, 1)
                      }
                    >
                      👍
                    </button>

                    <button
                      type="button"
                      disabled={savingFeedback}
                      aria-label="Unhelpful"
                      aria-pressed={message.rating === -1}
                      onClick={() =>
                        void handleFeedback(message.interactionId!, -1)
                      }
                    >
                      👎
                    </button>
                  </div>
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

        {messages.length === 0 && (
          <label className="storage-consent">
            <input
              type="checkbox"
              checked={storageConsent}
              onChange={(event) =>
                setStorageConsent(event.target.checked)
              }
            />

            <span>
              Allow George to save this conversation to improve
              the assistant. Optional.
            </span>
          </label>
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
          <p className="disclaimer">
            AI-generated answers may contain inaccuracies.
            Basic usage metrics and submitted ratings are recorded.
            Conversation text is saved in the application database
            only if you opt in. Please avoid sharing confidential information.
          </p>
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