const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000'

export async function sendChatMessage({ conversationId, message }) {
  const res = await fetch(`${API_BASE_URL}/api/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      conversation_id: conversationId,
      message
    })
  })

  if (!res.ok) {
    const text = await res.text().catch(() => '')
    throw new Error(`Backend error (${res.status}): ${text || res.statusText}`)
  }

  return res.json()
}

