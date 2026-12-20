export interface Source {
  source_file: string
  page: number | null
}

export interface HistoryMessage {
  role: 'user' | 'assistant'
  content: string
}

export interface ChatResponse {
  answer: string
  sources: Source[]
  session_id: string | null
  session_token: string | null
  interaction_id: string | null
}

export async function askQuestion(
  message: string,
  history: HistoryMessage[],
  sessionToken: string | null,
  storageConsent: boolean,
): Promise<ChatResponse> {
  const response = await fetch('/api/chat', {
    method: 'POST',

    headers: {
      'Content-Type': 'application/json',
    },

    body: JSON.stringify({
      message,
      history,
      session_token: sessionToken,
      storage_consent: storageConsent,
    }),

    signal: AbortSignal.timeout(90000),
  })

  if (!response.ok) {
    const requestId = response.headers.get('X-Request-ID')

    if (response.status === 403 || response.status === 404) {
      throw new Error(
        'Your conversation has expired. Please start over.',
      )
    }

    if (response.status === 429) {
      throw new Error('Too many requests. Please try again shortly.')
    }

    if (response.status === 422) {
      throw new Error('Please check your question and try again.')
    }

    if (response.status === 503) {
      throw new Error('The assistant is temporarily unavailable.')
    }

    throw new Error(
      requestId
        ? `Unable to generate an answer. Reference: ${requestId}`
        : 'Unable to generate an answer.',
    )
  }

  const data: ChatResponse = await response.json()

  if (typeof data.answer !== 'string' || !Array.isArray(data.sources)) {
    throw new Error('The assistant returned an unexpected response.')
  }

  return data
}

export async function submitFeedback(
  interactionId: string,
  sessionToken: string,
  rating: 1 | -1,
): Promise<void> {
  const response = await fetch('/api/feedback', {
    method: 'POST',

    headers: {
      'Content-Type': 'application/json',
    },

    body: JSON.stringify({
      interaction_id: interactionId,
      session_token: sessionToken,
      rating,
    }),

    signal: AbortSignal.timeout(10000),
  })

  if (!response.ok) {
    throw new Error('Unable to save feedback. Please try again.')
  }
}