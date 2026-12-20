export interface Source {
  source_file: string
  page: number | null
}

export interface ChatResponse {
  answer: string
  sources: Source[]
}

export async function askQuestion(
  message: string,
): Promise<ChatResponse> {
  const response = await fetch('/api/chat', {
    method: 'POST',

    headers: {
      'Content-Type': 'application/json',
    },

    body: JSON.stringify({
      message,
    }),

    signal: AbortSignal.timeout(90000),
  })

  if (!response.ok) {
    const requestId = response.headers.get('X-Request-ID')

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
        : 'Unable to generate an answer. Please try again.',
    )
  }

  const data: ChatResponse = await response.json()

  if (typeof data.answer !== 'string' || !Array.isArray(data.sources)) {
    throw new Error('The assistant returned an unexpected response.')
  }

  return data
}